"""Resumable 2026 Reddit-to-YouTube Music matcher, grader, and uploader.

Phases:
  match: Query YTMusic for unseen `db/new_<YEAR>/*.tsv` entries and checkpoint
    scored matches to `logs/ytmusic/`.
  grade: Apply precision pass/fail grading to scored matches and upsert into
    `logs/ytmusic/reddit_all_manual_labels.tsv`.
  upload: Upload passing tracks and albums into resolved YouTube Music
    playlists honoring `subreddit_config.MERGE_MAP`, `ALBUMS_ALLOWLIST`, and
    playlist size thresholds.
"""

from __future__ import annotations

import argparse
from datetime import date
import json
import logging
from pathlib import Path
import re
import sys
import time
from typing import Any
import unicodedata

import pandas as pd
from rapidfuzz import fuzz

import reddit_scraper_lib
import subreddit_config

LOGGER = logging.getLogger(__name__)

MATCH_COL_ORDER: list[str] = [
    'manual_label',
    'ytmusic_key',
    'reddit_title',
    'match_quality',
    'match_score_token_set_ratio',
    'match_score_token_sort_ratio',
    'match_score_title_sim',
    'is_album',
    'reddit_sub',
    'ytmusic_album',
    'ytmusic_albumId',
    'ytmusic_artist',
    'ytmusic_artistId',
    'ytmusic_title',
    'ytmusic_videoId',
    'ytmusic_duration',
    'ytmusic_year',
    'ytmusic_resultType',
    'reddit_key',
    'reddit_post_id',
    'reddit_sub_id',
    'reddit_aggregator',
    'reddit_source_url',
    'youtube_videoId',
]

NON_SONG_PATTERN = re.compile(
    r'vinyl dj set|full dj set|full set|\bboiler room\b|\bloop kit\b|'
    r'\bfree kit\b|\bsample pack\b|\b1 hour\b|\bhours of\b|'
    r'\bhour mix\b|\bhr full set\b|\bpodcast\b|\bcompilation\b|'
    r'tiny desk concert|\bdrum kit\b|\btutorial\b|\balbum review\b|'
    r'\breaction video\b',
    re.IGNORECASE,
)

JUNK_YTM_PATTERN = re.compile(
    r'\bkaraoke\b|\btribute\b|in the style of|made popular by|'
    r'\bringtone\b|\bbacking track\b|\b8-bit\b|\bnightcore\b|'
    r'\bslowed\b|\bsped up\b|\bpiano cover\b|\bguitar cover\b|'
    r'\bbass cover\b|\bdrum cover\b|\bvocal cover\b',
    re.IGNORECASE,
)

_ARTIST_STOP_WORDS: frozenset[str] = frozenset(
    {'the', 'and', 'band', 'feat', 'music', 'official'}
)


def _ascii_fold(text: str) -> str:
  """Returns lowercase ASCII-folded text for accent-insensitive comparison."""
  return (
      unicodedata.normalize('NFKD', str(text or '').lower())
      .encode('ascii', 'ignore')
      .decode()
  )


def _has_artist_mismatch(reddit_title: str, ytmusic_artist: str) -> bool:
  """Returns True if YTMusic artist tokens are absent from Reddit title.

  Applies both to `'Artist - Song'` titles and title-only posts (which cannot
  verify the artist via text search alone unless `exact_vid` matched).
  Preserves non-Latin script artist names when ASCII folding drops all text.
  """
  if pd.isna(ytmusic_artist) or pd.isna(reddit_title):
    return False
  raw_title = str(reddit_title)
  if ' - ' in raw_title:
    left_raw = raw_title.split(' - ', 1)[0]
    if any(ord(ch) > 127 and ch.isalpha() for ch in left_raw):
      return False
  rt = _ascii_fold(raw_title)
  ya_str = str(ytmusic_artist).strip()
  if not ya_str or ya_str.lower() == 'nan':
    return False
  ya_spaced = re.sub(r'[^a-z0-9]+', ' ', _ascii_fold(ya_str)).strip()
  if len(ya_spaced) < 3:
    return False
  rt_spaced = re.sub(r'[^a-z0-9]+', ' ', rt)
  ya_compact = ya_spaced.replace(' ', '')
  rt_compact = rt_spaced.replace(' ', '')
  if len(ya_compact) >= 3 and ya_compact in rt_compact:
    return False
  tokens = [
      w for w in ya_spaced.split() if len(w) >= 3 and w not in _ARTIST_STOP_WORDS
  ]
  if not tokens:
    return False
  return not any(tok in rt_spaced for tok in tokens)


