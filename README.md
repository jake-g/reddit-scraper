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
- `reddit_scraper_tests.py`: Unit tests for library functions.
- `subreddit_config_test.py`: Unit tests for subreddit config invariants, merge
  map, and album thresholds.
- `reddit_analytics_test.py`: Unit tests for history consolidation, upsert
  idempotency, merge-target resolution, and 7-plot report generation.
- `TODO.md`: Yearly refresh SOP, Dec 30 re-run schedule, remaining notebook
  notes, and active 2026 checklist.
- `Makefile`: Automation targets (`help`, `run`, `dry-run`, `report`, `test`,
  `test-auth`, `format`, `clean`).
- `reports/`: Git-friendly consolidated ledger (`data/scrape_history.tsv`),
  wide summary (`data/subreddit_yearly_metrics.tsv`),
  `historical_scrape_report.md`, and 7 charts in `plots/*.png`.
- `notebooks/`: Active notebooks awaiting Python porting
  (`merge_reddit_logs.ipynb`, `merge_gemini_match_results.ipynb`).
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
make test        # Run all offline unit test suites
make format      # Format Python files (2-space indent, 80 chars, Google isort)
make report      # Rebuild scrape_history.tsv, metrics TSV, report, and 7 plots
make run         # Run the yearly scrape (uses cache by default)
```

## Remaining Notebooks

- `notebooks/merge_reddit_logs.ipynb`: Deduplicates newly scraped logs into
  `db/new_<YYYY>/` snapshots.
- `notebooks/merge_gemini_match_results.ipynb`: Merges Gemini match overrides
  back into scored YTMusic match TSVs for manual review.

See [TODO.md](TODO.md) for porting notes and the full yearly SOP.

## Highlight Changelog

- **Dec 2026**: Restored `secret.py` from bytecode (Mac and PC); centralized
  config, merge map, dated graveyard, purgatory, and album thresholds in
  `subreddit_config.py`; re-added `reggae`, `witch_house`, and `TropicalHouse`;
  recovered 5 unlisted 2025 subs (`complextro`, `electroswing`, `garagepunk`,
  `neosoul`, `motown`); added per-sub stats capture (`--stats_out`); moved
  legacy logs, notebooks, and `notes.md` into `legacy/<YYYY>/`; built
  git-friendly `reports/data/scrape_history.tsv` and 7-plot reporting suite
  (`reddit_analytics.py`); added `TODO.md`, `refresh_year_subreddits.py`,
  `Makefile`, unit tests, and `AGENTS.md` formatting alignment.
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
