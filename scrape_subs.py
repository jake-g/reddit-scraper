"""Unified CLI for scraping Reddit music subreddits and merging logs.

Supports:
  - Scraping explicit `--subs a,b,c` or all configured active subreddits via
    `--all-subs` (reading `personal/subreddit_config.py`,
    `subreddit_config.py`, or falling back to `subreddit_config.example.py`).
  - Dry-run target preview via `--dry-run`.
  - Optional post-scrape (or standalone) log deduplication into
    `db/new_<YEAR>/<sub_all>.tsv` via `--merge --year <YYYY>`.
"""

from __future__ import annotations

import argparse
from datetime import date
from datetime import datetime
from datetime import timezone
import glob
import importlib.util
import logging
import os
from pathlib import Path
import re
import sys
import time
from typing import Any

import pandas as pd

from reddit_scraper_lib import check_cache
from reddit_scraper_lib import download_url
from reddit_scraper_lib import log_files_in_folder
from reddit_scraper_lib import RedditFetcher

LOGGER = logging.getLogger(__name__)
MINIMUM_ENTRIES_TO_SAVE = 3

EXPECTED_COLS: list[str] = [
    'reddit',
    'youtube_id',
    'title',
    'url',
    'author',
    'timestamp',
    'description',
    'likes',
    'dislikes',
    'num_comments',
    'num_plays',
    'is_media',
    'thumb_url',
    'num_views',
]

DL_OPTS: dict[str, Any] = {
    'format': 'bestaudio/best',
    'forcejson': True,
    'outtmpl': './downloads/%(title)s.%(ext)s',
    'writethumbnail': True,
    'postprocessors': [
        {
            'key': 'MetadataFromTitle',
            'titleformat': '%(artist)s - %(title)s',
        },
        {
            'key': 'FFmpegExtractAudio',
            'preferredcodec': 'mp3',
            'preferredquality': '192',
        },
        {
            'key': 'EmbedThumbnail',
            'already_have_thumbnail': False,
        },
    ],
}


def load_subreddit_config(base_dir: Path | None = None) -> Any:
  """Loads subreddit config from personal/, root, or example fallback."""
  root = base_dir or Path(__file__).resolve().parent
  candidates = (
      root / 'personal' / 'subreddit_config.py',
      root / 'subreddit_config.py',
      root / 'subreddit_config.example.py',
  )
  for path in candidates:
    if path.is_file():
      spec = importlib.util.spec_from_file_location('subreddit_config', path)
      if spec and spec.loader:
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        LOGGER.info('Loaded subreddit config: %s', path)
        return mod
  raise FileNotFoundError(
      'No subreddit_config.py or subreddit_config.example.py found.'
  )