def scrub_title(title: str) -> str:
  """Cleans noisy YouTube suffixes/tags from a Reddit post title."""
  cleaned = str(title).lower().strip()
  cleaned = (
      unicodedata.normalize('NFKD', cleaned)
      .encode('ascii', 'ignore')
      .decode()
  )
  cleaned = cleaned.replace('ft.', 'feat.').replace('| ', '(')
  for token in (
      'official video',
      'music video',
      'live video',
      'lyric video',
      'cover)',
      'video)',
      'prod.',
      'produced by',
      'album stream',
      'album review',
      'album version',
      'full album',
      'npr music tiny desk concert',
      'anniversary expanded edition',
  ):
    if token in cleaned:
      head = cleaned.split(token)[0]
      if len(head) > 5:
        cleaned = head
  for bracket in ('[', '('):
    for token in (
        'official',
        'unofficial',
        'unoffical',
        'free',
        'explicit',
        'video',
        'music',
        'nsfw',
        'original',
        'lyric',
        'studio',
        'vinyl',
        'full',
        'album)',
        'audio)',
        'cover)',
        'prod',
        'leak',
        'from',
        'remaster',
        'uncensored',
        '720p',
        '1080p',
        '320k',
        '19',
        '20',
        'dir',
        'complete',
        'with lyrics',
        'visualizer',
        'deluxe',
        'anniversary edition',
    ):
      needle = bracket + token
      if needle in cleaned:
        head = cleaned.split(needle)[0]
        if len(head) > 5:
          cleaned = head
  if cleaned.endswith(('[', '(')):
    cleaned = cleaned[:-1]
  for token in ('[hd]', '[hq]', 'hd', 'hq', '()', '[]', ' | ', '{}'):
    cleaned = cleaned.replace(token, '')
  if cleaned.endswith(' - '):
    cleaned = cleaned[:-3]
  return cleaned.strip()


def check_album_scrub_title(title: str) -> tuple[str, bool]:
  """Returns scrubbed title and whether it looks like a full album post."""
  lower = str(title).lower().strip()
  is_album = any(
      k in lower for k in ('full album', '(album)', '[album]', 'album stream')
  )
  return scrub_title(title), is_album


def strip_non_alphanumeric(value: str) -> str:
  """Removes punctuation and normalizes whitespace."""
  val = re.sub(r'[^\w\s-]', ' ', str(value))
  val = re.sub(r'[-\s]+', ' ', val)
  return val.strip().lower()


def extract_scores(query: str, target: str) -> dict[str, int]:
  """Computes fuzzy similarity scores between scrubbed query and target."""
  q = strip_non_alphanumeric(query)
  t = strip_non_alphanumeric(target)
  return {
      'token_set_ratio': int(fuzz.token_set_ratio(q, t)),
      'token_sort_ratio': int(fuzz.token_sort_ratio(q, t)),
      'title_sim': int(reddit_scraper_lib.title_similarity_score(q, t)),
  }


def _norm_sub(name: str) -> str:
  """Normalizes subreddit key for config lookups."""
  return str(name).strip().lower().replace('-', '_')


def _canonical_sub_lookup() -> dict[str, str]:
  """Maps normalized subreddit keys to canonical config names."""
  lookup: dict[str, str] = {}
  for sub in subreddit_config.get_active_subreddits():
    lookup[_norm_sub(sub)] = sub
    lookup[sub.lower().replace('_', '').replace('-', '')] = sub
  return lookup


def _load_ytm(header_path: Path) -> Any:
  """Initializes an authenticated YTMusic client."""
  from ytmusicapi import YTMusic  # pylint: disable=import-outside-toplevel

  return YTMusic(str(header_path))


