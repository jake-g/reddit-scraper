"""Single source of truth for Reddit scraper subreddit configuration.

Defines active genre clusters, banned/graveyard/purgatory lists, the 2026
YouTube Music playlist merge map, and playlist creation thresholds.
"""

from __future__ import annotations

# ==========================================
# EXCLUSION LIST (BANNED SUBREDDITS)
# ==========================================
# Communities banned for being off-topic, discussion-focused, or inactive.
BANNED_SUBS: list[str] = [
    # Artists (Too Specific / Pop Fandoms)
    'Bangtan',
    'BlackPink',
    'CarlyRaeJepsen',
    'CharliXCX',
    'Drake',
    'FrankOcean',
    'Kanye',
    'LanaDelRey',
    'TaylorSwift',
    'TheWeeknd',
    # Q&A / Requests / Too Broad (Not link aggregators)
    'IdentifyThisTrack',
    'ifyoulikeblank',
    'LetsTalkMusic',
    'ListenToUs',
    'listentothis',
    'MakeMeAPlaylist',
    'MusicRecommendations',
    'musicsuggestions',
    'NameThatSong',
    'ThisIsOurMusic',
    'tipofmytongue',
    'WhereDoIStart',
    # Broken / Private / Does Not Exist
    'FreshMusic',
    'glitch',
    'highlife',
    'thespicecabinet',
    # Discussion-Focused / Text-Only (Creator feedback, not general discovery)
    'BedroomBands',
    'Composer',
    'HipHop101',
    'IndieMusicFeedback',
    'KpopHelp',
    'MusicProduction',
    'WeAreTheMusicMakers',
    # Confirmed Inactive / Dead / Low-Yield (Cleanup Dec 2025)
    'BollywoodMusic',
    'Breakcore',
    'CityPop',
    'ClassicalMusic',
    'Emo',
    'FolkPunk',
    'Gabber',
    'Grunge',
    'Hardcore',
    'Hardstyle',
    'IndianHipHopHeads',
    'MidwestEmo',
    'NuMetal',
    'Opera',
    'Outrun',
    'pcmusic',
    'PowerPopGirls',
    'Reggaeton',
    'RiotGrrrl',
    'Swing',
    'UKDrill',
    'VGMvinyl',
]

