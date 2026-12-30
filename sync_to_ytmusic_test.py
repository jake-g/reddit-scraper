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
          {
              'reddit_title': 'Redbone - Come and Get Your Love',
              'reddit_post_id': 'sub//5',
              'ytmusic_key': 'zzang karaoke - come and get your love',
              'ytmusic_artist': 'zzang karaoke',
              'match_score_token_set_ratio': 100,
              'match_score_token_sort_ratio': 100,
              'match_score_title_sim': 100,
              'match_quality': 1.0,
              'youtube_videoId': 'k1',
              'ytmusic_videoId': 'k2',
          },
          {
              'reddit_title': 'George Michael - Careless Whisper',
              'reddit_post_id': 'sub//6',
              'ytmusic_key': 'the george michael tribute - careless whisper',
              'ytmusic_artist': 'the george michael tribute',
              'match_score_token_set_ratio': 100,
              'match_score_token_sort_ratio': 100,
              'match_score_title_sim': 100,
              'match_quality': 1.0,
              'youtube_videoId': 't1',
              'ytmusic_videoId': 't2',
          },
          {
              'reddit_title': 'The Hollies - Long Cool Woman',
              'reddit_post_id': 'sub//7',
              'ytmusic_key': 'lbstone - long cool woman',
              'ytmusic_artist': 'LBStone',
              'match_score_token_set_ratio': 88,
              'match_score_token_sort_ratio': 70,
              'match_score_title_sim': 70,
              'match_quality': 1.0,
              'youtube_videoId': 'h1',
              'ytmusic_videoId': 'h2',
          },
          {
              'reddit_title': 'Royksopp - Silver Cruiser',
              'reddit_post_id': 'sub//8',
              'ytmusic_key': 'röyksopp - silver cruiser',
              'ytmusic_artist': 'Röyksopp',
              'match_score_token_set_ratio': 95,
              'match_score_token_sort_ratio': 95,
              'match_score_title_sim': 95,
              'match_quality': 1.0,
              'youtube_videoId': 'r1',
              'ytmusic_videoId': 'r2',
          },
          {
              'reddit_title': 'At The Drive In - Cosmonaut',
              'reddit_post_id': 'sub//9',
              'ytmusic_key': 'at the drive-in - cosmonaut',
              'ytmusic_artist': 'At The Drive-In',
              'match_score_token_set_ratio': 100,
              'match_score_token_sort_ratio': 100,
              'match_score_title_sim': 100,
              'match_quality': 1.0,
              'youtube_videoId': 'a1',
              'ytmusic_videoId': 'a2',
          },
          {
              'reddit_title': 'I. A. O. - Clan [Mongol Hordes]',
              'reddit_post_id': 'sub//10',
              'ytmusic_key': 'i.a.o - clan (mongol hordes)',
              'ytmusic_artist': 'I.A.O',
              'match_score_token_set_ratio': 100,
              'match_score_token_sort_ratio': 100,
              'match_score_title_sim': 100,
              'match_quality': 1.0,
              'youtube_videoId': 'i1',
              'ytmusic_videoId': 'i2',
          },
          {
              'reddit_title': 'Wishmaster',
              'reddit_post_id': 'sub//11',
              'ytmusic_key': 'big dead - wishmaster',
              'ytmusic_artist': 'Big Dead',
              'match_score_token_set_ratio': 100,
              'match_score_token_sort_ratio': 68,
              'match_score_title_sim': 33,
              'match_quality': 1.0,
              'youtube_videoId': 'w1',
              'ytmusic_videoId': 'w2',
          },
          {
              'reddit_title': 'FACS "When You Say" (Official Video)',
              'reddit_post_id': 'sub//12',
              'ytmusic_key': 'facs - when you say',
              'ytmusic_artist': 'FACS',
              'match_score_token_set_ratio': 100,
              'match_score_token_sort_ratio': 100,
              'match_score_title_sim': 100,
              'match_quality': 1.0,
              'youtube_videoId': 'f1',
              'ytmusic_videoId': 'f2',
          },
      ])
      scored_path = logs_dir / 'reddit_2026-new_ytmusic_scored_new_matches.tsv'
      scored.to_csv(scored_path, sep='\t', index=True)

      graded_path = sync_to_ytmusic.run_grade(2026, logs_dir)
      graded = pd.read_csv(graded_path, sep='\t', index_col=0)
      self.assertEqual(
          graded['manual_label'].tolist(),
          [
              'pass',
              'pass',
              'fail',
              'fail',
              'fail',
              'fail',
              'fail',
              'pass',
              'pass',
              'pass',
              'fail',
              'pass',
          ],
      )


if __name__ == '__main__':
  unittest.main()