def scrape_sub(
    reddit: Any, sub: str, args: argparse.Namespace
) -> dict[str, Any]:
  """Scrapes media posts from a single subreddit and returns run metrics."""
  start_time = time.monotonic()
  stats: dict[str, Any] = {
      'sub': sub,
      'status': 'error',
      'posts_fetched': 0,
      'saved_tsv': '',
      'elapsed_sec': 0.0,
      'error': '',
      'timestamp': datetime.now(timezone.utc).isoformat(timespec='seconds'),
  }
  clean_sub = sub.replace('_', '-')
  search_str = f'{clean_sub}_{args.sort}-{args.time_range}_{args.num_posts}'

  if args.use_cache and os.path.exists(args.cache_dir):
    existing = glob.glob(os.path.join(args.cache_dir, search_str + '*.tsv'))
    if existing:
      LOGGER.info("Skipping '%s': found cached %s", sub, existing[0])
      stats['status'] = 'skipped_cached'
      stats['saved_tsv'] = existing[0]
      if not args.download_posts:
        stats['elapsed_sec'] = round(time.monotonic() - start_time, 3)
        return stats

  cached = check_cache(search_str, args.cache_dir) if args.use_cache else None
  if cached:
    post_df, output_f = cached
    stats['status'] = 'skipped_cached'
    stats['posts_fetched'] = len(post_df) if post_df is not None else 0
    stats['saved_tsv'] = output_f or ''
  else:
    try:
      res = reddit.search(
          sub,
          sort_order=args.sort,
          time_filter=args.time_range,
          limit=args.num_posts,
          content_type='media',
      )
      post_df = res.to_df()
      stats['posts_fetched'] = len(post_df)
      LOGGER.info('Reddit returned %d media posts from %s', len(post_df), sub)
      if len(post_df) < MINIMUM_ENTRIES_TO_SAVE:
        LOGGER.warning(
            "Subreddit '%s' yielded %d posts (< %d); skipping TSV.",
            sub,
            len(post_df),
            MINIMUM_ENTRIES_TO_SAVE,
        )
        stats['status'] = 'skipped_low_yield'
      elif args.cache_dir:
        os.makedirs(args.cache_dir, exist_ok=True)
        out_f = os.path.join(
            args.cache_dir, f'{search_str}_{int(time.time())}.tsv'
        )
        post_df.to_csv(out_f, header=True, index=True, sep='\t')
        stats['status'] = 'saved'
        stats['saved_tsv'] = out_f
      else:
        stats['status'] = 'saved'
    except Exception as exc:  # pylint: disable=broad-exception-caught
      LOGGER.error("Error scraping '%s': %s", sub, exc)
      stats['error'] = str(exc)
      stats['elapsed_sec'] = round(time.monotonic() - start_time, 3)
      return stats

  if args.download_posts:
    if post_df is not None and len(post_df) > 0:
      dl_folder = os.path.join(args.download_dir, search_str)
      os.makedirs(dl_folder, exist_ok=True)
      opts = dict(DL_OPTS)
      opts['outtmpl'] = f'{dl_folder}/%(title)s.%(ext)s'
      for i, url in enumerate(post_df['url'], start=1):
        LOGGER.info('(%d/%d) %s', i, len(post_df), url)
        try:
          download_url(url, opts)
        except Exception as exc:  # pylint: disable=broad-exception-caught
          LOGGER.error('Failed to download %s: %s', url, exc)
      if args.log_filenames:
        log_f = os.path.join(args.cache_dir, f'{search_str}_files.csv')
        log_files_in_folder(log_f, dl_folder)

  stats['elapsed_sec'] = round(time.monotonic() - start_time, 3)
  return stats


def _write_run_stats(stats_list: list[dict[str, Any]], stats_path: str) -> None:
  """Writes per-subreddit run metrics TSV and logs an aggregate summary."""
  parent = os.path.dirname(os.path.abspath(stats_path))
  if parent:
    os.makedirs(parent, exist_ok=True)
  cols = [
      'sub', 'status', 'posts_fetched', 'saved_tsv', 'elapsed_sec', 'error',
      'timestamp',
  ]
  df = pd.DataFrame(stats_list, columns=cols)
  df.to_csv(stats_path, sep='\t', index=False)
  counts = df['status'].value_counts().to_dict() if not df.empty else {}
  total_posts = int(df['posts_fetched'].sum()) if not df.empty else 0
  LOGGER.info(
      'Run stats -> %s (total=%d saved=%d cached=%d low=%d err=%d posts=%d)',
      stats_path,
      len(df),
      counts.get('saved', 0),
      counts.get('skipped_cached', 0),
      counts.get('skipped_low_yield', 0),
      counts.get('error', 0),
      total_posts,
  )


def _norm_sub(name: str) -> str:
  return re.sub(r'[_\s]+', '-', str(name).strip().lower())


def _extract_sub_from_raw_log(path: Path) -> str | None:
  toks = path.stem.split('_')
  return _norm_sub(toks[0]) if len(toks) == 4 else None


