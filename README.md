> **Navigation**: [README](README.md) | [TODO](TODO.md) | [Historical Report](reports/historical_scrape_report.md)

# Reddit Scraper

This module scrapes Reddit music discovery subreddits for YouTube and
SoundCloud links, tracks per-subreddit run metrics, consolidates multi-year
history into a git-friendly ledger, and generates analytics reports.

## Files

- `subreddit_config.py`: Single source of truth for active clusters (191),
  banned (55), dated graveyard (25), purgatory (20), 2026 YTMusic `MERGE_MAP`,
  album allowlist (19), and playlist thresholds.
- `refresh_year_subreddits.py`: Cross-platform yearly scrape runner reading
  from `subreddit_config.py` (supports `--dry-run`, `--no-cache`, and
  `--stats_out`).
- `refresh_year_subreddits.ps1`: Thin Windows PowerShell wrapper invoking
  `refresh_year_subreddits.py`.
- `scrape_subs.py`: Main scraper that fetches media posts and emits per-sub
  run stats TSVs.
- `reddit_analytics.py`: Consolidates history into
  `reports/data/scrape_history.tsv` and generates wide metrics, 7 PNG plots,
  and `reports/historical_scrape_report.md`.
- `reddit_scraper_lib.py`: Shared helpers for fetching data and string
  processing.
- `merge_reddit_logs.py`: Deduplicates raw scraped TSV logs into
  `db/new_<YEAR>/` snapshots (ported from `merge_reddit_logs.ipynb`).
- `sync_to_ytmusic.py`: Resumable 3-phase CLI (`match`, `grade`, `upload`)
  syncing `db/new_<YEAR>/` entries to YouTube Music using `subreddit_config.py`.
- `reddit_scraper_tests.py`: Unit tests for library functions.
- `subreddit_config_test.py`: Unit tests for subreddit config invariants, merge
  map, and album thresholds.
- `reddit_analytics_test.py`: Unit tests for history consolidation, upsert
  idempotency, merge-target resolution, and 7-plot report generation.
- `merge_reddit_logs_test.py`: Unit tests for cross-year log deduplication and
  schema preservation.
- `sync_to_ytmusic_test.py`: Unit tests for title scrubbing, fuzzy scoring, and
  grading rules.
- `TODO.md`: Yearly refresh SOP, Dec 30 re-run schedule, remaining notebook
  notes, and open 2026 tasks.
- `Makefile`: Automation targets (`help`, `run`, `dry-run`, `merge`,
  `yt-match`, `yt-grade`, `yt-upload`, `report`, `test`, `test-auth`, `format`,
  `clean`).
- `reports/`: Git-friendly consolidated ledger (`data/scrape_history.tsv`),
  wide summary (`data/subreddit_yearly_metrics.tsv`),
  `historical_scrape_report.md`, and 7 charts in `plots/*.png`.
- `notebooks/`: Legacy notebooks (`merge_reddit_logs.ipynb` now ported to
  `merge_reddit_logs.py`; `merge_gemini_match_results.ipynb` retained for
  optional Gemini CSV override merges).
- `legacy/<YYYY>/`: Year-organized archive of older scripts, notebooks, raw
  logs, and historical `notes.md`.

## Setup

Install dependencies locally:

```bash
pip install -r requirements.txt
```

## Common Commands

```bash
make dry-run     # Preview active targets and command without scraping
make test-auth   # Verify Reddit API credentials (read-only, 1 post)
make test        # Run all 5 offline unit test suites
make format      # Format Python files (2-space indent, 80 chars, Google isort)
make merge       # Merge raw YEAR logs into db/new_YEAR
make yt-match    # Match db/new_YEAR against YouTube Music (resumable)
make yt-grade    # Grade scored YEAR matches and update manual labels DB
make yt-upload   # Upload passing YEAR tracks and albums to YouTube Music
make report      # Rebuild scrape_history.tsv, metrics TSV, report, and 7 plots
make run         # Run the yearly scrape (uses cache by default)
```

## Remaining Notebooks

- `notebooks/merge_reddit_logs.ipynb`: Ported to `merge_reddit_logs.py` (can be
  archived to `legacy/2026/` after verifying the 2026 run).
- `notebooks/merge_gemini_match_results.ipynb`: Merges optional Gemini match
  override CSVs back into scored YTMusic match TSVs for manual review.

See [TODO.md](TODO.md) for porting notes and the full yearly SOP.

## Timeline Summary