# ==========================================
# GRAVEYARD (DATED ARCHIVE)
# ==========================================
# Historical record of silently removed, redundant, or zero-yield subreddits.
GRAVEYARD: list[dict[str, str]] = [
    {
        'sub': 'futurefunkairlines',
        'date': '2021-10-21',
        'reason': (
            'Dead/non-existent; YTMusic still has xr futurefunkairlines + radio'
        ),
    },
    {
        'sub': 'FunkSouMusic',
        'date': '2021-10-21',
        'reason': 'Typo/dead subreddit',
    },
    {
        'sub': 'chicagohouse',
        'date': '2022-12-15',
        'reason': 'Non-existent; YTMusic still has xr chicagohouse radio',
    },
    {
        'sub': 'HeavyMetal',
        'date': '2025-12-14',
        'reason': 'Silently removed; merged to xr metal radio',
    },
    {
        'sub': '70s',
        'date': '2026-12-19',
        'reason': 'Redundant with 70sMusic; merged via MERGE_MAP',
    },
    {
        'sub': '90sPunk',
        'date': '2026-12-19',
        'reason': 'Zero posts in both 2024 and 2025 scrapes',
    },
    {
        'sub': 'dancepunk',
        'date': '2026-12-19',
        'reason': 'Zero posts in both 2024 and 2025 scrapes',
    },
    {
        'sub': 'deepcuts',
        'date': '2026-12-19',
        'reason': 'Zero posts in both 2024 and 2025 scrapes',
    },
    {
        'sub': 'funkhouse',
        'date': '2026-12-19',
        'reason': 'Zero posts in both 2024 and 2025 scrapes',
    },
    {
        'sub': 'Gfunk',
        'date': '2026-12-19',
        'reason': 'Zero posts in both 2024 and 2025 scrapes',
    },
    {
        'sub': 'HeadNodders',
        'date': '2026-12-19',
        'reason': 'Zero posts in both 2024 and 2025 scrapes',
    },
    {
        'sub': 'lofihiphop',
        'date': '2026-12-19',
        'reason': 'Zero posts in both 2024 and 2025 scrapes',
    },
    {
        'sub': 'MusicToSleepTo',
        'date': '2026-12-19',
        'reason': 'Zero posts in both 2024 and 2025 scrapes',
    },
    {
        'sub': 'rap',
        'date': '2026-12-19',
        'reason': 'Zero posts in both 2024 and 2025 scrapes',
    },
    {
        'sub': 'bossanova',
        'date': '2026-12-19',
        'reason': '404 NotFound on Reddit; still has xr bossanova radio',
    },
    {
        'sub': 'soundsvintage',
        'date': '2026-12-19',
        'reason': '403 Forbidden/private; still has xr SoundsVintage + radio',
    },
    {
        'sub': 'RootsMusic',
        'date': '2026-12-19',
        'reason': '95% vinyl DJ set spam in 2026; 19.2% pass rate in 2025',
    },
    {
        'sub': 'Trap',
        'date': '2026-12-19',
        'reason': '35% live EDM sets, 5.6% pass in 2025; trapmuzik covers trap',
    },
    {
        'sub': 'Samplehunters',
        'date': '2026-12-19',
        'reason': 'Producer loop kits/clips; 36.4% pass rate in 2025',
    },
    {
        'sub': 'TropicalHouse',
        'date': '2026-12-19',
        'reason': 'Zero posts in both 2025 and 2026 after re-adding',
    },
    {
        'sub': 'synthrock',
        'date': '2026-12-19',
        'reason': 'Zero posts in both 2025 and 2026 scrapes',
    },
    {
        'sub': 'LatinPopHeads',
        'date': '2026-12-19',
        'reason': 'Zero posts in 2026 after 3 in 2025; purgatory archive',
    },
    {
        'sub': 'nightdrive',
        'date': '2026-12-19',
        'reason': 'Zero posts in 2026 after 0 passing in 2025; purgatory archive',
    },
    {
        'sub': 'Elephant6',
        'date': '2026-12-19',
        'reason': 'Zero posts in 2026 after 5 in 2025; purgatory archive',
    },
    {
        'sub': 'UndergroundMusic',
        'date': '2026-12-19',
        'reason': 'Zero posts in 2026 after 4 passing in 2025; purgatory archive',
    },
]

# ==========================================
# PURGATORY (KEEP FOR 2027 WATCH)
# ==========================================
# Subreddits yielding <= 2 posts in 2026; revisit after the 2027 scrape.
PURGATORY_SUBS: dict[str, str] = {
    'futurebass': '0 posts in 2025 and 2026 (923 YT tracks); watch in 2027',
    '90shiphop': '1 post in 2026 (0 in 2025); watch in 2027',
    'complextro': '1 post in 2026 (141 in 2025); watch in 2027',
    'bassheavy': '1 post in 2026; watch in 2027',
    'AfroPop': '2 posts in 2026; watch in 2027',
    'HyperPop': '2 posts in 2026; watch in 2027',
    'Soca': '2 posts in 2026; watch in 2027',
    'trapmuzik': '2 posts in 2026; watch in 2027',
    'BinauralMusic': '0 posts in 2026; watch in 2027',
    'DesertBlues': '0 posts in 2026; watch in 2027',
    'codingmusic': '0 posts in 2026; watch in 2027',
    'rainymood': '0 posts in 2026; watch in 2027',
    'nudisco': '0 posts in 2026; watch in 2027',
    'NuJazz': '0 posts in 2026; watch in 2027',
    '2020sMusic': '0 posts in 2026; watch in 2027',
    'ArtPop': '0 posts in 2026; watch in 2027',
    'Brostep': '0 posts in 2026; watch in 2027',
    'IndianIndie': '0 posts in 2026; watch in 2027',
    'MelancholyMusic': '0 posts in 2026; watch in 2027',
    'VikingMetal': '0 posts in 2026; watch in 2027',
}