def _save_match_checkpoint(
    matched: list[dict[str, Any]],
    unmatched: list[dict[str, Any]],
    scored_path: Path,
    failed_path: Path,
) -> None:
  """Writes matched and unmatched checkpoint TSVs."""
  scored_path.parent.mkdir(parents=True, exist_ok=True)
  if matched:
    mdf = pd.DataFrame(matched)
    for col in MATCH_COL_ORDER:
      if col not in mdf.columns:
        mdf[col] = ''
    mdf = mdf[MATCH_COL_ORDER].drop_duplicates(
        subset=['reddit_post_id'], keep='first'
    )
    mdf.to_csv(scored_path, sep='\t', index=True)
  if unmatched:
    udf = pd.DataFrame(unmatched).drop_duplicates(
        subset=['reddit_post_id'], keep='first'
    )
    udf.to_csv(failed_path, sep='\t', index=True)


def run_match(
    year: int,
    db_dir: Path,
    ytmusic_logs_dir: Path,
    header_path: Path,
    checkpoint_every: int = 250,
    sleep_sec: float = 0.08,
    max_queries: int = 0,
) -> None:
  """Matches unseen `db/new_<year>/*.tsv` rows against YouTube Music."""
  sub_lookup = _canonical_sub_lookup()
  active_keys = set(sub_lookup.keys())

  manual_labels_path = ytmusic_logs_dir / 'reddit_all_manual_labels.tsv'
  prev_ids: set[str] = set()
  if manual_labels_path.exists():
    prev_df = pd.read_csv(
        manual_labels_path,
        sep='\t',
        usecols=['reddit_post_id'],
        low_memory=False,
    )
    prev_ids = set(prev_df['reddit_post_id'].dropna().astype(str))
  LOGGER.info('Loaded %d previously matched post IDs', len(prev_ids))

  scored_path = (
      ytmusic_logs_dir / f'reddit_{year}-new_ytmusic_scored_new_matches.tsv'
  )
  failed_path = (
      ytmusic_logs_dir / f'reddit_{year}-new_ytmusic_failed_new_matches.tsv'
  )

  matched: list[dict[str, Any]] = []
  unmatched: list[dict[str, Any]] = []
  seen_ids: set[str] = set(prev_ids)

  if scored_path.exists():
    sdf = pd.read_csv(scored_path, sep='\t', index_col=0, low_memory=False)
    matched = sdf.to_dict('records')
    seen_ids.update(sdf['reddit_post_id'].dropna().astype(str))
    LOGGER.info('Resumed %d matched rows from %s', len(matched), scored_path)
  if failed_path.exists():
    fdf = pd.read_csv(failed_path, sep='\t', index_col=0, low_memory=False)
    unmatched = fdf.to_dict('records')
    seen_ids.update(fdf['reddit_post_id'].dropna().astype(str))
    LOGGER.info('Resumed %d failed rows from %s', len(unmatched), failed_path)

  new_dir = db_dir / f'new_{year}'
  tsvs = sorted(new_dir.glob('*.tsv'))
  LOGGER.info('Found %d subreddit TSVs in %s', len(tsvs), new_dir)

  ytm = _load_ytm(header_path)
  url_cache: dict[str, dict[str, Any]] = {}
  miss_cache: set[str] = set()
  queries = 0
  skipped_non_song = 0
  skipped_archived = 0
  t0 = time.monotonic()

  for idx, tsv in enumerate(tsvs, start=1):
    raw_sub = re.sub(r'_all$', '', tsv.stem)
    norm_compact = raw_sub.lower().replace('_', '').replace('-', '')
    if _norm_sub(raw_sub) not in active_keys and norm_compact not in active_keys:
      skipped_archived += 1
      continue
    sub = sub_lookup.get(
        _norm_sub(raw_sub), sub_lookup.get(norm_compact, raw_sub)
    )
    try:
      df = pd.read_csv(tsv, sep='\t', index_col=0, low_memory=False)
    except Exception as exc:
      LOGGER.warning('Skipping unreadable TSV %s: %s', tsv, exc)
      continue
    if df.empty or 'title' not in df.columns or 'url' not in df.columns:
      continue

    for row in df.itertuples():
      url = str(getattr(row, 'url', '') or '').strip()
      title = str(getattr(row, 'title', '') or '').strip()
      if not url or not title:
        continue
      if 'youtube' not in url.lower() and 'soundcloud' not in url.lower():
        continue
      post_id = f'{sub}//{url}'
      if post_id in seen_ids:
        continue
      if NON_SONG_PATTERN.search(title):
        skipped_non_song += 1
        seen_ids.add(post_id)
        continue

      title_key, is_album = check_album_scrub_title(title)
      if len(title_key) < 3:
        seen_ids.add(post_id)
        continue

      yt_id = str(getattr(row, 'youtube_id', '') or '').strip()
      if not yt_id:
        yt_id = reddit_scraper_lib.get_yt_video_id(url) or ''

      match: dict[str, Any] = {}
      if url in url_cache:
        match = dict(url_cache[url])
      elif title_key in miss_cache:
        seen_ids.add(post_id)
        continue
      else:
        queries += 1
        if max_queries and queries > max_queries:
          LOGGER.info('Reached --max_queries=%d; checkpointing.', max_queries)
          _save_match_checkpoint(matched, unmatched, scored_path, failed_path)
          return
        res_item = None
        for attempt in range(3):
          try:
            search_filter = 'albums' if is_album else 'songs'
            results = ytm.search(query=title_key, filter=search_filter, limit=1)
            if results:
              res_item = results[0]
            break
          except Exception as exc:
            wait = 2 ** (attempt + 1)
            LOGGER.warning(
                'YTMusic search error (%s) attempt %d; sleeping %ds',
                exc,
                attempt + 1,
                wait,
            )
            time.sleep(wait)
        if sleep_sec > 0:
          time.sleep(sleep_sec)

        if not res_item:
          miss_cache.add(title_key)
          unmatched.append({
              'reddit_title': title,
              'reddit_source_url': url,
              'reddit_key': title_key,
              'reddit_sub': sub,
              'reddit_post_id': post_id,
              'reddit_sub_id': post_id,
              'reddit_aggregator': 'all',
              'manual_label': 'no-match',
          })
          seen_ids.add(post_id)
          if queries % checkpoint_every == 0:
            elapsed = (time.monotonic() - t0) / 60.0
            LOGGER.info(
                'Checkpoint %d/%d subs | queries=%d matched=%d miss=%d %.1fm',
                idx,
                len(tsvs),
                queries,
                len(matched),
                len(unmatched),
                elapsed,
            )
            _save_match_checkpoint(matched, unmatched, scored_path, failed_path)
          continue

        artist_name = ''
        artist_id = ''
        artists = res_item.get('artists') or []
        if artists and isinstance(artists[0], dict):
          artist_name = str(artists[0].get('name', '') or '')
          artist_id = str(artists[0].get('id', '') or '')

        if is_album:
          alb_name = str(res_item.get('title', '') or '')
          match = {
              'is_album': True,
              'ytmusic_title': '',
              'ytmusic_videoId': '',
              'ytmusic_album': alb_name,
              'ytmusic_albumId': str(res_item.get('browseId', '') or ''),
              'ytmusic_artist': artist_name,
              'ytmusic_artistId': artist_id,
              'ytmusic_key': f'{artist_name.lower()} - {scrub_title(alb_name)}',
          }
        else:
          alb_obj = res_item.get('album') or {}
          alb_name = (
              str(alb_obj.get('name', '') or '')
              if isinstance(alb_obj, dict)
              else ''
          )
          alb_id = (
              str(alb_obj.get('id', '') or '')
              if isinstance(alb_obj, dict)
              else ''
          )
          song_title = str(res_item.get('title', '') or '')
          match = {
              'is_album': False,
              'ytmusic_title': song_title,
              'ytmusic_videoId': str(res_item.get('videoId', '') or ''),
              'ytmusic_album': alb_name,
              'ytmusic_albumId': alb_id,
              'ytmusic_artist': artist_name,
              'ytmusic_artistId': artist_id,
              'ytmusic_key': (
                  f'{artist_name.lower()} - {scrub_title(song_title)}'
              ),
          }
        match['ytmusic_duration'] = res_item.get('duration', '')
        match['ytmusic_year'] = res_item.get('year', '')
        match['ytmusic_resultType'] = res_item.get('resultType', '')
        url_cache[url] = dict(match)

      scores = extract_scores(title_key, match.get('ytmusic_key', ''))
      t_set = scores['token_set_ratio']
      t_sort = scores['token_sort_ratio']
      if t_sort < 40 or t_set < 60:
        quality = 0.0
      elif t_sort > 75 or t_set > 75:
        quality = 1.0
      else:
        quality = 0.5

      match.update({
          'manual_label': f'no-label_{date.today().isoformat()}',
          'match_quality': quality,
          'match_score_token_set_ratio': t_set,
          'match_score_token_sort_ratio': t_sort,
          'match_score_title_sim': scores['title_sim'],
          'reddit_title': title,
          'reddit_key': title_key,
          'reddit_sub': sub,
          'reddit_post_id': post_id,
          'reddit_sub_id': post_id,
          'reddit_aggregator': 'all',
          'reddit_source_url': url,
          'youtube_videoId': yt_id,
      })
      matched.append(match)
      seen_ids.add(post_id)

      if queries > 0 and queries % checkpoint_every == 0:
        elapsed = (time.monotonic() - t0) / 60.0
        LOGGER.info(
            'Checkpoint %d/%d subs | queries=%d matched=%d miss=%d %.1fm',
            idx,
            len(tsvs),
            queries,
            len(matched),
            len(unmatched),
            elapsed,
        )
        _save_match_checkpoint(matched, unmatched, scored_path, failed_path)

  _save_match_checkpoint(matched, unmatched, scored_path, failed_path)
  elapsed = (time.monotonic() - t0) / 60.0
  LOGGER.info(
      'Match complete in %.1fm: queries=%d matched=%d miss=%d '
      'skipped_non_song=%d skipped_archived=%d',
      elapsed,
      queries,
      len(matched),
      len(unmatched),
      skipped_non_song,
      skipped_archived,
  )


