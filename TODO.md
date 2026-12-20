> **Navigation**: [README](README.md) | [TODO](TODO.md) | [Historical Report](reports/historical_scrape_report.md)

# Reddit Scraper Yearly Refresh Runbook

Historical narrative notes from 2019–2026 live in `legacy/2026/notes.md`.
This document is the active checklist and standard operating procedure (SOP)
for every annual refresh.

---

## Yearly Refresh Runbook

- **Pre-flight authentication, config audit**
  - Confirm `reddit-scraper/secret.py` exists (gitignored) and Reddit API works:
    `make -C reddit-scraper test-auth`.
  - Confirm YouTube Music auth works (`ytmusic/browser.json`).
  - Run `make -C reddit-scraper test` and `make -C reddit-scraper dry-run` to
    verify `subreddit_config.py` counts and confirm zero duplicates or overlaps.
  - Review `CLUSTERS`, `MERGE_MAP`, `PURGATORY_SUBS`, `GRAVEYARD`, and
    `ALBUMS_ALLOWLIST` in `subreddit_config.py`.

- **Initial scrape on PC**
  - On Windows: run `refresh_year_subreddits.ps1` (logs to
    `reddit_scraper_yearly_update.log`).
  - Cross-platform: run `make -C reddit-scraper run` (or `make reddit` from
    root).
  - Writes per-subreddit stats (`saved`, `skipped_cached`, `skipped_low_yield`,
    `error`, `posts_fetched`, `elapsed_sec`) to
    `reports/data/scrape_run_stats_<YYYY>.tsv`.

- **Two-pass year-end refresh schedule**
  - Initial 2026 pass runs right after committing this prep work.
  - **Dec 30 year-end re-run**: re-run the scraper the day before year-end to
    catch final posts of the year.
  - By default `--use_cache` reuses existing TSVs in `logs/` so already-scraped
    subreddits are skipped quickly.
  - To refresh top-of-year posts for all subreddits (or specific high-volume
    subreddits) on Dec 30, either move the prior cached TSVs aside or pass
    `--no-cache` (with optional `--subs=sub1,sub2`).

- **Merge raw logs into `db/new_<YYYY>`**
  - Run `notebooks/merge_reddit_logs.ipynb` to deduplicate new scraped TSVs
    against prior years and write `db/new_<YYYY>/`.

- **YouTube Music matching, Gemini grading**
  - Run `ytmusic/notebooks/reddit_logs_to_ytmusic_playlists.ipynb` to score new
    tracks and albums against YTMusic.
  - Grade ambiguous matches with Gemini and merge results using
    `notebooks/merge_gemini_match_results.ipynb`, producing a year-specific
    `logs/ytmusic/reddit_<YYYY>-new_...gemini-graded_<DATE>.tsv`.

- **Playlist creation, update**
  - Apply `subreddit_config.MERGE_MAP` (case-insensitive via
    `resolve_playlist_target()`).
  - Route album tracks using `should_create_albums_playlist()`: create a fresh
    `xr <sub> albums` playlist only if the subreddit is in `ALBUMS_ALLOWLIST`
    or has `>= 8` unique passing albums; otherwise route into the target radio
    playlist.
  - Enforce `MIN_TRACKS_FOR_NEW_PLAYLIST = 10` to avoid creating tiny cluttered
    playlists.

- **History consolidation, report generation**
  - Run `make -C reddit-scraper report`.
  - Upserts `db/`, `reports/data/scrape_run_stats_<YYYY>.tsv`, and any
    year-specific Gemini-graded TSVs into the canonical git-tracked ledger
    `reports/data/scrape_history.tsv`, and refreshes:
    - `reports/data/subreddit_yearly_metrics.tsv`
    - `reports/historical_scrape_report.md`
    - `reports/plots/*.png` (7 charts)

- **Metrics-driven subreddit review**
  - Inspect `reports/historical_scrape_report.md` and
    `reports/data/subreddit_yearly_metrics.tsv`.
  - Move confirmed zero-yield or redundant subs into `GRAVEYARD` (with date and
    reason), flag low-yield subs (`<= 5` posts) in `PURGATORY_SUBS`, and update
    `MERGE_MAP` for any newly merged or renamed YTMusic playlists.

- **Archive raw logs, commit**
  - Move the year's raw `logs/` folders into `legacy/<YYYY>/logs/`.
  - Commit the small, git-friendly artifacts:
    `reports/data/scrape_history.tsv`, `reports/data/subreddit_yearly_metrics.tsv`,
    `reports/historical_scrape_report.md`, `reports/plots/*.png`,
    `subreddit_config.py`, `TODO.md`, and code changes.
  - Push and sync PC and Mac repos (`make sync-pc`).

---

## Remaining Notebooks (Porting Candidates)

Only two active notebooks remain in `notebooks/` (older notebooks such as
`reddit_yt_match_ml.ipynb` have already been moved to `legacy/2024/`):