# ==========================================
# ACTIVE GENRE CLUSTERS
# ==========================================
CLUSTERS: dict[str, list[str]] = {
    'Rock_And_Metal': [
        '90sAlternative',
        '90sRock',
        'AlternativeRock',
        'BlackMetal',
        'BritPop',
        'CelticPunk',
        'ClassicRock',
        'DeathMetal',
        'deathcore',
        'Djent',
        'DoomMetal',
        'DreamPop',
        'FolkMetal',
        'garagepunk',
        'GarageRock',
        'Grindcore',
        'IndustrialMetal',
        'krautrock',
        'MathCore',
        'MathRock',
        'Metal',
        'metalcore',
        'ModernRockMusic',
        'monsterfuzz',
        'neopsychedelia',
        'NewWave',
        'NoWave',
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
        'Screamo',
        'shoegaze',
        'Ska',
        'SkaPunk',
        'Sludge',
        'Slowcore',
        'SpeedMetal',
        'stonerrock',
        'SurfPunk',
        'SurfRock',
        'symphonicmetal',
        'ThrashMetal',
        'VikingMetal',
    ],
    'Electronic': [
        'acidhouse',
        'Aggrotech',
        'ambientmusic',
        'AtmosphericDnB',
        'bassheavy',
        'BigBeat',
        'Breakbeat',
        'Brostep',
        'burial',
        'chillwave',
        'Coldwave',
        'complextro',
        'Darkwave',
        'deephouse',
        'DnB',
        'downtempo',
        'dub',
        'Dubstep',
        'DubTechno',
        'EBM',
        'ElectronicMusic',
        'electroswing',
        'frenchhouse',
        'futurebass',
        'futurebeats',
        'futuregarage',
        'futuresynth',
        'GlitchHop',
        'Grime',
        'house',
        'IDM',
        'industrialmusic',
        'jungle',
        'melodichouse',
        'minimal',
        'newretrowave',
        'OldElectronicMusic',
        'OldskoolRave',
        'psybient',
        'realdubstep',
        'SpaceBass',
        'synthwave',
        'tech_house',
        'Techno',
        'trapmuzik',
        'TripHop',
        'UKGarage',
        'vaporwave',
        'witch_house',
    ],
    'HipHop_And_Rhythm': [
        '80sHipHop',
        '90shiphop',
        'AfroBeat',
        'Dancehall',
        'FrenchRap',
        'GermanRap',
        'hiphop',
        'hiphopheadsnorthwest',
        'hiphopheads',
        'Instrumentals',
        'jazzyhiphop',
        'neosoul',
        'reggae',
    ],
    'Pop_And_Indie': [
        '2010smusic',
        '2020sMusic',
        'ArtPop',
        'BedroomPop',
        'boybands',
        'cpop',
        'disco',
        'HyperPop',
        'indie',
        'indieheads',
        'indierock',
        'jpop',
        'kpop',
        'NewMusic',
        'nudisco',
        'popheads',
        'Soca',
    ],
    'Jazz_Folk_And_Roots': [
        'altcountry',
        'Americana',
        'baroque',
        'BigBand',
        'bluegrass',
        'blues',
        'bluesrock',
        'ChoralMusic',
        'contemporary',
        'DarkJazz',
        'EarlyMusic',
        'ElitistClassical',
        'Exotica',
        'folk',
        'FreeJazz',
        'GypsyJazz',
        'icm',
        'IndieFolk',
        'jazz',
        'JazzFusion',
        'jazznoir',
        'ModernJazz',
        'motown',
        'NuJazz',
        'OldiesMusic',
        'OutlawCountry',
    ],
    'By_Era_And_Region': [
        '2000smusic',
        '50sMusic',
        '60sMusic',
        '70sMusic',
        '80sMusic',
        '90sMusic',
        'AfricanMusic',
        'AfroPop',
        'brazilianmusic',
        'DesertBlues',
        'Flamenco',
        'IndianIndie',
        'ItalianMusic',
        'japanesemusic',
        'kindie',
        'koreanrock',
        'vintageobscura',
        'WorldMusic',
    ],
    'By_Mood_And_Function': [
        'animemusic',
        'BinauralMusic',
        'chillmusic',
        'codingmusic',
        'Cyberpunk_Music',
        'Frisson',
        'gamemusic',
        'GuiltyPleasureMusic',
        'Liftingmusic',
        'lostwave',
        'MelancholyMusic',
        'MusicForConcentration',
        'rainymood',
        'RunningMusic',
        'SpaceMusic',
        'TheOverload',
        'treemusic',
        'UnheardOf',
    ],
}

