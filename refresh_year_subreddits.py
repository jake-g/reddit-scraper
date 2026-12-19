"""Cross-platform yearly runner for Reddit music discovery scraping.

Reads active subreddits from subreddit_config.py and invokes scrape_subs.py.
"""

from __future__ import annotations

import argparse
from datetime import date
import logging
from pathlib import Path
import subprocess
import sys

import subreddit_config

LOGGER = logging.getLogger(__name__)


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
  """Parses command-line arguments for the yearly refresh runner.

  Args:
    argv: Optional argument list; defaults to sys.argv[1:].

  Returns:
    Parsed argparse namespace.
  """
  parser = argparse.ArgumentParser(
      description='Run yearly Reddit music discovery scrape.'
  )
  parser.add_argument(
      '--dry-run',
      action='store_true',
      help='Print target counts and command without scraping Reddit.',
  )
  parser.add_argument(
      '--sort',
      default='top',
      type=str,
      help='Reddit sort order (default: top).',
  )
  parser.add_argument(
      '--time_range',
      default='year',
      type=str,
      help='Reddit time filter (default: year).',
  )
  parser.add_argument(
      '--num_posts',
      default=1000,
      type=int,
      help='Max number of posts per subreddit (default: 1000).',
  )
  parser.add_argument(
      '--cache_dir',
      default='logs',
      type=str,
      help='Directory where cached TSV logs are saved (default: logs).',
  )
  parser.add_argument(
      '--no-cache',
      action='store_true',
      help='Disable --use_cache when invoking scrape_subs.py.',
  )
  parser.add_argument(
      '--subs',
      default=None,
      type=str,
      help='Optional comma-separated subreddit override.',
  )
  parser.add_argument(
      '--stats_out',
      default=None,
      type=str,
      help='Optional path for per-subreddit run stats TSV.',
  )
  return parser.parse_args(argv)


def _build_scrape_command(
    script_dir: Path,
    args: argparse.Namespace,
    targets: list[str],
    stats_out: str,
) -> list[str]:
  """Builds the subprocess command line for scrape_subs.py."""
  cmd = [
      sys.executable,
      str(script_dir / 'scrape_subs.py'),
      f'--sort={args.sort}',
      f'--time_range={args.time_range}',
      f'--num_posts={args.num_posts}',
      f'--cache_dir={args.cache_dir}',
      f'--stats_out={stats_out}',
      '--log_filenames',
      f'--subs={",".join(targets)}',
  ]
  if not args.no_cache:
    cmd.append('--use_cache')
  return cmd


def main(argv: list[str] | None = None) -> int:
  """Executes the yearly subreddit refresh workflow.

  Args:
    argv: Optional argument list; defaults to sys.argv[1:].

  Returns:
    Process exit code (0 on success).
  """
  logging.basicConfig(
      level=logging.INFO,
      format='%(levelname)s: %(message)s',
  )
  args = parse_args(argv)

  total_candidates = sum(
      len(subs) for subs in subreddit_config.CLUSTERS.values()
  )
  if args.subs:
    targets = [s.strip() for s in args.subs.split(',') if s.strip()]
  else:
    targets = subreddit_config.get_active_subreddits()

  active_lower = {s.lower() for s in targets}
  purgatory_active = [
      s for s in subreddit_config.PURGATORY_SUBS if s.lower() in active_lower
  ]

  LOGGER.info('------------------------------------------------------------')
  LOGGER.info('Reddit Scraper: YEARLY UPDATE')
  LOGGER.info('------------------------------------------------------------')
  LOGGER.info('Sort / Time Range : %s / %s', args.sort, args.time_range)
  LOGGER.info('Max Posts / Sub   : %d', args.num_posts)
  LOGGER.info('Cluster Entries   : %d', total_candidates)
  LOGGER.info('Banned List       : %d', len(subreddit_config.BANNED_SUBS))
  LOGGER.info('Graveyard Entries : %d', len(subreddit_config.GRAVEYARD))
  LOGGER.info('Active Targets    : %d', len(targets))
  LOGGER.info('Purgatory Active  : %d', len(purgatory_active))
  LOGGER.info('Cache Enabled     : %s', not args.no_cache)
  LOGGER.info('------------------------------------------------------------')

  if not targets:
    LOGGER.error('Target subreddit list is empty.')
    return 1

  script_dir = Path(__file__).resolve().parent
  year = date.today().year
  stats_out = args.stats_out or str(
      Path('reports') / 'data' / f'scrape_run_stats_{year}.tsv'
  )
  cmd = _build_scrape_command(script_dir, args, targets, stats_out)
  LOGGER.info('Stats Output      : %s', stats_out)

  if args.dry_run:
    preview_cmd = [c for c in cmd if not c.startswith('--subs=')]
    LOGGER.info('Dry run enabled; skipping scrape execution.')
    LOGGER.info('Targets: %s', ', '.join(targets))
    LOGGER.info(
        'Command preview: %s --subs=<%d subs>',
        ' '.join(preview_cmd),
        len(targets),
    )
    return 0

  LOGGER.info('Starting scrape_subs.py for %d subreddits...', len(targets))
  result = subprocess.run(cmd, cwd=script_dir, check=False)
  LOGGER.info('Yearly update finished with exit code %d.', result.returncode)
  return result.returncode


if __name__ == '__main__':
  raise SystemExit(main())