def load_existing_keys(db_dir: Path, exclude_year: int) -> dict[str, set[str]]:
  """Loads historical titles and URLs per subreddit to prevent duplicates."""
  seen: dict[str, set[str]] = {}
  if not db_dir.exists():
    return seen
  folders: list[Path] = []
  uploaded = db_dir / 'uploaded'
  if uploaded.is_dir():
    folders.append(uploaded)
  for child in sorted(db_dir.iterdir()):
    match = re.fullmatch(r'new_(\d{4})', child.name)
    if child.is_dir() and match and int(match.group(1)) != int(exclude_year):
      folders.append(child)
  for folder in folders:
    for tsv in sorted(folder.glob('*.tsv')):
      sub = _norm_sub(re.sub(r'_all$', '', tsv.stem))
      bucket = seen.setdefault(sub, set())
      try:
        df = pd.read_csv(
            tsv,
            sep='\t',
            index_col=0,
            usecols=lambda c: c in ('title', 'url', 'Unnamed: 0'),
            low_memory=False,
        )
      except Exception as exc:  # pylint: disable=broad-exception-caught
        LOGGER.warning('Skipping unreadable DB file %s: %s', tsv, exc)
        continue
      if 'title' in df.columns:
        for val in df['title'].dropna().astype(str):
          bucket.add(f'title::{val.strip().lower()}')
      if 'url' in df.columns:
        for val in df['url'].dropna().astype(str):
          bucket.add(f'url::{val.strip().lower()}')
  return seen