# ==========================================
# YTMUSIC PLAYLIST MERGE MAP (2026)
# ==========================================
# Format: "Source Playlist Exact Name": "Target Playlist Exact Name".
# Note: Some radio targets (xr Rock radio, rock classic radio,
# Post-Punk 1970s-1980s radio, Shoegaze radio, Hip Hop 1990s west Coast radio,
# soul motown radio) may be absent in YTMusic because previous runs' tracks
# were listened through and cleared out; they are intentionally recreated when
# new tracks arrive.
MERGE_MAP: dict[str, str] = {
    # 1. HIP HOP, RAP & BEATS
    'xr hiphop': 'hiphop',
    'xr hiphopheads': 'xr hiphop radio',
    'xr hiphopheads radio': 'xr hiphop radio',
    'xr rap radio': 'xr hiphop radio',
    'xr grime radio': 'hiphop modern radio',
    'xr Gfunk': 'Hip Hop 1990s west Coast',
    'xr Gfunk radio': 'Hip Hop 1990s west Coast radio',
    'xr 90shiphop radio': 'Hip Hop 1990s radio',
    'xr futurebeats': 'future beats',
    'xr futurebeats radio': 'future beats radio',
    'xr lofihiphop radio': 'hiphop modern radio',
    'xr trap radio': 'xr trapmuzik radio',
    'xr hiphopheadsnorthwest radio': 'xr hiphop radio',
    'xr undergroundmusic radio': 'hiphop modern radio',
    # 2. ROCK, PUNK & METAL
    'xr garagerock radio': 'rock garage radio',
    'xr garagepunk': 'rock garage',
    'xr garagepunk radio': 'rock garage radio',
    'xr ClassicRock': 'rock classic',
    'xr ClassicRock radio': 'rock classic radio',
    'xr alternativerock radio': 'xr Rock radio',
    'xr 90sRock radio': 'rock 1990s radio',
    'xr 90sAlternative': 'rock 1990s alternative',
    'xr mathrock radio': 'xr indierock radio',
    # 21/23 2025 passing tracks overlapped xr indie radio.
    'xr mathcore radio': 'xr indie radio',
    'xr noiserock radio': 'rock garage radio',
    'xr sludge radio': 'rock stoner sludge dank radio',
    'xr surfrock radio': 'rock surf radio',
    # Punk & New Wave
    'xr postpunk': 'Post-Punk 1970s-1980s',
    'xr postpunk radio': 'Post-Punk 1970s-1980s radio',
    'xr nowave radio': 'Post-Punk 1970s-1980s radio',
    'xr NewWave': 'Rock 1980s Pop New Wave',
    'xr NewWave radio': 'Rock 1980s New Wave radio',
    'xr coldwave radio': 'Rock 1980s New Wave radio',
    'xr darkwave radio': 'Rock 1980s New Wave radio',
    'xr skapunk radio': 'xr PunkRock radio',
    'xr Punk-Rock radio': 'xr PunkRock radio',
    'xr Punk_Rock radio': 'xr PunkRock radio',
    # The Metal Collapse
    'xr industrialmetal radio': 'xr metal radio',
    'xr symphonicmetal radio': 'xr metal radio',
    'xr grindcore radio': 'xr metal radio',
    'xr screamo radio': 'xr metal radio',
    'xr progmetal radio': 'xr metal radio',
    'xr powermetal radio': 'xr metal radio',
    'xr deathcore radio': 'xr metal radio',
    'xr posthardcore radio': 'xr metal radio',
    'xr djent radio': 'xr metal radio',
    'xr metalcore radio': 'xr metal radio',
    'xr thrashmetal radio': 'xr metal radio',
    'xr vikingmetal radio': 'xr metal radio',
    'xr folkmetal radio': 'xr metal radio',
    'xr deathmetal radio': 'xr metal radio',
    'xr speedmetal radio': 'xr metal radio',
    'xr blackmetal radio': 'xr metal radio',
    'xr postmetal radio': 'xr metal radio',
    'xr heavymetal radio': 'xr metal radio',
    # 3. ELECTRONIC & DANCE
    'xr breakbeat radio': 'electronic Garage Bass House radio',
    'xr ukgarage radio': 'electronic Garage Bass House radio',
    'xr futuregarage': 'future garage',
    'xr futurebass': 'future bass',
    'xr brostep radio': 'xr dubstep radio',
    'xr tech-house radio': 'xr house radio',
    'xr tech_house radio': 'xr house radio',
    'xr burial radio': 'xr futuregarage radio',
    'xr codingmusic radio': 'electronic Focus radio',
    'xr runningmusic': 'electronic Focus',
    'xr runningmusic radio': 'electronic Focus radio',
    'xr aggrotech radio': 'xr theOverload radio',
    'xr hyperpop radio': 'xr futurebass radio',
    'xr dnb radio': 'xr AtmosphericDnB radio',
    'xr jungle radio': 'xr AtmosphericDnB radio',
    'xr spacebass radio': 'xr bassheavy radio',
    'xr bigbeat radio': 'electronic big beats radio',
    'xr electroswing radio': 'electronic big beats radio',
    'xr dubtechno radio': 'electronic Underjord radio',
    'xr witch-house radio': 'xr witchHouse radio',
    'xr witch_house radio': 'xr witchHouse radio',
    'xr Cyberpunk_Music radio': 'xr cyberpunk-music radio',
    'xr OldskoolRave': 'xr OldElectronicMusic',
    'xr stonerrock': 'rock stoner sludge dank',
    'xr stonerrock radio': 'rock stoner sludge dank radio',
    'xr nightdrive radio': 'xr synthwave radio',
    'xr nudisco': 'nudisco',
    'xr nudisco radio': 'nudisco radio',
    # 4. INDIE, FOLK & POP
    'xr indieheads radio': 'xr indie radio',
    'xr bedroompop radio': 'xr indie radio',
    'xr shoegaze': 'Shoegaze',
    'xr shoegaze radio': 'Shoegaze radio',
    'xr slowcore radio': 'post rock slow core radio',
    'xr americana radio': 'Folk radio',
    'xr folk radio': 'Folk radio',
    'xr boybands radio': 'xr 2000smusic radio',
    'xr popheads radio': 'xr 2020smusic radio',
    'xr britpop radio': 'xr 2020smusic radio',
    'xr artpop radio': 'xr 2020smusic radio',
    # 5. SOUL, JAZZ, BLUES & VIBES
    'xr FunkSouMusic': 'soul funk',
    'xr FunkSouMusic radio': 'soul radio',
    'xr neosoul radio': 'soul radio',
    'xr motown radio': 'soul motown radio',
    'xr blues': 'blues',
    'xr blues radio': 'blues radio',
    'xr gypsyjazz': 'jazz gypsy',
    'xr gypsyjazz radio': 'jazz gypsy radio',
    'xr jazzfusion radio': 'xr jazz radio',
    'xr modernjazz radio': 'xr jazz radio',
    'xr nujazz radio': 'xr jazz radio',
    'xr darkjazz radio': 'xr jazznoir radio',
    'xr freejazz radio': 'xr jazz radio',
    # 6. AMBIENT & CHILL
    'xr ambientmusic': 'ambient',
    'xr ambientmusic radio': 'ambient radio',
    'xr rainymood': 'ambient modern',
    'xr rainymood radio': 'ambient modern radio',
    'xr lostwave radio': 'xr VintageObscura radio',
    'xr vaporwave radio': 'xr chillwave radio',
    # 7. WORLD / FOREIGN
    'xr afropop radio': 'xr AfricanMusic radio',
    'xr cpop radio': 'xr kpop radio',
    # Can be split into its own xr jpop radio playlist if desired later.
    'xr jpop radio': 'xr kpop radio',
    'xr latinpopheads radio': 'xr WorldMusic radio',
    'xr japanesemusic radio': 'xr WorldMusic radio',
    'xr italianmusic radio': 'xr WorldMusic radio',
    'xr indianindie radio': 'xr WorldMusic radio',
    'xr frenchrap radio': 'xr foreignrap radio',
    'xr germanrap radio': 'xr foreignrap radio',
    'xr ska radio': 'Reggae radio',
    'xr dancehall radio': 'Reggae radio',
    'xr reggae radio': 'Reggae radio',
    # 8. DECADES / MISC
    'xr 70s': 'xr 70sMusic',
    'xr 70s radio': 'xr 70sMusic radio',
    'xr newmusic radio': 'xr 2020smusic radio',
    'xr 60sMusic radio': 'oldies 1960s radio',
}

