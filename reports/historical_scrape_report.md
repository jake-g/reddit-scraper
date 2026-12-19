> **Navigation**: [README](../README.md) | [TODO](../TODO.md) | [Historical Report](historical_scrape_report.md)

# Reddit Scraper Historical Report

Consolidated from `reports/data/scrape_history.tsv` and current YouTube Music playlists.

## KPI Summary

| Metric | Value |
| --- | --- |
| Active targets (2026 config) | 201 |
| Purgatory watchlist | 11 |
| Graveyard (dated archive) | 15 |
| Banned list | 55 |
| Albums allowlist | 19 |
| `scrape_history.tsv` rows | 844 |
| Latest scrape year | 2026 |
| Latest graded year | 2025 |
| Current YTMusic `xr *` playlists | 180 |
| Small `xr *` playlists (< 10 tracks) | 0 |

## Yearly Scrape Volume

![Yearly Scrape Volume](plots/yearly_scrape_volume.png)

| Year | Subs w/ Posts | Total Posts | Matched | Passed | Pass Rate | Albums Passed |
| --- | --- | --- | --- | --- | --- | --- |
| 2020 (uploaded) | 105 | 96,983 | — | — | — | — |
| 2021 | 91 | 40,824 | — | — | — | — |
| 2022 | 81 | 15,581 | — | — | — | — |
| 2023 | 86 | 13,688 | — | — | — | — |
| 2024 | 93 | 17,760 | — | — | — | — |
| 2025 | 187 | 9,706 | 9,411 | 6,481 | 68.9% | 91 |
| 2026 | 179 | 12,087 | — | — | — | — |

## Cluster Breakdown

![Cluster Breakdown](plots/cluster_breakdown.png)

## Top 20 Subreddits (2026)

![Top Subreddits](plots/top_subreddits_latest.png)

| Subreddit | Status | Scraped | Pass Rate | Merge Target | Effective YT Tracks |
| --- | --- | --- | --- | --- | --- |
| vintageobscura | active | 424 | 44.1% | — | 1016 |
| OldElectronicMusic | active | 294 | 75.8% | — | 714 |
| 2010smusic | active | 291 | 90.8% | — | 1342 |
| 90sAlternative | active | 287 | 96.9% | rock 1990s alternative | 252 |
| NewWave | active | 258 | 96.4% | Rock 1980s New Wave radio | 1075 |
| ModernJazz | active | 232 | 45.5% | xr jazz radio | 444 |
| SurfRock | active | 226 | 69.7% | rock surf radio | 0 |
| PostPunk | active | 219 | 95.9% | Post-Punk 1970s-1980s radio | 0 |
| downtempo | active | 210 | 78.5% | — | 86 |
| GuiltyPleasureMusic | active | 198 | 90.0% | — | 117 |
| DeathMetal | active | 193 | 92.0% | xr metal radio | 836 |
| WorldMusic | active | 187 | 64.1% | — | 764 |
| baroque | active | 185 | 67.7% | — | 176 |
| ItalianMusic | active | 178 | 81.2% | xr WorldMusic radio | 745 |
| AfroBeat | active | 171 | 81.8% | — | 118 |
| Punk_Rock | active | 170 | 84.7% | xr PunkRock radio | 565 |
| psybient | active | 164 | 84.5% | — | 92 |
| deephouse | active | 160 | 70.0% | — | 806 |
| indierock | active | 158 | 91.2% | — | 225 |
| Metal | active | 157 | 90.9% | — | 836 |

## Match Quality (2025)

![Match Pass Rate](plots/match_pass_rate_latest.png)

![Match Pass Rate vs Volume](plots/pass_rate_vs_volume_scatter.png)

## Multi-Year Retention

![Retention Heatmap](plots/subreddit_retention_heatmap.png)

## Top Album-Producing Subreddits (2025)

| Subreddit | Albums Passed | Allowlisted | Action |
| --- | --- | --- | --- |
| MusicForConcentration | 10 | no | create/keep |
| psybient | 10 | no | create/keep |
| Cyberpunk_Music | 6 | no | merge (<8) |
| DeathMetal | 6 | no | merge (<8) |
| newretrowave | 6 | no | merge (<8) |
| DarkJazz | 5 | no | merge (<8) |
| NoWave | 3 | no | merge (<8) |
| PostMetal | 3 | no | merge (<8) |
| ProgMetal | 3 | no | merge (<8) |
| chillmusic | 3 | yes | create/keep |
| IndustrialMetal | 2 | no | merge (<8) |
| NewMusic | 2 | no | merge (<8) |
| brazilianmusic | 2 | no | merge (<8) |
| complextro | 2 | no | merge (<8) |
| garagepunk | 2 | no | merge (<8) |

## Bottom 20 Active Subreddits (2026)

