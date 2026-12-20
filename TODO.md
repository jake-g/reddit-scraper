> **Navigation**: [README](README.md) | [TODO](TODO.md) | [Historical Report](reports/historical_scrape_report.md)

# Reddit Scraper Yearly Refresh Runbook

Completed Dec 2026 milestones and project timeline live in [README.md](README.md).
Historical narrative notes from 2019–2026 live in `legacy/2026/notes.md`.

---

## Yearly Refresh Runbook

- **Pre-flight authentication, config audit**
  - Confirm `reddit-scraper/secret.py` exists (gitignored) and Reddit API works:
    `make -C reddit-scraper test-auth`.
  - Confirm YouTube Music auth works (`ytmusic/browser.json`).
  - Run `make -C reddit-scraper test` and `make -C reddit-scraper dry-run` to
    verify `subreddit_config.py` counts and confirm zero duplicates or overlaps.

- **Initial scrape on PC**
  - On Windows: run `refresh_year_subreddits.ps1` (logs to
    `reddit_scraper_yearly_update.log`).
  - Cross-platform: run `make -C reddit-scraper run`.
  - Writes per-subreddit stats to `reports/data/scrape_run_stats_<YYYY>.tsv`.

- **Two-pass year-end refresh schedule**
  - Re-run on Dec 30 to catch final posts of the year.
  - `--use_cache` reuses existing TSVs in `logs/`; pass `--no-cache` (with
    optional `--subs=sub1,sub2`) only for subreddits needing a final refresh.

- **Merge raw logs into `db/new_<YYYY>`**
  - Run `make -C reddit-scraper merge` (`merge_reddit_logs.py --year <YYYY>`).

- **Match, grade, upload to YouTube Music**
  - Run `make -C reddit-scraper yt-match` (resumable, checkpointed every 250
    queries).
  - Run `make -C reddit-scraper yt-grade` (precision grading and upsert into
    `logs/ytmusic/reddit_all_manual_labels.tsv`).
  - Run `make -C reddit-scraper yt-upload` (applies `MERGE_MAP`,
    `ALBUMS_ALLOWLIST` / `>= 8` albums, and `>= 10` track floor).

- **Fresh YouTube Music backup, report refresh**
  - Run `make -C ytmusic run` and `make -C ytmusic prune-deleted`.
  - Run `make -C reddit-scraper report` to update `scrape_history.tsv`,
    `subreddit_yearly_metrics.tsv`, `historical_scrape_report.md`, and 7 plots.

- **Archive raw logs, commit**
  - Move the year's raw `logs/` folders (keeping `logs/ytmusic/`) into
    `legacy/<YYYY>/logs/`.
  - Commit small, git-friendly artifacts (`reports/`, `subreddit_config.py`,
    `TODO.md`, `README.md`, and code), push, and sync PC (`make sync-pc`).

---

## Open Items

- [ ] Optional Dec 30, 2026 year-end catch-up re-run on PC (`--use_cache` /
      `--no-cache`).
- [ ] Revisit 2027 `PURGATORY_SUBS` (20) after next year's scrape.
- [ ] Upgrade `sync_to_ytmusic.py --phase match` in 2027 to query
      `ytm.get_song(youtube_id)` before falling back to text search.
- [ ] Evaluate adding `UKHipHop`, `synthpop`, `soul`, `funk`, or `afrobeats` in
      2027, and optionally port
      `legacy/2026/notebooks/merge_gemini_match_results.ipynb` to Python if
      Gemini CSV overrides are used again.
