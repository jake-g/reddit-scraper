> **Navigation**: [README](README.md) | [TODO](TODO.md) | [Historical Report](reports/historical_scrape_report.md)

# Reddit Scraper Yearly Refresh Runbook

Completed Dec 2026 milestones and project timeline live in [README.md](README.md).
Historical narrative notes from 2019–2026 live in `legacy/2026/notes.md`.

---

## 2026 Pipeline Stages

| Stage | Status | Details |
| :--- | :--- | :--- |
| Config, Prep | Done | `secret.py` restored, `subreddit_config.py` centralized (191 active, 55 banned, 25 graveyard, 20 purgatory), `RunningMusic` revived, 11 dead/spam subs archived |
| 2026 Scrape, Top-All Backfill | Done | 172 subs saved (12,087 media posts) + 25 `top-all` backfills on PC |
| Log Merge | Done | `merge_reddit_logs.py` merged 174 subs (12,994 new rows) into `db/new_2026/` |
| YTMusic Cleanup | Done | Deleted `xr darkjazz radio` (0 missing), merged/deleted `xr futuregarage` into `future garage`, deleted `xr Samplehunters radio` |
| YTMusic Match, Grade, Upload | Done | `12,634` matched, hardened grading `2,385` pass / 107 albums, `+3,159` tracks uploaded, 3 new album playlists, 3 underscore dupes merged |
| Fresh Backup, Report Refresh | Done | `make -C ytmusic run` (552 playlists) + `prune-deleted` committed/pushed; `reddit-scraper` reports refreshed |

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
  - Move the year's raw `logs/` folders into `legacy/<YYYY>/logs/`.
  - Commit small, git-friendly artifacts (`reports/`, `subreddit_config.py`,
    `TODO.md`, `README.md`, and code) and push and sync PC (`make sync-pc`).

---

## Remaining Open Items (2026)

- [ ] Optional Dec 30 year-end catch-up re-run on PC (`--use_cache` /
      `--no-cache`).
- [ ] Revisit 2027 `PURGATORY_SUBS` (20) after next year's run.
- [ ] Archive raw 2026 `logs/` folders into `legacy/2026/logs/` and optionally
      archive `notebooks/merge_reddit_logs.ipynb` (now ported to
      `merge_reddit_logs.py`).
- [ ] Optional future cleanup: port `notebooks/merge_gemini_match_results.ipynb`
      to a tested Python script, upgrade `sync_to_ytmusic.py --phase match` to
      look up `ytm.get_song(youtube_id)` before falling back to text search, and
      evaluate adding `UKHipHop`, `synthpop`, `soul`, `funk`, or `afrobeats`.
