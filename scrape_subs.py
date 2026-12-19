import argparse
from datetime import date
from datetime import datetime
from datetime import timezone
import glob
import logging
import os
import time

import pandas as pd

from reddit_scraper_lib import check_cache
from reddit_scraper_lib import download_url
from reddit_scraper_lib import log_files_in_folder
from reddit_scraper_lib import RedditFetcher
from secret import APPNAME
from secret import CLIENT
from secret import SECRET

# Any subreddit yielding fewer posts than this will not have a .tsv file saved.
MINIMUM_ENTRIES_TO_SAVE = 3

dl_opts = {  # Settings for youtube-dl
    'format': 'bestaudio/best',
    'forcejson': True,
    'outtmpl': './downloads/%(title)s.%(ext)s',
    'writethumbnail': True,
    'postprocessors': [
        {
            'key': 'MetadataFromTitle',
            'titleformat': "%(artist)s - %(title)s"
        },
        {
            'key': 'FFmpegExtractAudio',
            'preferredcodec': 'mp3',
            'preferredquality': '192'
        },
        {
            'key': 'EmbedThumbnail',
            'already_have_thumbnail': False
        }
    ]
}


def scrape_sub(sub, args):
    start_time = time.monotonic()
    timestamp = datetime.now(timezone.utc).isoformat(timespec='seconds')
    stats = {
        'sub': sub,
        'status': 'error',
        'posts_fetched': 0,
        'saved_tsv': '',
        'elapsed_sec': 0.0,
        'error': '',
        'timestamp': timestamp,
    }
    # Sanitize sub name (replace underscores with dashes for filename consistency)
    clean_sub_name = sub.replace('_', '-')
    search_str = '%s_%s-%s_%d' % (clean_sub_name, args.sort, args.time_range, args.num_posts)

    # AUTO-RESUME LOGIC
    # Check if a file matching this search_str already exists in the cache folder.
    # We use glob because the existing files have a timestamp suffix we can't predict.
    if args.use_cache and os.path.exists(args.cache_dir):
        # Pattern: logs/SubName_top-all_1000_*.tsv
        search_pattern = os.path.join(args.cache_dir, search_str + '*.tsv')
        existing_files = glob.glob(search_pattern)

        if existing_files:
            logging.info(f"Skipping scrape for '{sub}': Found existing log {existing_files[0]}")
            stats['status'] = 'skipped_cached'
            stats['saved_tsv'] = existing_files[0]

            # If we are NOT downloading, we are done with this sub.
            if not args.download_posts:
                stats['elapsed_sec'] = round(time.monotonic() - start_time, 3)
                return stats

            # If we ARE downloading, we assume check_cache will load the existing file below.
            # But usually, if you just want to update the log index, you can return here.

    if args.use_cache:  # Load previous query.
        cached_data = check_cache(search_str, args.cache_dir)
    else:
        cached_data = None

    if cached_data:
        post_df, output_f = cached_data
        stats['status'] = 'skipped_cached'
        stats['posts_fetched'] = len(post_df) if post_df is not None else 0
        stats['saved_tsv'] = output_f or ''
    else:
        # CRASH PROTECTION (Try/Except)
        try:
            logging.debug('Searching %s...' % search_str)
            # Query reddit for all top posts in sub.
            res = reddit.search(sub, sort_order=args.sort, time_filter=args.time_range,
                                limit=args.num_posts, content_type='media')
            post_df = res.to_df()
            stats['posts_fetched'] = len(post_df)
            logging.info('Reddit returned %d media posts from %s' % (len(post_df), sub))

            # Check if the number of posts meets our minimum threshold before saving.
            if len(post_df) < MINIMUM_ENTRIES_TO_SAVE:
                logging.warning(
                    f"Subreddit '{sub}' yielded only {len(post_df)} posts. "
                    f"Skipping TSV file creation to avoid clutter (threshold is {MINIMUM_ENTRIES_TO_SAVE})."
                )
                stats['status'] = 'skipped_low_yield'
            elif args.cache_dir:
                # This block only runs if we have enough entries AND a cache dir is specified.
                if not os.path.exists(args.cache_dir):
                    os.makedirs(args.cache_dir)

                output_f = os.path.join(args.cache_dir, '%s_%d.tsv' % (search_str, time.time()))
                # Improved log message includes the count
                logging.info(f'Saving {len(post_df)} posts from {sub} to cache: {output_f}')
                post_df.to_csv(output_f, header=True, index=True, sep='\t')
                stats['status'] = 'saved'
                stats['saved_tsv'] = output_f
            else:
                stats['status'] = 'saved'

        except Exception as e:
            # This catches the PRAW/Network error for missing sub
            logging.error(f"CRITICAL ERROR scraping subreddit '{sub}': {e}")
            logging.error("Skipping this subreddit and continuing...")
            stats['status'] = 'error'
            stats['error'] = str(e)
            stats['elapsed_sec'] = round(time.monotonic() - start_time, 3)
            return stats

    # DOWNLOAD LOGIC
    if args.download_posts:
        if post_df is None or len(post_df) == 0:
            logging.warning(f"No posts found to download for {sub}")
            stats['elapsed_sec'] = round(time.monotonic() - start_time, 3)
            return stats

        logging.info('Attempting to download %d posts...' % len(post_df))
        download_folder = os.path.join(args.download_dir, search_str)
        dl_opts['outtmpl'] = download_folder + '/' + '%(title)s.%(ext)s'
        if not os.path.exists(download_folder):
            os.makedirs(download_folder)
        for i, url in enumerate(post_df['url']):
            logging.info('(%d/%d) %s' % (i + 1, len(post_df), url))
            try:
                download_url(url, dl_opts)
            except Exception as e:
                logging.error(f"Failed to download {url}: {e}")

        if args.log_filenames:
            log_f = os.path.join(args.cache_dir, '%s_files.csv' % search_str)
            log_files_in_folder(log_f, download_folder)

    stats['elapsed_sec'] = round(time.monotonic() - start_time, 3)
    return stats


