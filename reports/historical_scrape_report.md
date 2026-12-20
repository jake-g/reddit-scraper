> **Navigation**: [README](../README.md) | [TODO](../TODO.md) | [Historical Report](historical_scrape_report.md)

# Reddit Scraper Historical Report

Consolidated from `reports/data/scrape_history.tsv` and current YouTube Music playlists.

## KPI Summary

| Metric | Value |
| --- | --- |
| Active targets (2026 config) | 191 |
| Purgatory watchlist | 20 |
| Graveyard (dated archive) | 25 |
| Banned list | 55 |
| Albums allowlist | 19 |
| `scrape_history.tsv` rows | 845 |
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
| 2026 | 180 | 12,098 | — | — | — | — |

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
| ArtPop | purgatory | 0 | 15 | xr 2020smusic radio | 191 | revisit_purgatory |
| codingmusic | purgatory | 0 | 27 | electronic Focus radio | 226 | revisit_purgatory |
| 2020sMusic | purgatory | 0 | 41 | — | 191 | revisit_purgatory |
| IndianIndie | purgatory | 0 | 47 | xr WorldMusic radio | 745 | revisit_purgatory |
| NuJazz | purgatory | 0 | 50 | xr jazz radio | 444 | revisit_purgatory |
| VikingMetal | purgatory | 0 | 50 | xr metal radio | 836 | revisit_purgatory |
| DesertBlues | purgatory | 0 | 54 | blues radio | 19 | revisit_purgatory |
| Brostep | purgatory | 0 | 171 | xr dubstep radio | 103 | revisit_purgatory |
| BinauralMusic | purgatory | 0 | 252 | xr musicforconcentration radio | 148 | revisit_purgatory |
| rainymood | purgatory | 0 | 1086 | ambient modern radio | 290 | revisit_purgatory |
| hiphopheadsnorthwest | active | 0 | 1144 | xr hiphop radio | 1767 | review_low_yield |
| MelancholyMusic | purgatory | 0 | 1403 | — | 294 | revisit_purgatory |
| nudisco | purgatory | 0 | 2594 | nudisco radio | 1696 | revisit_purgatory |
| futurebass | purgatory | 0 | 3002 | future bass | 256 | revisit_purgatory |
| complextro | purgatory | 1 | 142 | — | 114 | revisit_purgatory |
| 90shiphop | purgatory | 1 | 920 | Hip Hop 1990s radio | 337 | revisit_purgatory |
| bassheavy | purgatory | 1 | 2216 | — | 462 | revisit_purgatory |
| HyperPop | purgatory | 2 | 8 | xr futurebass radio | 923 | revisit_purgatory |
| Soca | purgatory | 2 | 78 | Reggae radio | 1601 | revisit_purgatory |
| AfroPop | purgatory | 2 | 106 | xr AfricanMusic radio | 284 | revisit_purgatory |

## Purgatory Watchlist

| Subreddit | Latest Posts | Effective YT Tracks | Note |
| --- | --- | --- | --- |
| futurebass | 0 | 256 | 0 posts in 2025 and 2026 (923 YT tracks); watch in 2027 |
| 90shiphop | 1 | 337 | 1 post in 2026 (0 in 2025); watch in 2027 |
| complextro | 1 | 114 | 1 post in 2026 (141 in 2025); watch in 2027 |
| bassheavy | 1 | 462 | 1 post in 2026; watch in 2027 |
| AfroPop | 2 | 284 | 2 posts in 2026; watch in 2027 |
| HyperPop | 2 | 923 | 2 posts in 2026; watch in 2027 |
| Soca | 2 | 1601 | 2 posts in 2026; watch in 2027 |
| trapmuzik | 2 | 1259 | 2 posts in 2026; watch in 2027 |
| BinauralMusic | 0 | 148 | 0 posts in 2026; watch in 2027 |
| DesertBlues | 0 | 19 | 0 posts in 2026; watch in 2027 |
| codingmusic | 0 | 226 | 0 posts in 2026; watch in 2027 |
| rainymood | 0 | 290 | 0 posts in 2026; watch in 2027 |
| nudisco | 0 | 1696 | 0 posts in 2026; watch in 2027 |
| NuJazz | 0 | 444 | 0 posts in 2026; watch in 2027 |
| 2020sMusic | 0 | 191 | 0 posts in 2026; watch in 2027 |
| ArtPop | 0 | 191 | 0 posts in 2026; watch in 2027 |
| Brostep | 0 | 103 | 0 posts in 2026; watch in 2027 |
| IndianIndie | 0 | 745 | 0 posts in 2026; watch in 2027 |
| MelancholyMusic | 0 | 294 | 0 posts in 2026; watch in 2027 |
| VikingMetal | 0 | 836 | 0 posts in 2026; watch in 2027 |

## Re-Added Subreddits Watch (2026)

| Subreddit | Status | Hist Posts | YT xr* Lists | Effective Tracks |
| --- | --- | --- | --- | --- |
| reggae | active | 2134 | 1 | 1601 |
| witch_house | active | 2105 | 1 | 583 |
| RunningMusic | active | 109 | 0 | 226 |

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
- **Archived subs in 2025 charts**: One graveyard entry appears under `Archived (Graveyard)` in 2025 plots: `HeavyMetal` (5 posts, 100% pass; merged to `xr metal radio`). `RunningMusic` (98 posts, 84.7% pass in 2025; 25 live YT/SC links in 2026) was revived on 2026-12-19.