def run_grade(year: int, ytmusic_logs_dir: Path) -> Path:
  """Grades scored matches with precision rules and updates master DB."""
  scored_path = (
      ytmusic_logs_dir / f'reddit_{year}-new_ytmusic_scored_new_matches.tsv'
  )
  if not scored_path.exists():
    raise FileNotFoundError(f'Scored matches TSV not found: {scored_path}')

  df = pd.read_csv(scored_path, sep='\t', index_col=0, low_memory=False)
  labels: list[str] = []
  for row in df.itertuples():
    title = str(getattr(row, 'reddit_title', '') or '')
    raw_artist = getattr(row, 'ytmusic_artist', '')
    ytm_artist = '' if pd.isna(raw_artist) else str(raw_artist)
    raw_key = getattr(row, 'ytmusic_key', '')
    ytm_key = '' if pd.isna(raw_key) else str(raw_key)
    t_set = float(getattr(row, 'match_score_token_set_ratio', 0) or 0)
    t_sort = float(getattr(row, 'match_score_token_sort_ratio', 0) or 0)
    t_sim = float(getattr(row, 'match_score_title_sim', 0) or 0)
    yt_vid = str(getattr(row, 'youtube_videoId', '') or '').strip()
    ytm_vid = str(getattr(row, 'ytmusic_videoId', '') or '').strip()
    quality = float(getattr(row, 'match_quality', 0) or 0)
    exact_vid = bool(yt_vid and ytm_vid and yt_vid == ytm_vid)

    if NON_SONG_PATTERN.search(title):
      labels.append('fail')
    elif JUNK_YTM_PATTERN.search(ytm_key) or JUNK_YTM_PATTERN.search(
        ytm_artist
    ):
      labels.append('fail')
    elif not exact_vid and JUNK_YTM_PATTERN.search(title):
      labels.append('fail')
    elif exact_vid:
      labels.append('pass')
    elif _has_artist_mismatch(title, ytm_artist):
      labels.append('fail')
    elif quality == 0.0 or t_set < 75:
      labels.append('fail')
    elif t_set >= 92 and t_sort >= 65:
      labels.append('pass')
    elif t_set >= 85 and t_sim >= 70:
      labels.append('pass')
    else:
      labels.append('fail')

  df['manual_label'] = labels
  today_str = date.today().isoformat()
  graded_path = (
      ytmusic_logs_dir
      / f'reddit_{year}-new_ytmusic_scored_new_matches__gemini-graded_'
      f'{today_str}.tsv'
  )
  df.to_csv(graded_path, sep='\t', index=True)
  passed = int((df['manual_label'] == 'pass').sum())
  total = len(df)
  LOGGER.info(
      'Graded %d rows: pass=%d (%.1f%%) fail=%d -> %s',
      total,
      passed,
      (passed / total * 100.0) if total else 0.0,
      total - passed,
      graded_path,
  )

  # Upsert into reddit_all_manual_labels.tsv (preserving historical columns).
  master_path = ytmusic_logs_dir / 'reddit_all_manual_labels.tsv'
  if master_path.exists():
    master_df = pd.read_csv(
        master_path, sep='\t', index_col=0, low_memory=False
    )
    add_df = df.reindex(columns=master_df.columns, fill_value='')
    combined = pd.concat([master_df, add_df], ignore_index=True)
    combined = combined.drop_duplicates(
        subset=['reddit_post_id'], keep='last'
    )
    combined.to_csv(master_path, sep='\t', index=True)
    LOGGER.info(
        'Updated %s: %d -> %d rows',
        master_path,
        len(master_df),
        len(combined),
    )
  return graded_path