def _write_run_stats(stats_list, stats_path):
    """Writes per-subreddit run metrics TSV and logs an aggregate summary."""
    parent = os.path.dirname(os.path.abspath(stats_path))
    if parent and not os.path.exists(parent):
        os.makedirs(parent, exist_ok=True)
    cols = [
        'sub',
        'status',
        'posts_fetched',
        'saved_tsv',
        'elapsed_sec',
        'error',
        'timestamp',
    ]
    df = pd.DataFrame(stats_list, columns=cols)
    df.to_csv(stats_path, sep='\t', index=False)

    counts = df['status'].value_counts().to_dict() if not df.empty else {}
    total_posts = int(df['posts_fetched'].sum()) if not df.empty else 0
    logging.info('Saved run stats TSV: %s', stats_path)
    logging.info(
        'Summary: total=%d saved=%d cached=%d low_yield=%d errors=%d posts=%d',
        len(df),
        counts.get('saved', 0),
        counts.get('skipped_cached', 0),
        counts.get('skipped_low_yield', 0),
        counts.get('error', 0),
        total_posts,
    )

if __name__ == "__main__":
    """
    python run_scraper.py \
        --subs=futurebeats,hiphop,hiphopheads,psychedelicrock,rap,indieheads,indie,indierock,treemusic,realdubstep,chillmusic,jazz,blues,triphop,lofihiphop,shoegaze,futuregarage,hiphop101,90shiphop,reggae,chillwave,futurebass,futurefunkairlines,nudisco,jazznoir,jazzyhiphop \
        --sort=top \
        --time_range=all \
        -n=1000 \
        --debug \
        --use_cache \
        --download_posts

    """
    parser = argparse.ArgumentParser(description="Scrape media from subreddits")
    parser.add_argument("--subs", type=str, help="Comma seperated list of subreddit names")
    parser.add_argument("--sort", "-s", default='hot', type=str,
                        help="Reddit sort order, can be: hot, top, new, rising, random or controversial.")
    parser.add_argument("--time_range", "-t", default='month', type=str,
                        help="Reddit time range, can be 'all', 'day', 'hour', 'month', 'week', 'year'.")
    parser.add_argument("--num_posts", "-n", default=20, type=int,
                        help="Max num posts to query (max 1000).")
    parser.add_argument("--cache_dir", "-c", default='logs/', type=str,
                        help="Folder cached queries save to.")
    parser.add_argument("--download_dir", "-o", default='downloads/', type=str,
                        help="Folder media files save to.")
    parser.add_argument("--debug", "-d", action="store_true", help="Print debug info")
    parser.add_argument("--use_cache", action="store_true", help="Load Reddit results from cached_file.")
    parser.add_argument("--download_posts", action="store_true", help="Downloads the media file.")
    parser.add_argument("--log_filenames", action="store_true", help="Saves a log of the filenames.")
    parser.add_argument("--stats_out", default=None, type=str,
                        help="Optional path for per-subreddit run stats TSV.")
    args = parser.parse_args()
    if args.debug:
        logging.basicConfig(level=logging.DEBUG)
        logging.debug('Debug logging enabled...')
    else:
        logging.basicConfig(level=logging.INFO)

    reddit = RedditFetcher(CLIENT, SECRET, APPNAME)
    logging.debug(reddit)

    # Split by comma, Strip whitespace, Convert to .lower() so filenames are always consistent
    args.subs = [s.strip().lower() for s in args.subs.split(',')]

    if args.num_posts > 1000:
        logging.warning('num_posts too large (%d), Reddit only makes a max of 1000 posts available' % args.num_posts)
    logging.info('Processing %d subreddits' % len(args.subs))
    run_stats = [scrape_sub(sub, args) for sub in args.subs]
    default_stats_name = f'scrape_run_stats_{date.today().isoformat()}.tsv'
    stats_path = args.stats_out or os.path.join(
        args.cache_dir or '.', default_stats_name
    )
    _write_run_stats(run_stats, stats_path)
