"""Example subreddit configuration for reddit-scraper.

Copy to `subreddit_config.py` (gitignored) to customize active genre clusters,
exclusions, and optional playlist merge rules. If `subreddit_config.py` is
absent, scripts fall back to this default configuration.
"""

from __future__ import annotations

# Subreddits excluded from scraping (discussion-only, Q&A, inactive, etc.).
BANNED_SUBS: list[str] = [
    'IdentifyThisTrack',
    'ifyoulikeblank',
    'LetsTalkMusic',
    'MakeMeAPlaylist',
    'MusicProduction',
    'MusicRecommendations',
    'musicsuggestions',
    'NameThatSong',
    'tipofmytongue',
    'WeAreTheMusicMakers',
    'WhereDoIStart',
]

# Optional dated archive of retired subreddits: {'sub', 'date', 'reason'}.
GRAVEYARD: list[dict[str, str]] = []

# Optional watch list of low-yield subreddits: {'sub': 'note'}.
PURGATORY_SUBS: dict[str, str] = {}

# Common music discovery subreddits grouped by genre cluster.
CLUSTERS: dict[str, list[str]] = {
    'Rock_And_Metal': [
        '90sAlternative',
        '90sRock',
        'AlternativeRock',
        'BlackMetal',
        'BritPop',
        'ClassicRock',
        'DeathMetal',
        'DoomMetal',
        'DreamPop',
        'GarageRock',
        'krautrock',
        'MathRock',
        'Metal',
        'metalcore',
        'NewWave',
        'NoiseRock',
        'PostHardcore',
        'PostMetal',
        'PostPunk',
        'PostRock',
        'PowerMetal',
        'ProgMetal',
        'PsychedelicRock',
        'Punk_Rock',
        'Rock',
        'shoegaze',
        'Ska',
        'Sludge',
        'Slowcore',
        'stonerrock',
        'SurfRock',
        'ThrashMetal',
    ],
    'Electronic': [
        'acidhouse',
        'ambientmusic',
        'AtmosphericDnB',
        'Breakbeat',
        'chillwave',
        'Darkwave',
        'deephouse',
        'DnB',
        'downtempo',
        'dub',
        'Dubstep',
        'DubTechno',
        'ElectronicMusic',
        'frenchhouse',
        'futurebass',
        'futurebeats',
        'futuregarage',
        'GlitchHop',
        'Grime',
        'house',
        'IDM',
        'industrialmusic',
        'jungle',
        'melodichouse',
        'minimal',
        'synthwave',
        'tech_house',
        'Techno',
        'TripHop',
        'UKGarage',
        'vaporwave',
    ],
    'HipHop_And_Rhythm': [
        '80sHipHop',
        '90shiphop',
        'AfroBeat',
        'Dancehall',
        'hiphop',
        'hiphopheads',
        'Instrumentals',
        'jazzyhiphop',
        'neosoul',
        'reggae',
        'rnb',
        'soulies',
    ],
    'Pop_And_Indie': [
        'ArtPop',
        'BedroomPop',
        'disco',
        'indie',
        'indieheads',
        'indierock',
        'jpop',
        'kpop',
        'listentothis',
        'NewMusic',
        'nudisco',
        'popheads',
    ],
    'Jazz_Folk_Classical_And_Roots': [
        'altcountry',
        'Americana',
        'baroque',
        'bluegrass',
        'blues',
        'bluesrock',
        'classicalmusic',
        'DarkJazz',
        'folk',
        'FreeJazz',
        'IndieFolk',
        'jazz',
        'JazzFusion',
        'ModernJazz',
        'motown',
        'NuJazz',
        'OldiesMusic',
        'OutlawCountry',
    ],
    'By_Era_And_Region': [
        '50sMusic',
        '60sMusic',
        '70sMusic',
        '80sMusic',
        '90sMusic',
        '2000smusic',
        '2010smusic',
        'AfricanMusic',
        'AfroPop',
        'brazilianmusic',
        'CityPop',
        'Flamenco',
        'japanesemusic',
        'kindie',
        'latinmusic',
        'vintageobscura',
        'WorldMusic',
    ],
    'By_Mood_And_Function': [
        'animemusic',
        'chillmusic',
        'codingmusic',
        'Frisson',
        'gamemusic',
        'Liftingmusic',
        'MusicForConcentration',
        'RunningMusic',
        'soundtracks',
        'SpaceMusic',
        'TheOverload',
        'UnheardOf',
    ],
}

# Optional source -> target playlist title remapping (empty by default).
MERGE_MAP: dict[str, str] = {}
_MERGE_MAP_LOWER: dict[str, str] = {
    k.lower(): v for k, v in MERGE_MAP.items()
}

ALBUMS_ALLOWLIST: frozenset[str] = frozenset()
MIN_UNIQUE_ALBUMS_FOR_NEW_PLAYLIST: int = 8
MIN_TRACKS_FOR_NEW_PLAYLIST: int = 10


def _normalize_sub(name: str) -> str:
  """Returns a lowercase alphanumeric key for duplicate/allowlist checks."""
  return name.strip().lower().replace('-', '_')


def get_active_subreddits() -> list[str]:
  """Returns sorted, deduplicated active subreddits excluding banned/graveyard."""
  excluded = {_normalize_sub(s) for s in BANNED_SUBS}
  excluded.update(_normalize_sub(entry['sub']) for entry in GRAVEYARD)
  seen: dict[str, str] = {}
  for subs in CLUSTERS.values():
    for sub in subs:
      key = _normalize_sub(sub)
      if key not in excluded and key not in seen:
        seen[key] = sub
  return sorted(seen.values(), key=str.lower)


def resolve_playlist_target(raw_title: str) -> str:
  """Maps a raw playlist title through MERGE_MAP (case-insensitive)."""
  return _MERGE_MAP_LOWER.get(raw_title.strip().lower(), raw_title)


def should_create_albums_playlist(sub: str, unique_album_count: int) -> bool:
  """Determines whether a subreddit should use/create an albums playlist."""
  norm = _normalize_sub(sub)
  return (
      norm in ALBUMS_ALLOWLIST
      or unique_album_count >= MIN_UNIQUE_ALBUMS_FOR_NEW_PLAYLIST
  )