def _add_tracks_to_playlist(
    ytm: Any,
    pl_id: str,
    vids: list[str],
    existing_vids: set[str],
) -> int:
  """Adds unique missing tracks to a playlist in batches of 50."""
  to_add = [v for v in dict.fromkeys(vids) if v and v not in existing_vids]
  if not to_add:
    return 0
  added = 0
  for i in range(0, len(to_add), 50):
    batch = to_add[i: i + 50]
    for attempt in range(3):
      try:
        res = ytm.add_playlist_items(pl_id, batch, duplicates=False)
        status = res.get('status') if isinstance(res, dict) else str(res)
        if status and 'FAIL' in str(status).upper():
          LOGGER.warning('Batch add status=%s for %s', status, pl_id)
        else:
          added += len(batch)
          existing_vids.update(batch)
        break
      except Exception as exc:
        wait = 4 * (attempt + 1)
        LOGGER.warning(
            'add_playlist_items error (%s); sleeping %ds', exc, wait
        )
        time.sleep(wait)
    time.sleep(1.0)
  return added


def run_upload(
    year: int,
    ytmusic_dir: Path,
    ytmusic_logs_dir: Path,
    dry_run: bool = False,
) -> None:
  """Uploads graded passing tracks and albums to YouTube Music playlists."""
  yt_dir_str = str(ytmusic_dir.resolve())
  if yt_dir_str not in sys.path:
    sys.path.insert(0, yt_dir_str)
  # pylint: disable=import-outside-toplevel
  from ytmusic_library import YTMusicPlaylists

  graded_files = sorted(
      ytmusic_logs_dir.glob(f'reddit_{year}-new_*gemini-graded*.tsv')
  )
  if not graded_files:
    raise FileNotFoundError(f'No graded TSV found for {year}')
  graded_path = graded_files[-1]
  df = pd.read_csv(graded_path, sep='\t', index_col=0, low_memory=False)
  passing = df[df['manual_label'].astype(str).str.lower() == 'pass'].copy()
  LOGGER.info(
      'Loaded %d passing rows from %s', len(passing), graded_path.name
  )

  header_file = str(ytmusic_dir / 'browser.json')
  pl_tsv_dir = str(ytmusic_dir / 'playlists') + '/'
  y_lib = YTMusicPlaylists(header=header_file, playlist_tsv_dir=pl_tsv_dir)
  y_lib.test_ytmusic_api()
  ytm = y_lib.yt

  lib_map: dict[str, tuple[str, str]] = {}
  for _, row in y_lib.playlists.iterrows():
    title = str(row.get('title', '') or '').strip()
    pid = str(row.get('playlistId', '') or '').strip()
    if title and pid:
      lib_map[title.lower()] = (title, pid)

  banned_vids = set(getattr(y_lib, 'banned_vid_set', set()) or set())
  liked_vids = set(getattr(y_lib, 'liked_vid_set', set()) or set())

  ckpt_path = ytmusic_logs_dir / f'upload_{year}_checkpoint.json'
  completed: set[str] = set()
  if ckpt_path.exists():
    completed = set(json.loads(ckpt_path.read_text(encoding='utf-8')))

  def save_ckpt() -> None:
    ckpt_path.write_text(
        json.dumps(sorted(completed), indent=2), encoding='utf-8'
    )

  # Separate albums and tracks.
  is_alb_col = passing['is_album'].astype(str).str.lower().isin(
      ('true', '1', '1.0')
  )
  passing_albums = passing[is_alb_col].copy()
  passing_tracks = passing[~is_alb_col].copy()

  # Aggregate target track queues via MERGE_MAP.
  target_queues: dict[str, list[str]] = {}
  target_display: dict[str, str] = {}

  for _, row in passing_tracks.iterrows():
    vid = str(row.get('ytmusic_videoId', '') or '').strip()
    sub = str(row.get('reddit_sub', '') or '').strip()
    if not vid or not sub or vid in banned_vids:
      continue
    if vid in liked_vids:
      raw_title = f'xr {sub}'
    else:
      raw_title = f'xr {sub} radio'
    target_title = subreddit_config.resolve_playlist_target(raw_title)
    key = target_title.lower()
    target_display.setdefault(key, target_title)
    target_queues.setdefault(key, []).append(vid)

  # Expand passing albums and route via album threshold / allowlist.
  album_queues: dict[str, list[str]] = {}
  album_display: dict[str, str] = {}
  if not passing_albums.empty:
    for sub, grp in passing_albums.groupby(
        passing_albums['reddit_sub'].astype(str).str.strip().str.lower()
    ):
      alb_ids = [
          str(x).strip()
          for x in grp['ytmusic_albumId'].dropna().unique()
          if str(x).strip()
      ]
      if not alb_ids:
        continue
      vids: list[str] = []
      for alb_id in alb_ids:
        try:
          alb_info = ytm.get_album(alb_id)
          for tr in alb_info.get('tracks', []) or []:
            v = str(tr.get('videoId', '') or '').strip()
            if v and v not in banned_vids:
              vids.append(v)
        except Exception as exc:
          LOGGER.warning('Failed to expand album %s: %s', alb_id, exc)
        time.sleep(0.2)
      vids = list(dict.fromkeys(vids))
      if not vids:
        continue
      use_albums = (
          subreddit_config.should_create_albums_playlist(sub, len(alb_ids))
          and len(vids) >= 50
      )
      if use_albums:
        raw_alb = f'xr {sub} albums'
        tgt = subreddit_config.resolve_playlist_target(raw_alb)
        key = tgt.lower()
        album_display.setdefault(key, tgt)
        album_queues.setdefault(key, []).extend(vids)
      else:
        raw_rad = f'xr {sub} radio'
        tgt = subreddit_config.resolve_playlist_target(raw_rad)
        key = tgt.lower()
        target_display.setdefault(key, tgt)
        target_queues.setdefault(key, []).extend(vids)

  # Merge track + album queues for upload loop.
  all_jobs: list[tuple[str, str, list[str]]] = []
  for key, vids in sorted(target_queues.items()):
    all_jobs.append(('tracks', target_display[key], vids))
  for key, vids in sorted(album_queues.items()):
    all_jobs.append(('albums', album_display[key], vids))

  LOGGER.info('Prepared %d target playlist upload jobs', len(all_jobs))
  total_added = 0
  created_pls: list[str] = []
  skipped_small: list[tuple[str, int]] = []

  min_new = subreddit_config.MIN_TRACKS_FOR_NEW_PLAYLIST
  for kind, title, raw_vids in all_jobs:
    ckpt_key = f'{kind}::{title.lower()}'
    if ckpt_key in completed:
      continue
    unique_vids = list(dict.fromkeys(raw_vids))
    existing = lib_map.get(title.lower())
    if existing:
      actual_title, pl_id = existing
      if dry_run:
        LOGGER.info('[DRY] Update %s: up to %d tracks',
                    actual_title, len(unique_vids))
        continue
      try:
        info = ytm.get_playlist(pl_id, limit=None)
        existing_vids = {
            str(t['videoId'])
            for t in (info.get('tracks') or [])
            if t.get('videoId')
        }
      except Exception as exc:
        LOGGER.warning('Failed to fetch %s (%s): %s', actual_title, pl_id, exc)
        continue
      added = _add_tracks_to_playlist(ytm, pl_id, unique_vids, existing_vids)
      total_added += added
      LOGGER.info('Updated "%s": +%d new tracks', actual_title, added)
    else:
      if len(unique_vids) < min_new:
        skipped_small.append((title, len(unique_vids)))
        LOGGER.info(
            'Skipping new playlist "%s" (%d < %d floor)',
            title,
            len(unique_vids),
            min_new,
        )
        completed.add(ckpt_key)
        save_ckpt()
        continue
      if dry_run:
        LOGGER.info('[DRY] Create "%s": %d tracks', title, len(unique_vids))
        continue
      try:
        pl_id = ytm.create_playlist(
            title=title,
            description=f'Reddit scraper {year} curated playlist',
            privacy_status='PRIVATE',
        )
        added = _add_tracks_to_playlist(ytm, pl_id, unique_vids, set())
        total_added += added
        created_pls.append(title)
        lib_map[title.lower()] = (title, pl_id)
        LOGGER.info('Created "%s": +%d tracks', title, added)
      except Exception as exc:
        LOGGER.warning('Failed to create "%s": %s', title, exc)
        continue
    completed.add(ckpt_key)
    save_ckpt()
    time.sleep(2.0)

  LOGGER.info(
      'Upload finished: total_added=%d created=%d skipped_small=%d',
      total_added,
      len(created_pls),
      len(skipped_small),
  )
  if created_pls:
    LOGGER.info('Created playlists: %s', created_pls)


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
  """Parses CLI arguments for the YTMusic sync pipeline."""
  parser = argparse.ArgumentParser(
      description='Match, grade, and upload Reddit scrape logs to YTMusic.'
  )
  parser.add_argument(
      '--phase',
      required=True,
      choices=('match', 'grade', 'upload'),
      help='Pipeline phase to run.',
  )
  parser.add_argument('--year', default=2026, type=int, help='Target year.')
  parser.add_argument('--db_dir', default='db', type=str)
  parser.add_argument('--ytmusic_dir', default='../ytmusic', type=str)
  parser.add_argument('--ytmusic_logs_dir', default='logs/ytmusic', type=str)
  parser.add_argument('--dry_run', action='store_true')
  parser.add_argument('--max_queries', default=0, type=int)
  parser.add_argument('--sleep_sec', default=0.05, type=float)
  return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
  """Dispatches the requested sync phase."""
  logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
  args = parse_args(argv)
  yt_dir = Path(args.ytmusic_dir)
  yt_logs = Path(args.ytmusic_logs_dir)
  if args.phase == 'match':
    run_match(
        year=args.year,
        db_dir=Path(args.db_dir),
        ytmusic_logs_dir=yt_logs,
        header_path=yt_dir / 'browser.json',
        sleep_sec=args.sleep_sec,
        max_queries=args.max_queries,
    )
  elif args.phase == 'grade':
    run_grade(year=args.year, ytmusic_logs_dir=yt_logs)
  elif args.phase == 'upload':
    run_upload(
        year=args.year,
        ytmusic_dir=yt_dir,
        ytmusic_logs_dir=yt_logs,
        dry_run=args.dry_run,
    )
  return 0


if __name__ == '__main__':
  raise SystemExit(main())