_MERGE_MAP_LOWER: dict[str, str] = {
    k.lower(): v for k, v in MERGE_MAP.items()
}

# ==========================================
# PLAYLIST CREATION THRESHOLDS, ALBUMS
# ==========================================
# Subreddits with existing curated xr <sub> albums playlists in YTMusic.
# (lofihiphop is archived in GRAVEYARD but retained here to match YTMusic.)
ALBUMS_ALLOWLIST: frozenset[str] = frozenset({
    '90shiphop',
    'ambientmusic',
    'chillmusic',
    'chillwave',
    'dub',
    'futurebeats',
    'futuresynth',
    'hiphop',
    'idm',
    'krautrock',
    'lofihiphop',
    'neopsychedelia',
    'postrock',
    'psychedelicrock',
    'punk_rock',
    'reggae',
    'spacemusic',
    'stonerrock',
    'treemusic',
})

# Fresh xr <sub> albums playlists are only created if the subreddit is in
# ALBUMS_ALLOWLIST OR has at least this many unique passing albums.
MIN_UNIQUE_ALBUMS_FOR_NEW_PLAYLIST: int = 8

# Minimum tracks required before creating a brand-new xr * playlist.
MIN_TRACKS_FOR_NEW_PLAYLIST: int = 10


def _normalize_sub(name: str) -> str:
  """Returns a lowercase alphanumeric key for duplicate/allowlist checks."""
  return name.strip().lower().replace('-', '_')


