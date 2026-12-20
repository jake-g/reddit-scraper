"""Unit tests for merge_reddit_logs.py."""

from pathlib import Path
import tempfile
import unittest

import pandas as pd

import merge_reddit_logs


class TestMergeRedditLogs(unittest.TestCase):
  """Tests deduplication and schema preservation in merge_reddit_logs."""

  def _write_raw(self, path: Path, rows: list[dict[str, object]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    df = pd.DataFrame(rows, columns=merge_reddit_logs.EXPECTED_COLS)
    df.to_csv(path, sep='\t', index=True)

  def test_dedupes_against_history_and_across_log_dirs(self) -> None:
    with tempfile.TemporaryDirectory() as tmp:
      root = Path(tmp)
      db_dir = root / 'db'
      logs_year = root / 'logs'
      logs_all = root / 'logs' / '2026_all'

      # Prior 2025 db entry (should be skipped).
      self._write_raw(
          db_dir / 'new_2025' / 'indie_all.tsv',
          [{
              'reddit': 'indie',
              'title': 'Old Song',
              'url': 'https://youtube.com/watch?v=old',
          }],
      )
      # New 2026 year log: 1 dupe (by title), 1 new.
      self._write_raw(
          logs_year / 'indie_top-year_1000_1700000001.tsv',
          [
              {
                  'reddit': 'indie',
                  'title': 'Old Song',
                  'url': 'https://youtube.com/watch?v=old2',
              },
              {
                  'reddit': 'indie',
                  'title': 'New Song 1',
                  'url': 'https://youtube.com/watch?v=new1',
              },
          ],
      )
      # New 2026 top-all log: 1 dupe (by url), 1 new.
      self._write_raw(
          logs_all / 'indie_top-all_1000_1700000002.tsv',
          [
              {
                  'reddit': 'indie',
                  'title': 'Alt Title New Song 1',
                  'url': 'https://youtube.com/watch?v=new1',
              },
              {
                  'reddit': 'indie',
                  'title': 'Classic Song',
                  'url': 'https://youtube.com/watch?v=cls',
              },
          ],
      )
      # Non-matching stats file should be ignored cleanly.
      pd.DataFrame({'sub': ['indie']}).to_csv(
          logs_year / 'scrape_run_stats_2026.tsv', sep='\t', index=False
      )

      summary = merge_reddit_logs.merge_logs_for_year(
          year=2026,
          log_dirs=[logs_year, logs_all],
          db_dir=db_dir,
      )
      self.assertEqual(summary['files_processed'], 2)
      self.assertEqual(summary['new_rows'], 2)
      self.assertEqual(summary['duplicates'], 2)
      self.assertEqual(summary['subs_written'], 1)

      out_df = pd.read_csv(
          db_dir / 'new_2026' / 'indie_all.tsv', sep='\t', index_col=0
      )
      self.assertEqual(list(out_df.columns), merge_reddit_logs.EXPECTED_COLS)
      self.assertEqual(
          sorted(out_df['title'].tolist()), ['Classic Song', 'New Song 1']
      )


if __name__ == '__main__':
  unittest.main()
