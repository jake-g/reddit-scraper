"""Deduplicates newly scraped Reddit TSV logs into `db/new_<YEAR>/`.

Ports the core logic of `notebooks/merge_reddit_logs.ipynb` into a reusable,
cross-platform CLI module following Google Python Style Guide.
"""

from __future__ import annotations

import argparse
import logging
from pathlib import Path
import re
from typing import Any

import pandas as pd

LOGGER = logging.getLogger(__name__)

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


def _norm_sub(name: str) -> str:
  """Returns lowercase subreddit key with hyphens unified."""
  return re.sub(r'[_\s]+', '-', str(name).strip().lower())


def _extract_sub_from_raw_log(path: Path) -> str | None:
  """Extracts subreddit name from `<sub_name>_<sort>-<range>_<n>_<ts>.tsv`."""
  toks = path.stem.split('_')
  if len(toks) == 4:
    return _norm_sub(toks[0])
  return None


def _extract_sub_from_db_file(path: Path) -> str:
  """Extracts subreddit name from `<sub_name>_all.tsv`."""
  return _norm_sub(re.sub(r'_all$', '', path.stem))


def load_existing_keys(db_dir: Path, exclude_year: int) -> dict[str, set[str]]:
  """Loads historical titles and URLs per subreddit to prevent duplicates.

  Args:
    db_dir: Path to `db/` containing `uploaded/` and `new_YYYY/` folders.
    exclude_year: Target year folder to exclude from dedupe baseline.

  Returns:
    Mapping of normalized subreddit name to set of seen titles/URLs.
  """
  seen: dict[str, set[str]] = {}
  if not db_dir.exists():
    return seen

  folders: list[Path] = []
  uploaded = db_dir / 'uploaded'
  if uploaded.is_dir():
    folders.append(uploaded)
  for child in sorted(db_dir.iterdir()):
    if not child.is_dir():
      continue
    match = re.fullmatch(r'new_(\d{4})', child.name)
    if match and int(match.group(1)) != int(exclude_year):
      folders.append(child)

  for folder in folders:
    for tsv in sorted(folder.glob('*.tsv')):
      sub = _extract_sub_from_db_file(tsv)
      bucket = seen.setdefault(sub, set())
      try:
        df = pd.read_csv(
            tsv,
            sep='\t',
            index_col=0,
            usecols=lambda c: c in ('title', 'url', 'Unnamed: 0'),
            low_memory=False,
        )
      except Exception as exc:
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
  """Merges raw scraped TSVs into deduplicated `db/new_<year>/<sub_all>.tsv`.

  Args:
    year: Target year (e.g., 2026).
    log_dirs: Directories containing `<sub_sort_n_ts>.tsv` files.
    db_dir: Path to `db/` directory.
    exclude_subs: Optional set of normalized subreddit names to skip.

  Returns:
    Summary dictionary with counts of files, raw rows, new rows, and dupes.
  """
  excluded = {_norm_sub(s) for s in (exclude_subs or set())}
  seen = load_existing_keys(db_dir, exclude_year=year)
  new_rows_by_sub: dict[str, list[dict[str, Any]]] = {}

  raw_files: list[Path] = []
  for log_dir in log_dirs:
    if log_dir.is_dir():
      raw_files.extend(sorted(log_dir.glob('*.tsv')))

  raw_total = 0
  new_total = 0
  dupe_total = 0
  files_processed = 0

  for tsv in raw_files:
    sub = _extract_sub_from_raw_log(tsv)
    if not sub:
      continue
    if sub in excluded:
      LOGGER.info('Skipping excluded subreddit log: %s', tsv.name)
      continue
    try:
      df = pd.read_csv(tsv, sep='\t', index_col=0, low_memory=False)
    except Exception as exc:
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
      record = {col: row.get(col, '') for col in EXPECTED_COLS}
      sub_list.append(record)
      new_total += 1

  out_dir = db_dir / f'new_{year}'
  out_dir.mkdir(parents=True, exist_ok=True)
  subs_written = 0
  for sub, rows in sorted(new_rows_by_sub.items()):
    if not rows:
      continue
    out_path = out_dir / f'{sub}_all.tsv'
    out_df = pd.DataFrame(rows, columns=EXPECTED_COLS)
    out_df.to_csv(out_path, sep='\t', index=True, header=True)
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
      'Merged %d files into %s: %d subs, %d new rows (%d dupes skipped of %d)',
      files_processed,
      out_dir,
      subs_written,
      new_total,
      dupe_total,
      raw_total,
  )
  return summary


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
  """Parses CLI arguments for merging Reddit scrape logs."""
  parser = argparse.ArgumentParser(
      description='Merge raw Reddit scrape logs into db/new_<YEAR>.'
  )
  parser.add_argument('--year', required=True, type=int, help='Target year.')
  parser.add_argument(
      '--log_dirs',
      nargs='+',
      default=['logs', 'logs/2026_all'],
      help='One or more directories containing raw scraped TSV logs.',
  )
  parser.add_argument(
      '--db_dir',
      default='db',
      type=str,
      help='Path to db/ directory (default: db).',
  )
  return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
  """Runs the log merge workflow."""
  logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
  args = parse_args(argv)
  merge_logs_for_year(
      year=args.year,
      log_dirs=[Path(p) for p in args.log_dirs],
      db_dir=Path(args.db_dir),
  )
  return 0


if __name__ == '__main__':
  raise SystemExit(main())