def merge_logs_for_year(
    year: int,
    log_dirs: list[Path],
    db_dir: Path,
    exclude_subs: set[str] | None = None,
) -> dict[str, Any]:
  """Merges raw scraped TSVs into deduplicated `db/new_<year>/<sub_all>.tsv`."""
  excluded = {_norm_sub(s) for s in (exclude_subs or set())}
  seen = load_existing_keys(db_dir, exclude_year=year)
  new_rows_by_sub: dict[str, list[dict[str, Any]]] = {}
  raw_files: list[Path] = []
  for log_dir in log_dirs:
    if log_dir.is_dir():
      raw_files.extend(sorted(log_dir.glob('*.tsv')))

  raw_total = new_total = dupe_total = files_processed = 0
  for tsv in raw_files:
    sub = _extract_sub_from_raw_log(tsv)
    if not sub or sub in excluded:
      continue
    try:
      df = pd.read_csv(tsv, sep='\t', index_col=0, low_memory=False)
    except Exception as exc:  # pylint: disable=broad-exception-caught
      LOGGER.warning('Skipping unreadable log %s: %s', tsv, exc)
      continue
    if df.empty or 'title' not in df.columns:
      continue
    files_processed += 1
    bucket = seen.setdefault(sub, set())
    sub_list = new_rows_by_sub.setdefault(sub, [])
    for _, row in df.iterrows():
      raw_total += 1
      title = str(row.get('title', '')).strip()
      url = str(row.get('url', '')).strip()
      t_key = f'title::{title.lower()}'
      u_key = f'url::{url.lower()}' if url else ''
      if t_key in bucket or (u_key and u_key in bucket):
        dupe_total += 1
        continue
      bucket.add(t_key)
      if u_key:
        bucket.add(u_key)
      sub_list.append({col: row.get(col, '') for col in EXPECTED_COLS})
      new_total += 1

  out_dir = db_dir / f'new_{year}'
  out_dir.mkdir(parents=True, exist_ok=True)
  subs_written = 0
  for sub, rows in sorted(new_rows_by_sub.items()):
    if rows:
      pd.DataFrame(rows, columns=EXPECTED_COLS).to_csv(
          out_dir / f'{sub}_all.tsv', sep='\t', index=True, header=True
      )
      subs_written += 1

  summary = {
      'year': year,
      'files_processed': files_processed,
      'raw_rows': raw_total,
      'new_rows': new_total,
      'duplicates': dupe_total,
      'subs_written': subs_written,
      'out_dir': str(out_dir),
  }
  LOGGER.info(
      'Merged %d files -> %s: %d subs, %d new (%d dupes of %d)',
      files_processed, out_dir, subs_written, new_total, dupe_total, raw_total,
  )
  return summary


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
  """Parses CLI arguments."""
  parser = argparse.ArgumentParser(
      description='Scrape media from Reddit subreddits and merge raw logs.'
  )
  parser.add_argument('--subs', type=str, default=None,
                      help='Comma-separated subreddit names.')
  parser.add_argument('--all-subs', action='store_true',
                      help='Use active subreddits from subreddit_config.')
  parser.add_argument('--sort', '-s', default='top', type=str)
  parser.add_argument('--time_range', '-t', default='year', type=str)
  parser.add_argument('--num_posts', '-n', default=1000, type=int)
  parser.add_argument('--cache_dir', '-c', default='logs', type=str)
  parser.add_argument('--download_dir', '-o', default='downloads', type=str)
  parser.add_argument('--debug', '-d', action='store_true')
  parser.add_argument('--use_cache', action='store_true')
  parser.add_argument('--no-cache', action='store_true')
  parser.add_argument('--download_posts', action='store_true')
  parser.add_argument('--log_filenames', action='store_true')
  parser.add_argument('--dry-run', action='store_true',
                      help='Preview target subreddits without scraping.')
  parser.add_argument('--stats_out', default=None, type=str)
  parser.add_argument('--merge', action='store_true',
                      help='Merge raw logs into db/new_<YEAR>.')
  parser.add_argument('--year', type=int, default=date.today().year)
  parser.add_argument('--log_dirs', nargs='+', default=None,
                      help='Directories containing raw TSV logs for --merge.')
  parser.add_argument('--db_dir', default='db', type=str)
  return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
  """CLI entrypoint."""
  args = parse_args(argv)
  logging.basicConfig(
      level=logging.DEBUG if args.debug else logging.INFO,
      format='%(levelname)s: %(message)s',
  )
  if args.no_cache:
    args.use_cache = False

  if args.subs or args.all_subs:
    if args.subs:
      targets = [s.strip().lower() for s in args.subs.split(',') if s.strip()]
    else:
      cfg = load_subreddit_config()
      targets = [s.strip().lower() for s in cfg.get_active_subreddits()]
    if not targets:
      LOGGER.error('Target subreddit list is empty.')
      return 1
    default_stats = f'scrape_run_stats_{date.today().isoformat()}.tsv'
    stats_path = args.stats_out or os.path.join(
        args.cache_dir or '.', default_stats
    )
    LOGGER.info(
        'Targets: %d subs | sort=%s range=%s limit=%d cache=%s',
        len(targets), args.sort, args.time_range, args.num_posts,
        args.use_cache,
    )
    if args.dry_run:
      LOGGER.info('Dry run: %s', ', '.join(targets))
      return 0
    # pylint: disable=import-outside-toplevel
    from secret import APPNAME
    from secret import CLIENT
    from secret import SECRET
    reddit = RedditFetcher(CLIENT, SECRET, APPNAME)
    if args.num_posts > 1000:
      LOGGER.warning('num_posts=%d exceeds Reddit cap of 1000.', args.num_posts)
    run_stats = [scrape_sub(reddit, sub, args) for sub in targets]
    _write_run_stats(run_stats, stats_path)

  if args.merge:
    log_dirs = [
        Path(p) for p in (args.log_dirs or ['logs', f'logs/{args.year}_all'])
    ]
    merge_logs_for_year(
        year=args.year, log_dirs=log_dirs, db_dir=Path(args.db_dir)
    )
  elif not (args.subs or args.all_subs):
    LOGGER.error('Specify --subs, --all-subs, or --merge.')
    return 1
  return 0


if __name__ == '__main__':
  sys.exit(main())
