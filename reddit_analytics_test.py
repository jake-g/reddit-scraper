"""Unit tests for reddit_analytics.py."""

from pathlib import Path
import tempfile
import unittest

import pandas as pd

import reddit_analytics


class TestRedditAnalytics(unittest.TestCase):
  """Tests history consolidation, idempotency, metrics, and report output."""

  def _write_tsv(self, path: Path, df: pd.DataFrame) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(path, sep='\t', index=False)

  def test_consolidate_and_upsert_idempotency(self) -> None:
    with tempfile.TemporaryDirectory() as tmp:
      root = Path(tmp)
      db_dir = root / 'db'
      graded_dir = root / 'graded'
      reports_dir = root / 'reports'
      data_dir = reports_dir / 'data'

      # Baseline uploaded (2020) and 2025 db snapshots.
      self._write_tsv(
          db_dir / 'uploaded' / 'indie_all.tsv',
          pd.DataFrame({'title': ['a', 'b', 'c']}),
      )
      self._write_tsv(
          db_dir / 'new_2025' / 'indie_all.tsv',
          pd.DataFrame({'title': ['x', 'y']}),
      )
      self._write_tsv(
          db_dir / 'new_2025' / 'punk-rock_all.tsv',
          pd.DataFrame({'title': ['p1', 'p2', 'p3', 'p4']}),
      )
      self._write_tsv(
          db_dir / 'new_2025' / 'deathmetal_all.tsv',
          pd.DataFrame({'title': ['d1', 'd2']}),
      )

      # 2026 run stats TSV.
      self._write_tsv(
          data_dir / 'scrape_run_stats_2026.tsv',
          pd.DataFrame([{
              'sub': 'reggae',
              'status': 'saved',
              'posts_fetched': 42,
          }]),
      )

      # 2025 Gemini-graded TSV.
      self._write_tsv(
          graded_dir / 'reddit_2025-new_gemini-graded_2025-12-13.tsv',
          pd.DataFrame([
              {'reddit_sub': 'indie', 'manual_label': 'pass', 'is_album': True},
              {'reddit_sub': 'indie', 'manual_label': 'fail', 'is_album': False},
              {'reddit_sub': 'indie', 'manual_label': 'pass', 'is_album': False},
          ]),
      )

      # YTMusic playlists fixture (includes merge target xr metal radio).
      yt_tsv = root / '_playlists.tsv'
      self._write_tsv(
          yt_tsv,
          pd.DataFrame([
              {'title': 'xr indie radio', 'trackCount': 120},
              {'title': 'xr reggae albums', 'trackCount': 353},
              {'title': 'xr Sludge radio', 'trackCount': 6},
              {'title': 'xr metal radio', 'trackCount': 888},
          ]),
      )

      df = reddit_analytics.consolidate_history(db_dir, graded_dir, data_dir)
      self.assertEqual(list(df.columns), reddit_analytics.HISTORY_COLUMNS)

      indie_2025 = df[(df['year'] == 2025) & (df['sub'] == 'indie')].iloc[0]
      self.assertEqual(indie_2025['posts_scraped'], 2)
      self.assertEqual(indie_2025['posts_matched'], 3)
      self.assertEqual(indie_2025['posts_passed'], 2)
      self.assertAlmostEqual(indie_2025['pass_rate'], round(2 / 3, 4))
      self.assertEqual(indie_2025['albums_passed'], 1)

      punk_2025 = df[(df['year'] == 2025) & (df['sub'] == 'Punk_Rock')].iloc[0]
      self.assertEqual(punk_2025['posts_scraped'], 4)

      reggae_2026 = df[(df['year'] == 2026) & (df['sub'] == 'reggae')].iloc[0]
      self.assertEqual(reggae_2026['posts_scraped'], 42)
      self.assertEqual(reggae_2026['scrape_status'], 'saved')

      # Persist and confirm re-run WITHOUT db/ preserves all prior rows.
      df.to_csv(data_dir / 'scrape_history.tsv', sep='\t', index=False)
      df_reloaded = reddit_analytics.consolidate_history(
          root / 'missing_db',
          root / 'missing_graded',
          data_dir,
      )
      self.assertEqual(len(df_reloaded), len(df))

      # End-to-end metrics (including merge target resolution) and 7 plots.
      yt_xr = reddit_analytics.load_ytmusic_xr_playlists(yt_tsv)
      all_pls = reddit_analytics.load_all_ytmusic_playlists(yt_tsv)
      metrics = reddit_analytics.build_yearly_metrics(
          df_reloaded, yt_xr, all_pls
      )
      for col in ('merge_target', 'target_yt_tracks', 'years_active'):
        self.assertIn(col, metrics.columns)

      dm_row = metrics[metrics['sub'] == 'DeathMetal'].iloc[0]
      self.assertEqual(dm_row['merge_target'], 'xr metal radio')
      self.assertEqual(dm_row['target_yt_tracks'], 888)
      self.assertEqual(dm_row['years_active'], 1)

      sludge_row = metrics[metrics['sub'] == 'Sludge'].iloc[0]
      self.assertEqual(sludge_row['recommendation'], 'revisit_purgatory')

      plots = reddit_analytics.generate_plots(
          df_reloaded, yt_xr, reports_dir / 'plots', metrics
      )
      self.assertEqual(len(plots), 7)
      for name in plots:
        self.assertTrue((reports_dir / 'plots' / name).exists())

      report_md = reports_dir / 'historical_scrape_report.md'
      reddit_analytics.write_markdown_report(
          df_reloaded, metrics, yt_xr, report_md
      )
      text = report_md.read_text(encoding='utf-8')
      self.assertIn('> **Navigation**:', text)
      self.assertIn('# Reddit Scraper Historical Report', text)
      self.assertIn('reggae', text)


if __name__ == '__main__':
  unittest.main()