def get_active_subreddits() -> list[str]:
  """Returns sorted, deduplicated active subreddits excluding banned/graveyard.

  Returns:
    Sorted list of active subreddit names with case-insensitive deduplication.
  """
  excluded = {_normalize_sub(s) for s in BANNED_SUBS}
  excluded.update(_normalize_sub(entry['sub']) for entry in GRAVEYARD)

  seen: dict[str, str] = {}
  for subs in CLUSTERS.values():
    for sub in subs:
      key = _normalize_sub(sub)
      if key in excluded:
        continue
      if key not in seen:
        seen[key] = sub
  return sorted(seen.values(), key=str.lower)


def resolve_playlist_target(raw_title: str) -> str:
  """Maps a raw playlist title through MERGE_MAP (case-insensitive).

  Args:
    raw_title: Original playlist title (e.g., 'xr popheads radio').

  Returns:
    Target playlist title if present in MERGE_MAP, otherwise raw_title.
  """
  return _MERGE_MAP_LOWER.get(raw_title.strip().lower(), raw_title)


def should_create_albums_playlist(sub: str, unique_album_count: int) -> bool:
  """Determines whether a subreddit should use/create an albums playlist.

  Args:
    sub: Subreddit name.
    unique_album_count: Number of unique passing albums found for the sub.

  Returns:
    True if the sub is in ALBUMS_ALLOWLIST or meets the minimum album floor.
  """
  norm = _normalize_sub(sub)
  if norm in ALBUMS_ALLOWLIST:
    return True
  return unique_album_count >= MIN_UNIQUE_ALBUMS_FOR_NEW_PLAYLIST
