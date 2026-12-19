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
| `scrape_history.tsv` rows | 643 |
| Latest scrape year | 2025 |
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

## Cluster Breakdown

![Cluster Breakdown](plots/cluster_breakdown.png)

## Top 20 Subreddits (2025)

![Top Subreddits](plots/top_subreddits_latest.png)

| Subreddit | Status | Scraped | Pass Rate | Merge Target | Effective YT Tracks |
| --- | --- | --- | --- | --- | --- |
| synthwave | active | 293 | 65.1% | — | 185 |
| ElitistClassical | active | 289 | 65.6% | — | 188 |
| ItalianMusic | active | 193 | 81.2% | xr WorldMusic radio | 745 |
| EarlyMusic | active | 181 | 64.4% | — | 115 |
| downtempo | active | 173 | 78.5% | — | 86 |
| AfroBeat | active | 171 | 81.8% | — | 118 |
| Brostep | active | 171 | 58.9% | xr dubstep radio | 103 |
| brazilianmusic | active | 167 | 76.0% | — | 149 |
| Cyberpunk_Music | active | 165 | 69.5% | — | 95 |
| vintageobscura | active | 153 | 44.1% | — | 1016 |
| OldElectronicMusic | active | 153 | 75.8% | — | 714 |
| GuiltyPleasureMusic | active | 153 | 90.0% | — | 117 |
| UnheardOf | active | 151 | 59.5% | — | 87 |
| NewMusic | active | 148 | 71.7% | xr 2020smusic radio | 191 |
| complextro | active | 141 | 60.4% | — | 114 |
| contemporary | active | 141 | 52.1% | — | 70 |
| DeathMetal | active | 137 | 92.0% | xr metal radio | 836 |
| ModernJazz | active | 136 | 45.5% | xr jazz radio | 444 |
| koreanrock | active | 132 | 58.8% | — | 76 |
| psybient | active | 130 | 84.5% | — | 92 |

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

## Bottom 20 Active Subreddits (2025)

| Subreddit | Status | 2025 Posts | All-Time | Merge Target | Effective YT Tracks | Recommendation |
| --- | --- | --- | --- | --- | --- | --- |
| industrialmusic | active | 0 | 220 | — | 91 | review_low_yield |
| DoomMetal | active | 0 | 277 | — | 125 | review_low_yield |
| jazz | active | 0 | 362 | — | 444 | review_low_yield |
| neopsychedelia | active | 0 | 412 | — | 323 | review_low_yield |
| indieheads | active | 0 | 455 | xr indie radio | 1028 | review_low_yield |
| ClassicRock | active | 0 | 494 | rock classic radio | 0 | review_low_yield |
| shoegaze | active | 0 | 555 | Shoegaze radio | 0 | review_low_yield |
| synthrock | active | 0 | 637 | — | 190 | review_low_yield |
| 90shiphop | active | 0 | 919 | Hip Hop 1990s radio | 337 | review_low_yield |
| indie | active | 0 | 1045 | — | 1028 | review_low_yield |
| blues | active | 0 | 1075 | blues radio | 0 | review_low_yield |
| TropicalHouse | active | 0 | 1216 | — | 261 | review_low_yield |
| Rock | active | 0 | 1318 | — | 325 | review_low_yield |
| witch_house | active | 0 | 2061 | xr witchHouse radio | 583 | review_low_yield |
| reggae | active | 0 | 2125 | Reggae radio | 1601 | review_low_yield |
| futurebass | active | 0 | 3002 | future bass | 256 | review_low_yield |
| LatinPopHeads | purgatory | 3 | 3 | xr WorldMusic radio | 745 | revisit_purgatory |
| Sludge | purgatory | 3 | 3 | rock stoner sludge dank radio | 379 | revisit_purgatory |
| nightdrive | purgatory | 4 | 4 | xr synthwave radio | 185 | revisit_purgatory |
| stonerrock | purgatory | 4 | 1396 | rock stoner sludge dank radio | 379 | revisit_purgatory |

## Purgatory Watchlist

| Subreddit | Latest Posts | Effective YT Tracks | Note |
| --- | --- | --- | --- |
| LatinPopHeads | 3 | 745 | 3 posts in 2025; revisit after 2026 run |
| Sludge | 3 | 379 | 3 posts in 2025; revisit after 2026 run |
| Elephant6 | 5 | 409 | 5 posts in 2025; revisit after 2026 run |
| GermanRap | 5 | 25 | 5 posts in 2025; revisit after 2026 run |
| Grindcore | 5 | 836 | 5 posts in 2025; revisit after 2026 run |
| Ska | 5 | 1601 | 5 posts in 2025; revisit after 2026 run |
| nightdrive | 4 | 185 | 4 deduped posts in 2025 (0 passing); revisit after 2026 run |
| stonerrock | 4 | 379 | 4 deduped posts in 2025 (67 in 2024); revisit after 2026 run |
| vaporwave | 5 | 658 | 5 posts in 2025; revisit after 2026 run |
| UKGarage | 6 | 330 | 6 posts in 2025 (1 passing); revisit after 2026 run |
| UndergroundMusic | 10 | 673 | 10 posts in 2025 (4 passing); revisit after 2026 run |

## Re-Added Subreddits Watch (2026)

| Subreddit | Status | Hist Posts | YT xr* Lists | Effective Tracks |
| --- | --- | --- | --- | --- |
| reggae | active | 2125 | 1 | 1601 |
| witch_house | active | 2061 | 1 | 583 |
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