- **`notebooks/merge_reddit_logs.ipynb`**: Deduplicates newly scraped TSVs in
  `logs/` against historical runs and outputs per-subreddit `db/new_<YYYY>/`
  snapshots plus basic low-activity counts. Still needed until ported to a
  CLI script (`merge_reddit_logs.py`).
- **`notebooks/merge_gemini_match_results.ipynb`**: Merges Gemini-graded match
  override CSVs back into scored YTMusic match TSVs and filters unsure rows for
  manual review. Still needed until ported to a CLI script
  (`merge_gemini_matches.py`).

Once both are ported into tested Python modules, `notebooks/` can be archived
to `legacy/` as well.

---

## Active 2026 Run Checklist

### Prep Completed (Dec 19, 2026)

- [x] Verify Mac, PC, GitHub, and Forgejo repos are in sync.
- [x] Verify live YTMusic auth (`ytmusic/browser.json`).
- [x] Restore `reddit-scraper/secret.py` from bytecode (Mac and PC) and verify
      Reddit API auth.
- [x] Consolidate config into `subreddit_config.py` (191 active targets, 55
      banned, 25 graveyard, 20 purgatory for 2027 watch, 19 `ALBUMS_ALLOWLIST`).
- [x] Update 2026 `MERGE_MAP` from 2025 track-overlap forensics.
- [x] Re-add `reggae`, `witch_house`, and `TropicalHouse` to track metrics in
      2026.
- [x] Recover 5 unlisted 2025 subs missing from the old PowerShell script:
      `complextro`, `electroswing`, `garagepunk`, `neosoul`, `motown`.
- [x] Add per-subreddit run stats capture (`--stats_out`) to `scrape_subs.py`
      and `refresh_year_subreddits.py`.
