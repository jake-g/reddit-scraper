"""Unit tests for subreddit_config.py."""

import unittest

import subreddit_config


class TestSubredditConfig(unittest.TestCase):
  """Tests for subreddit configuration invariants and helpers."""

  def test_no_case_insensitive_duplicates_in_active(self) -> None:
    active = subreddit_config.get_active_subreddits()
    lowered = [s.lower() for s in active]
    self.assertEqual(len(lowered), len(set(lowered)))
    self.assertGreater(len(active), 150)

  def test_no_overlap_with_banned_or_graveyard(self) -> None:
    active_keys = {
        subreddit_config._normalize_sub(s)
        for s in subreddit_config.get_active_subreddits()
    }
    banned_keys = {
        subreddit_config._normalize_sub(s)
        for s in subreddit_config.BANNED_SUBS
    }
    graveyard_keys = {
        subreddit_config._normalize_sub(entry['sub'])
        for entry in subreddit_config.GRAVEYARD
    }
    self.assertTrue(active_keys.isdisjoint(banned_keys))
    self.assertTrue(active_keys.isdisjoint(graveyard_keys))

  def test_all_purgatory_subs_are_active(self) -> None:
    active_keys = {
        subreddit_config._normalize_sub(s)
        for s in subreddit_config.get_active_subreddits()
    }
    for sub in subreddit_config.PURGATORY_SUBS:
      self.assertIn(
          subreddit_config._normalize_sub(sub),
          active_keys,
          msg=f'Purgatory sub not active: {sub}',
      )

  def test_graveyard_entries_have_required_fields(self) -> None:
    for entry in subreddit_config.GRAVEYARD:
      self.assertIn('sub', entry)
      self.assertIn('date', entry)
      self.assertIn('reason', entry)
      self.assertTrue(entry['sub'])
      self.assertTrue(entry['date'])
      self.assertTrue(entry['reason'])

  def test_resolve_playlist_target_case_insensitive(self) -> None:
    self.assertEqual(
        subreddit_config.resolve_playlist_target('xr popheads radio'),
        'xr 2020smusic radio',
    )
    self.assertEqual(
        subreddit_config.resolve_playlist_target('XR POPHEADS RADIO'),
        'xr 2020smusic radio',
    )
    self.assertEqual(
        subreddit_config.resolve_playlist_target('xr BedroomPop radio'),
        'xr indie radio',
    )
    self.assertEqual(
        subreddit_config.resolve_playlist_target('xr unknownsub radio'),
        'xr unknownsub radio',
    )

  def test_should_create_albums_playlist(self) -> None:
    # Allowlisted sub passes even with fewer albums.
    self.assertTrue(
        subreddit_config.should_create_albums_playlist('PsychedelicRock', 1)
    )
    self.assertTrue(
        subreddit_config.should_create_albums_playlist('PostRock', 0)
    )
    # Non-allowlisted sub requires >= MIN_UNIQUE_ALBUMS_FOR_NEW_PLAYLIST.
    threshold = subreddit_config.MIN_UNIQUE_ALBUMS_FOR_NEW_PLAYLIST
    self.assertFalse(
        subreddit_config.should_create_albums_playlist(
            'DreamPop', threshold - 1)
    )
    self.assertTrue(
        subreddit_config.should_create_albums_playlist('DreamPop', threshold)
    )

  def test_readded_subs_are_active_and_reggae_allowlisted(self) -> None:
    active_keys = {
        subreddit_config._normalize_sub(s)
        for s in subreddit_config.get_active_subreddits()
    }
    for sub in ('reggae', 'witch_house', 'RunningMusic'):
      self.assertIn(
          subreddit_config._normalize_sub(sub),
          active_keys,
          msg=f'Revived/re-added sub missing from active list: {sub}',
      )
    self.assertIn('reggae', subreddit_config.ALBUMS_ALLOWLIST)

  def test_archived_2026_subs_are_not_active(self) -> None:
    active_keys = {
        subreddit_config._normalize_sub(s)
        for s in subreddit_config.get_active_subreddits()
    }
    archived = (
        'TropicalHouse',
        'bossanova',
        'soundsvintage',
        'RootsMusic',
        'Trap',
        'Samplehunters',
    )
    for sub in archived:
      self.assertNotIn(
          subreddit_config._normalize_sub(sub),
          active_keys,
          msg=f'Archived 2026 sub should not be active: {sub}',
      )

  def test_2026_consolidation_merge_rules(self) -> None:
    self.assertEqual(
        subreddit_config.resolve_playlist_target('xr icm radio'),
        'xr WorldMusic radio',
    )
    self.assertEqual(
        subreddit_config.resolve_playlist_target('xr BinauralMusic radio'),
        'xr musicforconcentration radio',
    )
    self.assertEqual(
        subreddit_config.resolve_playlist_target('xr soca radio'),
        'Reggae radio',
    )
    self.assertEqual(
        subreddit_config.resolve_playlist_target('xr desertblues'),
        'blues',
    )

  def test_recovered_unlisted_2025_subs_are_active(self) -> None:
    active_keys = {
        subreddit_config._normalize_sub(s)
        for s in subreddit_config.get_active_subreddits()
    }
    recovered = (
        'complextro',
        'electroswing',
        'garagepunk',
        'neosoul',
        'motown',
    )
    for sub in recovered:
      self.assertIn(
          subreddit_config._normalize_sub(sub),
          active_keys,
          msg=f'Recovered sub missing from active list: {sub}',
      )

  def test_recovered_unlisted_2025_subs_are_active(self) -> None:
    active_keys = {
        subreddit_config._normalize_sub(s)
        for s in subreddit_config.get_active_subreddits()
    }
    recovered = (
        'complextro',
        'electroswing',
        'garagepunk',
        'neosoul',
        'motown',
    )
    for sub in recovered:
      self.assertIn(
          subreddit_config._normalize_sub(sub),
          active_keys,
          msg=f'Recovered sub missing from active list: {sub}',
      )


if __name__ == '__main__':
  unittest.main()