| Date | Milestone |
| :--- | :--- |
| Dec 2026 | Restored `secret.py`; centralized `subreddit_config.py`; ran 2026 scrape (12,087 posts) + 25 `top-all` backfills; merged 174 subs (12,994 new rows) into `db/new_2026/`; cleaned 3 YTMusic playlists; ported `merge_reddit_logs.py` and `sync_to_ytmusic.py` with unit tests; built `scrape_history.tsv` and 7-plot analytics |
| May 2026 | Modularized repository layout and moved notebooks into `notebooks/` |
| Dec 2025 | Expanded 2025 scrape with deep-research subs and Gemini match grading |
| Jan 2025 | Tested ML-based match pass/fail classification |
| Nov 2024 | Updated yearly runner script and completed 2024 full-year scrape |
| May 2024 | Added manual labels using Gemini Advanced |
| Jan 2024 | Scraped and processed 2023 full albums |
| Jan 2023 | Implemented fuzzy match grading for YouTube-Reddit links |
| Dec 2022 | Expanded scraping to include 2022 subreddit additions |
| Dec 2021 | Refreshed all-time subreddits and merged entries into central DB |
| Aug 2019 | Initial commit and start of Reddit scraper project |

## Highlight Changelog

- **Dec 2026**
  - **Auth, repo hygiene, archive check:** Restored `secret.py` from bytecode
    on Mac and PC; verified PC archives (`D:\D_Archive`, `D:\B_Archive`, `W:\`)
    contain no deeper Reddit history beyond local `db/` and
    `legacy/2019-2025/`; reorganized old logs, notebooks, and `notes.md` into
    `legacy/<YYYY>/`; fixed `redacted/` Forgejo remote URL
    (`redacted-tracker.git`).
  - **Config, purgatory, graveyard (`subreddit_config.py`):** 191 active, 55
    banned, 25 graveyard, 20 purgatory (2027 watch), 19 `ALBUMS_ALLOWLIST`.
    Promoted 7 bounced-back purgatory subs (`Grindcore`, `GermanRap`, `Ska`,
    `stonerrock`, `UKGarage`, `vaporwave`, `Sludge`); archived 4 zero-post
    purgatory subs (`LatinPopHeads`, `Elephant6`, `nightdrive`,
    `UndergroundMusic`) plus 7 broken, spam, or dead subs (`bossanova` 404,
    `soundsvintage` 403, `RootsMusic` vinyl DJ sets, `Trap` live EDM sets,
    `Samplehunters` loop kits, `TropicalHouse`, `synthrock`); recovered 5
    unlisted 2025 subs (`complextro`, `electroswing`, `garagepunk`, `neosoul`,
    `motown`); probed 29 archived or banned subs live via PRAW and revived
    `RunningMusic` (98 posts / 84.7% pass in 2025, 11 media posts in 2026);
    kept `reggae` (9) and `witch_house` (44).
  - **2026 scrape, merge, YTMusic sync:** Ran 2026 scrape on PC (172 saved,
    12,087 media posts, +24.5% vs. 2025) plus 25 `top-all` backfills; ported
    `merge_reddit_logs.py` (merged 174 subs / 12,994 new rows into
    `db/new_2026/`) and resumable `sync_to_ytmusic.py` (12,634 matched;
    hardened grading 2,385 pass / 107 albums rejecting karaoke, tributes,
    covers, and wrong artists while preserving accented, hyphenated, and CJK
    artists; +3,159 tracks uploaded across playlists including 3 new album
    playlists: `xr bluesrock albums`, `xr deathmetal albums`,
    `xr psybient albums`).
  - **YTMusic cleanup, merge rules:** Mapped `xr electroswing radio` to
    `electronic big beats radio`; kept `icm`, `BinauralMusic`, `soca`,
    `desertblues`, and `gamemusic` standalone; deleted `xr darkjazz radio` (0
    missing in `xr jazznoir radio`), merged and deleted `xr futuregarage` into
    `future garage`, deleted `xr Samplehunters radio`; merged and deleted 3
    underscore-naming duplicates (`xr Punk_Rock radio`, `xr witch_house radio`,
    `xr Cyberpunk_Music radio`) and added their aliases (plus
    `xr tech_house radio`) to `MERGE_MAP`.
  - **Analytics, tooling:** Built git-friendly
    `reports/data/scrape_history.tsv`, `subreddit_yearly_metrics.tsv`,
    `historical_scrape_report.md`, and 7 PNG plots (`reddit_analytics.py`),
    added `refresh_year_subreddits.py`, `Makefile`, `TODO.md` SOP, and 5
    offline unit test suites; aligned docs with `AGENTS.md`.
- **May 2026**: Modularized Reddit Scraper directory; moved notebooks to
  `notebooks/` and updated tracking.
- **Dec 2025**: Performed 2025 scrape with deep research additions and
  integrated Gemini-graded ratings.
- **Jan 2025**: Experimented with Machine Learning for match pass/fail
  verification.
- **Nov 2024**: Updated run scripts and performed a full-year run across
  expanded subreddits.
- **May 2024**: Added manual labels using Gemini Advanced.
- **Jan 2024**: Scraped and processed albums from 2023.
- **Jan 2023**: Implemented grading for fuzzy YouTube-Reddit matches.
- **Dec 2022**: Expanded scraping to include new 2022 subreddits.
- **Dec 2021**: Refreshed all subreddits for all time and merged entries into
  the main database.
- **Nov 2021**: Finalized the first set of subreddits with generated playlists.
- **Aug 2019**: Initial commit and start of the Reddit scraper project.