| Subreddit | Status | 2026 Posts | All-Time | Merge Target | Effective YT Tracks | Recommendation |
| --- | --- | --- | --- | --- | --- | --- |
| LatinPopHeads | purgatory | 0 | 3 | xr WorldMusic radio | 745 | revisit_purgatory |
| nightdrive | purgatory | 0 | 4 | xr synthwave radio | 185 | revisit_purgatory |
| UndergroundMusic | purgatory | 0 | 10 | hiphop modern radio | 673 | revisit_purgatory |
| ArtPop | active | 0 | 15 | xr 2020smusic radio | 191 | review_low_yield |
| codingmusic | active | 0 | 27 | electronic Focus radio | 226 | review_low_yield |
| 2020sMusic | active | 0 | 41 | — | 191 | review_low_yield |
| IndianIndie | active | 0 | 47 | xr WorldMusic radio | 745 | review_low_yield |
| NuJazz | active | 0 | 50 | xr jazz radio | 444 | review_low_yield |
| VikingMetal | active | 0 | 50 | xr metal radio | 836 | review_low_yield |
| DesertBlues | active | 0 | 54 | — | 19 | review_low_yield |
| Brostep | active | 0 | 171 | xr dubstep radio | 103 | review_low_yield |
| Elephant6 | purgatory | 0 | 242 | — | 409 | revisit_purgatory |
| BinauralMusic | active | 0 | 252 | — | 31 | review_low_yield |
| synthrock | active | 0 | 637 | — | 190 | review_low_yield |
| rainymood | active | 0 | 1086 | ambient modern radio | 290 | review_low_yield |
| hiphopheadsnorthwest | active | 0 | 1144 | xr hiphop radio | 1767 | review_low_yield |
| TropicalHouse | active | 0 | 1216 | — | 261 | review_low_yield |
| bossanova | active | 0 | 1222 | — | 261 | review_low_yield |
| MelancholyMusic | active | 0 | 1403 | — | 294 | review_low_yield |
| SoundsVintage | active | 0 | 1829 | — | 394 | review_low_yield |

## Purgatory Watchlist

| Subreddit | Latest Posts | Effective YT Tracks | Note |
| --- | --- | --- | --- |
| LatinPopHeads | 0 | 745 | 3 posts in 2025; revisit after 2026 run |
| Sludge | 12 | 379 | 3 posts in 2025; revisit after 2026 run |
| Elephant6 | 0 | 409 | 5 posts in 2025; revisit after 2026 run |
| GermanRap | 29 | 25 | 5 posts in 2025; revisit after 2026 run |
| Grindcore | 75 | 836 | 5 posts in 2025; revisit after 2026 run |
| Ska | 18 | 1601 | 5 posts in 2025; revisit after 2026 run |
| nightdrive | 0 | 185 | 4 deduped posts in 2025 (0 passing); revisit after 2026 run |
| stonerrock | 16 | 379 | 4 deduped posts in 2025 (67 in 2024); revisit after 2026 run |
| vaporwave | 13 | 658 | 5 posts in 2025; revisit after 2026 run |
| UKGarage | 14 | 330 | 6 posts in 2025 (1 passing); revisit after 2026 run |
| UndergroundMusic | 0 | 673 | 10 posts in 2025 (4 passing); revisit after 2026 run |

## Re-Added Subreddits Watch (2026)

| Subreddit | Status | Hist Posts | YT xr* Lists | Effective Tracks |
| --- | --- | --- | --- | --- |
| reggae | active | 2134 | 1 | 1601 |
| witch_house | active | 2105 | 1 | 583 |
| TropicalHouse | active | 1216 | 1 | 261 |

## YTMusic `xr *` Playlist Health

![YTMusic xr* Playlist Sizes](plots/ytmusic_xr_playlist_sizes.png)

| Type | Playlists | Total Tracks | Median Tracks | < 10 Tracks |
| --- | --- | --- | --- | --- |
| albums | 19 | 5256 | 260 | 0 |
| like | 53 | 11687 | 106 | 0 |
| radio | 108 | 36554 | 237 | 0 |

## Anomalies, Audit Notes

- **Zero-post staple subreddits in 2025**: 16 major subreddits (including `Rock`, `indie`, `indieheads`, `blues`, `futurebass`, `90shiphop`, `jazz`, `ClassicRock`, `shoegaze`) had no TSV saved in `legacy/2025/logs/`. Likely caused by the media-link filter shift or caching; `scrape_run_stats_2026.tsv` will confirm status directly in the 2026 run.
- **Recovered unlisted 2025 subreddits**: Five active 2025 subreddits were missing from the old PowerShell script and restored to `subreddit_config.py`: `complextro` (141 posts), `garagepunk` (88), `electroswing` (66), `neosoul` (38), and `motown` (11).
- **Archive completeness check**: Scanned PC drives `D:\D_Archive`, `D:\B_Archive`, and `W:\` on 2026-12-19; confirmed local `db/` plus `legacy/2019-2025` contain the complete historical archive.
- **Archived subs in 2025 charts**: Two graveyard entries appear under `Archived (Graveyard)` in 2025 plots: `RunningMusic` (98 posts, 84.7% pass; merged to `electronic Focus`) and `HeavyMetal` (5 posts, 100% pass; merged to `xr metal radio`).

