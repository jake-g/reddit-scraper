# Reddit Scraper

This module scrapes Reddit music discovery subreddits for YouTube and
SoundCloud links, tracks per-subreddit run metrics, consolidates multi-year
history into a git-friendly ledger, and generates analytics reports.

## Files

- `scrape_subs.py`: Unified CLI to scrape media posts (`--subs` or `--all-subs`
  from config, `--dry-run` preview) and deduplicate raw logs into
  `db/new_<YEAR>/` (`--merge --year <YYYY>`).
- `reddit_scraper_lib.py`: Shared helpers for PRAW fetching, URL parsing, and
  string matching.
- `subreddit_config.example.py`: Default configuration with common music
  discovery subreddits across 7 genre clusters. Copy to `subreddit_config.py`
  or `personal/subreddit_config.py` (both gitignored) to customize clusters,
  bans, or merge maps; `scrape_subs.py` falls back to this file automatically.
- `reddit_scraper_tests.py`: Offline unit tests (library helpers, log merging,
  and config fallback).
- `Makefile`: Automation targets (`help`, `run`, `dry-run`, `merge`, `report`,
  `test`, `test-auth`, `format`, `clean`).

*Cross-service scripts (`sync_reddit_to_ytmusic.py`, `run_reddit_refresh.ps1`)
and reports (`reports/reddit/`) live in `../music-sources-unified/`. Local
Reddit-specific config (`subreddit_config.py`, `TODO.md`) lives in gitignored
`personal/`.*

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

## Highlight Changelog

- **Jan 2027**: Consolidated scraping, yearly batching, and log merging into `scrape_subs.py`; added `subreddit_config.example.py` and isolated cross-service bridges/reports in `music-sources-unified`.
- **Dec 2026**: Ported log merging and YTMusic sync from notebooks to Python with unit tests, centralized subreddit config, and completed the 2026 scrape.
- **May 2026**: Modularized repository layout and moved notebooks into `notebooks/`.
- **Dec 2025**: Expanded 2025 scrape and integrated Gemini-graded matches.
- **Jan 2025**: Experimented with ML-based match pass/fail classification.
- **Nov 2024**: Updated yearly runner and completed the 2024 full-year scrape.
- **May 2024**: Added manual labels using Gemini Advanced.
- **Jan 2024**: Scraped and processed 2023 full albums.
- **Jan 2023**: Implemented fuzzy match grading for YouTube–Reddit links.
- **Dec 2022**: Expanded scraping with 2022 subreddit additions.
- **Dec 2021**: Refreshed all-time subreddits and merged entries into the main DB.
- **Aug 2019**: Initial commit and start of the Reddit scraper project.