- [x] Reorganize old logs, notebooks, and `notes.md` into `legacy/<YYYY>/`.
- [x] Confirm PC archives (`D:\D_Archive`, `D:\B_Archive`, `W:\`) contain no
      deeper Reddit history beyond local `db/` and `legacy/2019-2025`.
- [x] Build consolidated git-friendly ledger (`reports/data/scrape_history.tsv`)
      and 7-plot reporting suite (`reddit_analytics.py`, `make report`).
- [x] Align docs, reports, `requirements.txt`, `.gitignore`, and project
      `Makefile` with `AGENTS.md` guidelines (parent `Makefile` left untouched).

### Execution, Post-Run Review

- [x] Commit 2026 prep changes (`dc75029`, `b9fbfc7`).
- [x] Run initial 2026 yearly scrape on PC (17m47s, 172 saved, 12,087 media
      posts, 27 low-yield `<3`, 2 errors).
- [ ] Run Dec 30 year-end re-run (reuse cache for unchanged subs; use
      `--no-cache` or move cached TSVs for final top-of-year refresh).
- [x] Review `reports/data/scrape_run_stats_2026.tsv` for errors, zero-post
      staples, and low-yield subs (10/13 2025 zero-post staples bounced back;
      only `futurebass` (0), `synthrock` (0), and `90shiphop` (1) stayed low).
- [x] Manually check error subs before archiving: `bossanova` (404 NotFound)
      and `soundsvintage` (403 Forbidden/private) confirmed via authenticated
      PRAW and moved to `GRAVEYARD` (2026-12-19).
- [ ] Merge 2026 logs into `db/new_2026/` via
      `notebooks/merge_reddit_logs.ipynb`.
- [ ] Match 2026 tracks and albums to YTMusic and grade with Gemini.
- [ ] Apply `MERGE_MAP`, album threshold (`>= 8` or allowlisted), and `>= 10`
      track floor when creating or updating YTMusic playlists.
- [ ] Run `make -C reddit-scraper report` after grading to update
      `scrape_history.tsv`, `historical_scrape_report.md`, and all 7 plots
      with 2026 match/pass metrics.
- [x] Revisit 2026 `PURGATORY_SUBS` (11):
  - **Promoted back to active (7):** `Grindcore` (75), `GermanRap` (29),
    `Ska` (18), `stonerrock` (16), `UKGarage` (14), `vaporwave` (13),
    `Sludge` (12).
  - **Archived to `GRAVEYARD` (4):** `LatinPopHeads`, `Elephant6`,
    `nightdrive`, `UndergroundMusic`.
- [x] Evaluate re-added subs (3): kept `witch_house` (44) and `reggae` (9);
      archived `TropicalHouse` (0 in 2025 and 2026).
- [x] Audit 29 previously archived/banned subs via live PRAW: revived
      `RunningMusic` (25 live YT/SC links in 2026; 98 posts, 84.7% pass in
      2025; mapped to `electronic Focus`). All other 28 yielded 0-5 links.
- [x] Evaluate recovered 2025 subs (5): `garagepunk` (89), `electroswing` (45),
      `motown` (45), `neosoul` (38); moved `complextro` (1) to 2027 purgatory.
- [x] Archive noisy/dead subs (2026-12-19): `RootsMusic` (95% vinyl DJ sets),
      `Trap` (35% live EDM sets, 5.6% pass), `Samplehunters` (loop kits),
      `synthrock` (0 in 2025 and 2026).
- [x] Rotate 20 subs with 0-2 posts in 2026 into `PURGATORY_SUBS` for 2027
      watch.
- [ ] Consider optional new subs for future runs: `UKHipHop`, `synthpop`,
      `soul`, `funk`, `afrobeats`.
- [ ] Archive 2026 raw logs to `legacy/2026/logs/` and commit reports and
      config.
- [ ] Future cleanup: port `merge_reddit_logs.ipynb` and
      `merge_gemini_match_results.ipynb` to tested Python scripts.

### Remaining Manual Decisions

- **`electroswing` (66 posts in 2025 at 74.2% pass; 45 posts in 2026):** Keep
  standalone (creates `xr electroswing radio`, ~30-35 tracks) or add a
  `MERGE_MAP` rule to `electronic big beats radio` or `nudisco radio`.
- **`gamemusic` (`xr gamemusic radio`, 27 tracks):** Keep standalone or merge
  into `xr animemusic radio` (247 tracks).
- **YouTube Music manual playlist cleanup:**
  - Leftover duplicates already in `MERGE_MAP`: merge and delete
    `xr darkjazz radio` (47) into `xr jazznoir radio`, and `xr futuregarage`
    (15) into `future garage` (204).
  - Delete `xr Samplehunters radio` (23, loop kits).
  - Merge newly mapped small playlists: `xr icm radio` (30) into
    `xr WorldMusic radio`, `xr BinauralMusic radio` (31) into
    `xr musicforconcentration radio`, `xr soca radio` (49) into `Reggae radio`,
    and `xr desertblues` (19) into `blues`.
  - Optionally fold frozen graveyard like playlists (`xr HeadNodders` [29],
    `xr 90sPunk` [30], `xr dancepunk` [32]) into parent playlists.
- **2026 albums forecast (`>= 8` threshold):** Confirm whether to keep fresh
  albums playlists if Gemini grading confirms `>= 8` unique passing albums for
  `psybient` (33 album-like) and `bluesrock` (17 album-like).

### Manual Review Notes (Dec 19, 2026)

- **Initial 2026 scrape snapshot (`f47140d`):** Finished cleanly on PC in
  17m47s (avg 5.3s/sub) with 172 saved, 12,087 media posts (+24.5% vs. 2025's
  9,706), 27 low-yield (`<3`), and 2 HTTP errors. Raw 2026 TSVs live in `logs/`
  on PC (`gitignored`).
- **Purgatory, archive summary:** See checked items above (11 archived on
  2026-12-19, 7 promoted back to active, `RunningMusic` revived, 20 rotated
  into 2027 purgatory watch).

### YouTube Music Upload Steps (2026)

Nothing from the 2026 scrape has been pushed to YouTube Music yet.

- **Dec 30 year-end re-run (optional catch-up on PC):** Run
  `refresh_year_subreddits.ps1` (or `make -C reddit-scraper run`). Existing
  TSVs in `logs/` are reused automatically via `--use_cache`; pass `--no-cache`
  (with optional `--subs=sub1,sub2`) only for subreddits needing a fresh pass.
- **Merge raw 2026 TSVs into `db/new_2026/`:** Run
  `notebooks/merge_reddit_logs.ipynb` with `YEAR = 2026` and log paths pointing
  to the 2026 TSVs.
- **Score matches against YouTube Music:** Verify `ytmusic/browser.json` auth
  is valid, then run `ytmusic/notebooks/reddit_logs_to_ytmusic_playlists.ipynb`
  to generate 2026 scored matches.
- **Grade borderline matches with Gemini:** Grade ambiguous rows and merge
  overrides via `notebooks/merge_gemini_match_results.ipynb`, saving a
  year-specific `logs/ytmusic/reddit_2026-new_...gemini-graded_<DATE>.tsv`.
- **Create, update YouTube Music playlists:** Use `subreddit_config.py`:
  - Route titles through `resolve_playlist_target()` (`MERGE_MAP`).
  - Route albums through `should_create_albums_playlist()` (`ALBUMS_ALLOWLIST`
    or `>= 8` unique passing albums; otherwise into target radio).
  - Enforce `MIN_TRACKS_FOR_NEW_PLAYLIST = 10`.
- **Refresh reports, archive raw logs:** Run `make -C reddit-scraper report`
  to pull 2026 match/pass rates into `reports/data/scrape_history.tsv` and all
  7 plots, move raw 2026 `logs/` folders into `legacy/2026/logs/`, then commit
  and push updated config, `TODO.md`, and `reports/`.
