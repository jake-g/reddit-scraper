"""Unit tests for sync_to_ytmusic.py."""

from pathlib import Path
import tempfile
import unittest

import pandas as pd

import sync_to_ytmusic


class TestSyncToYtmusic(unittest.TestCase):
  """Tests title scrubbing, fuzzy scoring, and grading rules."""

  def test_scrub_title_and_album_detection(self) -> None:
    cleaned, is_album = sync_to_ytmusic.check_album_scrub_title(
        'Boards of Canada - Roygbiv (Official Music Video)'
    )
    self.assertFalse(is_album)
    self.assertEqual(cleaned, 'boards of canada - roygbiv')

    cleaned_alb, is_alb = sync_to_ytmusic.check_album_scrub_title(
        'Pink Floyd - Wish You Were Here [Full Album]'
    )
    self.assertTrue(is_alb)
    self.assertIn('pink floyd', cleaned_alb)

  def test_extract_scores(self) -> None:
    exact = sync_to_ytmusic.extract_scores(
        'kelly clarkson - since u been gone',
        'kelly clarkson - since u been gone',
    )
    self.assertEqual(exact['token_set_ratio'], 100)
    self.assertEqual(exact['token_sort_ratio'], 100)
    self.assertEqual(exact['title_sim'], 100)

    bad = sync_to_ytmusic.extract_scores(
        'janet jackson - all for you',
        'star killer - all for you',
    )
    self.assertLess(bad['token_set_ratio'], 75)
    self.assertLess(bad['title_sim'], 60)

  def test_run_grade_rules(self) -> None:
    with tempfile.TemporaryDirectory() as tmp:
      logs_dir = Path(tmp)
      scored = pd.DataFrame([
          {
              'reddit_title': 'Exact Video Song',
              'reddit_post_id': 'sub//1',
              'match_score_token_set_ratio': 70,
              'match_score_token_sort_ratio': 60,
              'match_score_title_sim': 50,
              'match_quality': 0.5,
              'youtube_videoId': 'abc123',
              'ytmusic_videoId': 'abc123',
          },
          {
              'reddit_title': 'Artist - Great Track',
              'reddit_post_id': 'sub//2',
              'match_score_token_set_ratio': 100,
              'match_score_token_sort_ratio': 100,
              'match_score_title_sim': 100,
              'match_quality': 1.0,
              'youtube_videoId': 'x',
              'ytmusic_videoId': 'y',
          },
          {
              'reddit_title': 'Low Score Track',
              'reddit_post_id': 'sub//3',
              'match_score_token_set_ratio': 64,
              'match_score_token_sort_ratio': 62,
              'match_score_title_sim': 42,
              'match_quality': 0.5,
              'youtube_videoId': 'x2',
              'ytmusic_videoId': 'y2',
          },
          {
              'reddit_title': 'DJ Foo - Full Vinyl DJ Set (70 minutes)',
              'reddit_post_id': 'sub//4',
              'match_score_token_set_ratio': 100,
              'match_score_token_sort_ratio': 100,
              'match_score_title_sim': 100,
              'match_quality': 1.0,
              'youtube_videoId': 'x3',
              'ytmusic_videoId': 'x3',
          },
      ])
      scored_path = logs_dir / 'reddit_2026-new_ytmusic_scored_new_matches.tsv'
      scored.to_csv(scored_path, sep='\t', index=True)

      graded_path = sync_to_ytmusic.run_grade(2026, logs_dir)
      graded = pd.read_csv(graded_path, sep='\t', index_col=0)
      self.assertEqual(
          graded['manual_label'].tolist(),
          ['pass', 'pass', 'fail', 'fail'],
      )


if __name__ == '__main__':
  unittest.main()
