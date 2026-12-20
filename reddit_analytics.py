"""Consolidated git-friendly history ledger and analytics for Reddit scraper.

Builds and updates `reports/data/scrape_history.tsv` from local `db/` snapshots,
`reports/data/scrape_run_stats_YYYY.tsv`, and year-specific Gemini-graded match
TSVs, then generates wide summary metrics, PNG plots, and a Markdown report.
"""

from __future__ import annotations

import argparse
import logging
from pathlib import Path
import re
from typing import Any

import matplotlib
import numpy as np

matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

import subreddit_config  # noqa: E402

LOGGER = logging.getLogger(__name__)

HISTORY_COLUMNS: list[str] = [
    'year',
    'sub',
    'cluster',
    'status',
    'posts_scraped',
    'posts_matched',
    'posts_passed',
    'pass_rate',
    'albums_passed',
    'scrape_status',
    'source',
]

READDED_WATCHLIST: tuple[str, ...] = (
    'reggae', 'witch_house', 'RunningMusic'
)
RECOVERED_2025: tuple[str, ...] = (
    'complextro',
    'electroswing',
    'garagepunk',
    'neosoul',
    'motown',
)

CLUSTER_COLORS: dict[str, str] = {
    'Rock_And_Metal': '#ef4444',
    'Electronic': '#3b82f6',
    'HipHop_And_Rhythm': '#f59e0b',
    'Pop_And_Indie': '#10b981',
    'Jazz_Folk_And_Roots': '#8b5cf6',
    'By_Era_And_Region': '#ec4899',
    'By_Mood_And_Function': '#06b6d4',
}


def _norm_key(name: str) -> str:
  """Returns an alphanumeric lowercase key for cross-source matching."""
  return re.sub(r'[-_\s]+', '', str(name).strip().lower())


def _build_config_lookups() -> tuple[
    dict[str, str], dict[str, str], dict[str, str]
]:
  """Builds canonical name, cluster, and status lookups from config."""
  canonical: dict[str, str] = {}
  clusters: dict[str, str] = {}
  statuses: dict[str, str] = {}

  for cluster_name, subs in subreddit_config.CLUSTERS.items():
    for sub in subs:
      key = _norm_key(sub)
      canonical.setdefault(key, sub)
      clusters.setdefault(key, cluster_name)

  for sub in subreddit_config.get_active_subreddits():
    key = _norm_key(sub)
    canonical[key] = sub
    statuses[key] = 'active'

  for sub in subreddit_config.PURGATORY_SUBS:
    key = _norm_key(sub)
    canonical.setdefault(key, sub)
    statuses[key] = 'purgatory'

  for entry in subreddit_config.GRAVEYARD:
    sub = entry['sub']
    key = _norm_key(sub)
    canonical.setdefault(key, sub)
    statuses.setdefault(key, 'graveyard')

  for sub in subreddit_config.BANNED_SUBS:
    key = _norm_key(sub)
    canonical.setdefault(key, sub)
    statuses.setdefault(key, 'banned')

  return canonical, clusters, statuses


def _count_tsv_rows(path: Path) -> int:
  """Counts data rows (excluding header) in a TSV file."""
  try:
    with path.open('rb') as handle:
      lines = sum(1 for _ in handle)
    return max(lines - 1, 0)
  except OSError as exc:
    LOGGER.warning('Failed to count rows in %s: %s', path, exc)
    return 0


def _empty_row(year: int, sub: str) -> dict[str, Any]:
  """Returns an initialized canonical history row."""
  return {
      'year': int(year),
      'sub': sub,
      'cluster': '',
      'status': 'unlisted',
      'posts_scraped': 0,
      'posts_matched': 0,
      'posts_passed': 0,
      'pass_rate': 0.0,
      'albums_passed': 0,
      'scrape_status': '',
      'source': '',
  }


def _safe_int(val: Any) -> int:
  """Converts a scalar value to int, returning 0 on NaN or error."""
  try:
    if pd.isna(val):
      return 0
    return int(float(val))
  except (TypeError, ValueError):
    return 0


def _safe_float(val: Any) -> float:
  """Converts a scalar value to float, returning 0.0 on NaN or error."""
  try:
    if pd.isna(val):
      return 0.0
    return float(val)
  except (TypeError, ValueError):
    return 0.0


def _safe_str(val: Any) -> str:
  """Converts a scalar value to string, returning '' on NaN."""
  if pd.isna(val):
    return ''
  return str(val).strip()


def _is_pass_label(val: Any) -> bool:
  """Returns True if a manual/Gemini match label indicates a passing match."""
  return _safe_str(val).lower() in {'pass', '1', '1.0', 'true', 'yes', 'y'}


def _is_truthy(val: Any) -> bool:
  """Returns True if a flag value represents boolean True."""
  if isinstance(val, bool):
    return val
  return _safe_str(val).lower() in {'true', '1', '1.0', 'yes', 'y'}


def consolidate_history(
    db_dir: Path,
    graded_dir: Path,
    reports_data_dir: Path,
) -> pd.DataFrame:
  """Consolidates historical TSVs into the canonical scrape_history DataFrame.

  Args:
    db_dir: Path to `db/` containing `uploaded/` and `new_YYYY/` folders.
    graded_dir: Path to directory containing year-specific Gemini-graded TSVs.
    reports_data_dir: Path to `reports/data/` containing `scrape_history.tsv`
      and optional `scrape_run_stats_YYYY.tsv` files.

  Returns:
    Deterministically sorted canonical history DataFrame.
  """
  canonical, clusters, statuses = _build_config_lookups()
  records: dict[tuple[int, str], dict[str, Any]] = {}

  def get_or_create(year: int, raw_sub: str) -> dict[str, Any]:
    norm = _norm_key(raw_sub)
    key = (int(year), norm)
    if key not in records:
      records[key] = _empty_row(year, canonical.get(norm, raw_sub.strip()))
    return records[key]

  # Load existing canonical ledger to preserve prior years on fresh clones.
  history_path = reports_data_dir / 'scrape_history.tsv'
  if history_path.exists():
    existing = pd.read_csv(history_path, sep='\t', low_memory=False)
    for _, row in existing.iterrows():
      year = _safe_int(row.get('year'))
      sub = _safe_str(row.get('sub'))
      if not year or not sub:
        continue
      rec = get_or_create(year, sub)
      rec['posts_scraped'] = _safe_int(row.get('posts_scraped'))
      rec['posts_matched'] = _safe_int(row.get('posts_matched'))
      rec['posts_passed'] = _safe_int(row.get('posts_passed'))
      rec['pass_rate'] = _safe_float(row.get('pass_rate'))
      rec['albums_passed'] = _safe_int(row.get('albums_passed'))
      rec['scrape_status'] = _safe_str(row.get('scrape_status'))
      rec['source'] = _safe_str(row.get('source'))

  # Backfill/upsert from db/uploaded (baseline 2020) and db/new_YYYY.
  if db_dir.exists():
    uploaded_dir = db_dir / 'uploaded'
    if uploaded_dir.is_dir():
      for tsv in sorted(uploaded_dir.glob('*.tsv')):
        sub_raw = re.sub(r'_all$', '', tsv.stem)
        rec = get_or_create(2020, sub_raw)
        rec['posts_scraped'] = _count_tsv_rows(tsv)
        rec['scrape_status'] = rec['scrape_status'] or 'uploaded'
        rec['source'] = 'db/uploaded'

    for folder in sorted(db_dir.iterdir()):
      if not folder.is_dir():
        continue
      match = re.fullmatch(r'new_(\d{4})', folder.name)
      if not match:
        continue
      year = int(match.group(1))
      for tsv in sorted(folder.glob('*.tsv')):
        sub_raw = re.sub(r'_all$', '', tsv.stem)
        rec = get_or_create(year, sub_raw)
        rec['posts_scraped'] = _count_tsv_rows(tsv)
        rec['scrape_status'] = rec['scrape_status'] or 'saved'
        rec['source'] = f'db/{folder.name}'

  # Upsert from per-run stats TSVs (2026+ runs).
  if reports_data_dir.exists():
    for stats_tsv in sorted(reports_data_dir.glob('scrape_run_stats_*.tsv')):
      match = re.search(r'scrape_run_stats_(\d{4})\.tsv$', stats_tsv.name)
      if not match:
        continue
      year = int(match.group(1))
      stats_df = pd.read_csv(stats_tsv, sep='\t', low_memory=False)
      for _, row in stats_df.iterrows():
        sub_raw = _safe_str(row.get('sub'))
        if not sub_raw:
          continue
        rec = get_or_create(year, sub_raw)
        rec['posts_scraped'] = _safe_int(row.get('posts_fetched'))
        rec['scrape_status'] = _safe_str(row.get('status'))
        rec['source'] = f'scrape_run_{year}'

  # Upsert match/grading metrics from year-specific Gemini-graded TSVs.
  if graded_dir.exists():
    for graded_tsv in sorted(graded_dir.glob('reddit_*gemini-graded*.tsv')):
      match = re.match(r'^reddit_(\d{4})', graded_tsv.name)
      if not match:
        continue
      year = int(match.group(1))
      gdf = pd.read_csv(graded_tsv, sep='\t', low_memory=False)
      if 'reddit_sub' not in gdf.columns or 'manual_label' not in gdf.columns:
        LOGGER.warning('Skipping graded TSV missing columns: %s', graded_tsv)
        continue
      gdf = gdf.copy()
      gdf['_norm'] = gdf['reddit_sub'].astype(str).map(_norm_key)
      gdf['_pass'] = gdf['manual_label'].map(_is_pass_label)
      if 'is_album' in gdf.columns:
        gdf['_album_pass'] = gdf['_pass'] & gdf['is_album'].map(_is_truthy)
      else:
        gdf['_album_pass'] = False

      for norm, grp in gdf.groupby('_norm'):
        if not norm:
          continue
        raw_name = str(grp['reddit_sub'].iloc[0])
        rec = get_or_create(year, raw_name)
        matched = int(len(grp))
        passed = int(grp['_pass'].sum())
        rec['posts_matched'] = matched
        rec['posts_passed'] = passed
        rec['pass_rate'] = round(passed / matched, 4) if matched else 0.0
        rec['albums_passed'] = int(grp['_album_pass'].sum())

  # Refresh cluster and status from subreddit_config on every row.
  rows: list[dict[str, Any]] = []
  for (_, norm), rec in records.items():
    rec['sub'] = canonical.get(norm, rec['sub'])
    rec['cluster'] = clusters.get(norm, '')
    rec['status'] = statuses.get(norm, 'unlisted')
    rows.append(rec)

  df = pd.DataFrame(rows, columns=HISTORY_COLUMNS)
  if not df.empty:
    df = df.sort_values(
        by=['year', 'sub'],
        key=lambda col: col.str.lower() if col.dtype == 'object' else col,
    ).reset_index(drop=True)
  return df


def load_all_ytmusic_playlists(yt_playlists_tsv: Path) -> dict[str, int]:
  """Loads all YTMusic playlist titles and track counts (lowercase keyed).

  Args:
    yt_playlists_tsv: Path to `ytmusic/playlists/_playlists.tsv`.

  Returns:
    Mapping from lowercase playlist title to track count.
  """
  if not yt_playlists_tsv.exists():
    return {}
  pls = pd.read_csv(yt_playlists_tsv, sep='\t', low_memory=False)
  if 'title' not in pls.columns or 'trackCount' not in pls.columns:
    return {}
  mapping: dict[str, int] = {}
  for _, row in pls.iterrows():
    title = _safe_str(row.get('title'))
    if title:
      mapping[title.lower()] = _safe_int(row.get('trackCount'))
  return mapping


def load_ytmusic_xr_playlists(yt_playlists_tsv: Path) -> pd.DataFrame:
  """Parses `xr *` playlists from YTMusic's `_playlists.tsv` export.

  Args:
    yt_playlists_tsv: Path to `ytmusic/playlists/_playlists.tsv`.

  Returns:
    DataFrame with columns `norm`, `kind`, `title`, `track_count`.
  """
  cols = ['norm', 'kind', 'title', 'track_count']
  if not yt_playlists_tsv.exists():
    return pd.DataFrame(columns=cols)
  pls = pd.read_csv(yt_playlists_tsv, sep='\t', low_memory=False)
  if 'title' not in pls.columns or 'trackCount' not in pls.columns:
    return pd.DataFrame(columns=cols)

  rows: list[dict[str, Any]] = []
  for _, row in pls.iterrows():
    title = _safe_str(row.get('title'))
    if not title.lower().startswith('xr '):
      continue
    body = title[3:].strip()
    kind = 'like'
    if body.lower().endswith(' radio'):
      kind = 'radio'
      body = body[:-6].strip()
    elif body.lower().endswith(' albums'):
      kind = 'albums'
      body = body[:-7].strip()
    rows.append({
        'norm': _norm_key(body),
        'kind': kind,
        'title': title,
        'track_count': _safe_int(row.get('trackCount')),
    })
  return pd.DataFrame(rows, columns=cols)


def _recommend(status: str, latest_scraped: int) -> str:
  """Computes a simple review recommendation for a subreddit."""
  if status in ('graveyard', 'banned'):
    return 'archived'
  if status == 'purgatory':
    return 'revisit_purgatory'
  if latest_scraped <= 5:
    return 'review_low_yield'
  return 'keep'


def _resolve_merge_info(
    sub: str,
    yt_direct_total: int,
    all_pls_map: dict[str, int],
) -> tuple[str, int]:
  """Resolves MERGE_MAP target playlist name and effective track count."""
  candidates = [f'xr {sub} radio', f'xr {sub}']
  for raw in candidates:
    target = subreddit_config.resolve_playlist_target(raw)
    if target.lower() != raw.lower():
      return target, all_pls_map.get(target.lower(), yt_direct_total)
  # Check normalized underscore/hyphen variant (e.g. Punk_Rock -> Punk-Rock).
  alt = sub.replace('_', '-')
  if alt != sub:
    for raw in (f'xr {alt} radio', f'xr {alt}'):
      target = subreddit_config.resolve_playlist_target(raw)
      if target.lower() != raw.lower():
        return target, all_pls_map.get(target.lower(), yt_direct_total)
  return '', yt_direct_total


def build_yearly_metrics(
    history_df: pd.DataFrame,
    yt_xr_df: pd.DataFrame,
    all_pls_map: dict[str, int] | None = None,
) -> pd.DataFrame:
  """Builds the wide per-subreddit metrics summary table.

  Args:
    history_df: Canonical long-format scrape history DataFrame.
    yt_xr_df: Parsed YTMusic `xr *` playlist DataFrame.
    all_pls_map: Optional lowercase playlist title -> track count map.

  Returns:
    Wide summary DataFrame sorted by latest scrape count.
  """
  pls_lookup = all_pls_map or {}
  canonical, clusters, statuses = _build_config_lookups()
  years = sorted(history_df['year'].dropna().astype(int).unique().tolist())
  latest_year = max(years) if years else 0

  graded_years = sorted(
      history_df.loc[history_df['posts_matched'] > 0, 'year']
      .dropna()
      .astype(int)
      .unique()
      .tolist()
  )
  latest_graded_year = max(graded_years) if graded_years else 0

  yt_agg: dict[str, dict[str, int]] = {}
  if not yt_xr_df.empty:
    for _, row in yt_xr_df.iterrows():
      norm = str(row['norm'])
      entry = yt_agg.setdefault(
          norm,
          {'pl_count': 0, 'like': 0, 'radio': 0, 'albums': 0, 'total': 0},
      )
      tc = _safe_int(row['track_count'])
      entry['pl_count'] += 1
      entry[str(row['kind'])] += tc
      entry['total'] += tc

  hist_by_norm: dict[str, dict[int, dict[str, Any]]] = {}
  if not history_df.empty:
    for _, row in history_df.iterrows():
      norm = _norm_key(str(row['sub']))
      hist_by_norm.setdefault(norm, {})[int(row['year'])] = row.to_dict()

  all_norms = sorted(set(hist_by_norm.keys()) | set(yt_agg.keys()))
  out_rows: list[dict[str, Any]] = []
  for norm in all_norms:
    year_map = hist_by_norm.get(norm, {})
    sub = canonical.get(norm, '')
    if not sub and year_map:
      sub = str(next(iter(year_map.values()))['sub'])
    if not sub:
      sub = norm
    cluster = clusters.get(norm, '')
    status = statuses.get(norm, 'unlisted')
    yt_info = yt_agg.get(
        norm,
        {'pl_count': 0, 'like': 0, 'radio': 0, 'albums': 0, 'total': 0},
    )
    merge_target, target_yt_tracks = _resolve_merge_info(
        sub, yt_info['total'], pls_lookup
    )

    row_dict: dict[str, Any] = {
        'sub': sub,
        'cluster': cluster,
        'status': status,
        'merge_target': merge_target,
        'yt_playlists': yt_info['pl_count'],
        'yt_like_tracks': yt_info['like'],
        'yt_radio_tracks': yt_info['radio'],
        'yt_albums_tracks': yt_info['albums'],
        'yt_total_tracks': yt_info['total'],
        'target_yt_tracks': target_yt_tracks,
    }
    total_scraped = 0
    years_active = 0
    incr_total = 0
    for year in years:
      cnt = _safe_int(year_map.get(year, {}).get('posts_scraped', 0))
      row_dict[f'y{year}'] = cnt
      total_scraped += cnt
      if year >= 2021 and cnt > 0:
        years_active += 1
        incr_total += cnt

    latest_rec = year_map.get(latest_year, {})
    graded_rec = year_map.get(latest_graded_year, {})
    latest_scraped = _safe_int(latest_rec.get('posts_scraped', 0))

    row_dict['years_active'] = years_active
    row_dict['avg_posts_per_active_year'] = (
        round(incr_total / years_active, 1) if years_active else 0.0
    )
    row_dict['total_scraped'] = total_scraped
    row_dict['latest_year'] = latest_year
    row_dict['latest_scraped'] = latest_scraped
    row_dict['latest_graded_year'] = latest_graded_year
    row_dict['latest_matched'] = _safe_int(graded_rec.get('posts_matched', 0))
    row_dict['latest_passed'] = _safe_int(graded_rec.get('posts_passed', 0))
    row_dict['latest_pass_rate'] = _safe_float(graded_rec.get('pass_rate', 0.0))
    row_dict['latest_albums_passed'] = _safe_int(
        graded_rec.get('albums_passed', 0)
    )
    row_dict['recommendation'] = _recommend(status, latest_scraped)
    out_rows.append(row_dict)

  df = pd.DataFrame(out_rows)
  if not df.empty:
    df = df.sort_values(
        by=['latest_scraped', 'total_scraped', 'sub'],
        ascending=[False, False, True],
    ).reset_index(drop=True)
  return df


def _plot_yearly_volume(history_df: pd.DataFrame, out_path: Path) -> None:
  """Plots 2-panel yearly volume: base vs incremental, plus zoomed trend."""
  fig, (ax_left, ax_right) = plt.subplots(
      1, 2, figsize=(11.5, 4.8), gridspec_kw={'width_ratios': [1, 2.2]}
  )
  if not history_df.empty:
    yearly = (
        history_df.groupby('year')
        .agg(
            total_posts=('posts_scraped', 'sum'),
            active_subs=('posts_scraped', lambda s: int((s > 0).sum())),
        )
        .reset_index()
        .sort_values('year')
    )
    base_posts = int(yearly.loc[yearly['year'] <= 2020, 'total_posts'].sum())
    incr_df = yearly[yearly['year'] >= 2021].copy()
    incr_posts = int(incr_df['total_posts'].sum())

    labels_l = ['Base\n(<=2020)', 'Incremental\n(2021+)']
    bars_l = ax_left.bar(
        labels_l, [base_posts, incr_posts], color=['#64748b', '#3b82f6'], width=0.6
    )
    for bar in bars_l:
      height = bar.get_height()
      ax_left.text(
          bar.get_x() + bar.get_width() / 2,
          height,
          f'{int(height):,}',
          ha='center',
          va='bottom',
          fontsize=9,
      )
    ax_left.set_ylabel('Total Posts Scraped')
    ax_left.set_title('Baseline vs Incremental Total')
    ax_left.grid(axis='y', linestyle='--', alpha=0.3)

    if not incr_df.empty:
      x_labels = [str(int(y)) for y in incr_df['year']]
      bars_r = ax_right.bar(
          x_labels, incr_df['total_posts'], color='#3b82f6', alpha=0.85
      )
      for bar, subs in zip(bars_r, incr_df['active_subs']):
        height = bar.get_height()
        avg = height / subs if subs else 0.0
        ax_right.text(
            bar.get_x() + bar.get_width() / 2,
            height,
            f'{int(height):,}\n({avg:.0f}/sub)',
            ha='center',
            va='bottom',
            fontsize=8,
        )
      ax_right.set_ylim(0, max(incr_df['total_posts']) * 1.22)
      ax_right.set_ylabel('Incremental Posts Scraped', color='#1d4ed8')
      ax_right.tick_params(axis='y', labelcolor='#1d4ed8')

      ax_twin = ax_right.twinx()
      ax_twin.plot(
          x_labels,
          incr_df['active_subs'],
          color='#f59e0b',
          marker='o',
          linewidth=2.2,
      )
      ax_twin.set_ylabel('Subreddits with Posts', color='#b45309')
      ax_twin.tick_params(axis='y', labelcolor='#b45309')
    ax_right.set_title('Yearly Incremental Posts (2021+)')
    ax_right.grid(axis='y', linestyle='--', alpha=0.3)
  fig.tight_layout()
  fig.savefig(out_path, dpi=150)
  plt.close(fig)


def _plot_top_subreddits(history_df: pd.DataFrame, out_path: Path) -> None:
  """Plots top 25 subreddits by scraped posts in the latest year."""
  latest_years = sorted(
      history_df.loc[history_df['posts_scraped'] > 0, 'year'].unique().tolist()
  )
  latest_year = int(max(latest_years)) if latest_years else 0
  fig, ax = plt.subplots(figsize=(9.5, 7.2))
  if latest_year:
    top_df = (
        history_df[history_df['year'] == latest_year]
        .sort_values('posts_scraped', ascending=False)
        .head(25)
        .sort_values('posts_scraped', ascending=True)
    )
    bars = ax.barh(top_df['sub'], top_df['posts_scraped'], color='#10b981')
    max_val = float(top_df['posts_scraped'].max()) if not top_df.empty else 1.0
    for bar in bars:
      width = bar.get_width()
      ax.text(
          width + max_val * 0.01,
          bar.get_y() + bar.get_height() / 2,
          f'{int(width)}',
          va='center',
          fontsize=8,
      )
    ax.set_xlim(0, max_val * 1.12)
    ax.set_xlabel('Posts Scraped')
    ax.set_title(f'Top 25 Subreddits by Posts Scraped ({latest_year})')
  else:
    ax.set_title('Top 25 Subreddits by Posts Scraped (No Data)')
  ax.grid(axis='x', linestyle='--', alpha=0.3)
  fig.tight_layout()
  fig.savefig(out_path, dpi=150)
  plt.close(fig)


def _plot_match_pass_rate(history_df: pd.DataFrame, out_path: Path) -> None:
  """Plots match pass rates for top 25 matched subs with mean line."""
  graded_years = sorted(
      history_df.loc[history_df['posts_matched'] > 0, 'year'].unique().tolist()
  )
  latest_graded = int(max(graded_years)) if graded_years else 0
  fig, ax = plt.subplots(figsize=(9.5, 7.2))
  if latest_graded:
    year_df = history_df[
        (history_df['year'] == latest_graded)
        & (history_df['posts_matched'] > 0)
    ]
    total_matched = float(year_df['posts_matched'].sum())
    mean_rate = (
        (float(year_df['posts_passed'].sum()) / total_matched) * 100.0
        if total_matched
        else 0.0
    )
    mdf = (
        year_df.sort_values('posts_matched', ascending=False)
        .head(25)
        .sort_values('pass_rate', ascending=True)
    )
    labels = [
        f'{s} (n={int(m)})'
        for s, m in zip(mdf['sub'], mdf['posts_matched'])
    ]
    bars = ax.barh(labels, mdf['pass_rate'] * 100.0, color='#6366f1')
    for bar in bars:
      width = bar.get_width()
      ax.text(
          width + 1.0,
          bar.get_y() + bar.get_height() / 2,
          f'{width:.1f}%',
          va='center',
          fontsize=7.5,
      )
    ax.axvline(
        mean_rate,
        color='#ef4444',
        linestyle='--',
        linewidth=1.4,
        label=f'Overall mean ({mean_rate:.1f}%)',
    )
    ax.legend(loc='lower right')
    ax.set_xlabel('Gemini Match Pass Rate (%)')
    ax.set_xlim(0, 108)
    ax.set_title(
        f'Match Pass Rate — Top 25 Matched Subreddits ({latest_graded})'
    )
  else:
    ax.set_title('Match Pass Rate (No Graded Data)')
  ax.grid(axis='x', linestyle='--', alpha=0.3)
  fig.tight_layout()
  fig.savefig(out_path, dpi=150)
  plt.close(fig)


def _plot_playlist_buckets(yt_xr_df: pd.DataFrame, out_path: Path) -> None:
  """Plots categorical stacked bar chart of YTMusic xr* playlist sizes."""
  buckets = [
      ('<10', 0, 9),
      ('10-24', 10, 24),
      ('25-49', 25, 49),
      ('50-99', 50, 99),
      ('100-249', 100, 249),
      ('250-499', 250, 499),
      ('500-999', 500, 999),
      ('1k+', 1000, 10**9),
  ]
  fig, ax = plt.subplots(figsize=(9.5, 5.0))
  if not yt_xr_df.empty:
    labels = [b[0] for b in buckets]
    x = np.arange(len(buckets))
    bottom = np.zeros(len(buckets), dtype=int)
    for kind, color in (
        ('radio', '#3b82f6'),
        ('like', '#10b981'),
        ('albums', '#f59e0b'),
    ):
      sub = yt_xr_df[yt_xr_df['kind'] == kind]['track_count']
      counts = np.array(
          [int(((sub >= lo) & (sub <= hi)).sum()) for _, lo, hi in buckets],
          dtype=int,
      )
      ax.bar(
          x,
          counts,
          bottom=bottom,
          color=color,
          label=f'{kind} (n={len(sub)})',
          edgecolor='white',
      )
      bottom += counts
    for idx, total in enumerate(bottom):
      if total > 0:
        ax.text(
            idx,
            total + 0.5,
            str(int(total)),
            ha='center',
            va='bottom',
            fontsize=8.5,
        )
    ax.set_xticks(x)
    ax.set_xticklabels(labels)
    ax.set_ylim(0, max(int(bottom.max()), 1) * 1.16)
    ax.legend()
  ax.set_xlabel('Track Count Bucket')
  ax.set_ylabel('Number of Playlists')
  ax.set_title('YTMusic xr* Playlist Size Distribution by Type')
  ax.grid(axis='y', linestyle='--', alpha=0.3)
  fig.tight_layout()
  fig.savefig(out_path, dpi=150)
  plt.close(fig)


def _plot_cluster_breakdown(history_df: pd.DataFrame, out_path: Path) -> None:
  """Plots latest-year scraped vs passed posts grouped by genre cluster."""
  latest_years = sorted(
      history_df.loc[history_df['posts_scraped'] > 0, 'year'].unique().tolist()
  )
  latest_year = int(max(latest_years)) if latest_years else 0
  fig, ax = plt.subplots(figsize=(9.5, 5.2))
  if latest_year:
    ydf = history_df[history_df['year'] == latest_year].copy()
    ydf['cluster_lbl'] = ydf['cluster'].replace('', 'Archived (Graveyard)')
    agg = (
        ydf.groupby('cluster_lbl')
        .agg(
            subs=('sub', 'nunique'),
            scraped=('posts_scraped', 'sum'),
            passed=('posts_passed', 'sum'),
        )
        .reset_index()
        .sort_values('scraped', ascending=True)
    )
    y = np.arange(len(agg))
    h = 0.38
    ax.barh(y + h / 2, agg['scraped'], height=h,
            color='#3b82f6', label='Scraped')
    ax.barh(y - h / 2, agg['passed'], height=h, color='#10b981', label='Passed')
    labels = [
        f"{c.replace('_', ' ')} ({int(s)} subs)"
        for c, s in zip(agg['cluster_lbl'], agg['subs'])
    ]
    ax.set_yticks(y)
    ax.set_yticklabels(labels)
    ax.set_xlabel('Post Count')
    ax.set_title(f'Cluster Breakdown: Scraped vs Passed ({latest_year})')
    ax.legend()
  else:
    ax.set_title('Cluster Breakdown (No Data)')
  ax.grid(axis='x', linestyle='--', alpha=0.3)
  fig.tight_layout()
  fig.savefig(out_path, dpi=150)
  plt.close(fig)


def _plot_pass_rate_scatter(history_df: pd.DataFrame, out_path: Path) -> None:
  """Plots matched volume vs pass rate scatter for subs with >= 10 matches."""
  graded_years = sorted(
      history_df.loc[history_df['posts_matched'] > 0, 'year'].unique().tolist()
  )
  latest_graded = int(max(graded_years)) if graded_years else 0
  fig, ax = plt.subplots(figsize=(9.8, 6.2))
  if latest_graded:
    sdf = history_df[
        (history_df['year'] == latest_graded)
        & (history_df['posts_matched'] >= 10)
    ].copy()
    if not sdf.empty:
      for cluster, grp in sdf.groupby('cluster'):
        color = CLUSTER_COLORS.get(str(cluster), '#64748b')
        lbl = (
            str(cluster).replace('_', ' ')
            if cluster
            else 'Archived (Graveyard)'
        )
        ax.scatter(
            grp['posts_matched'],
            grp['pass_rate'] * 100.0,
            s=48,
            alpha=0.8,
            color=color,
            label=lbl,
            edgecolors='white',
            linewidth=0.5,
        )
      med_x = float(sdf['posts_matched'].median())
      med_y = float((sdf['pass_rate'] * 100.0).median())
      ax.axvline(med_x, color='#94a3b8', linestyle='--', linewidth=1)
      ax.axhline(med_y, color='#94a3b8', linestyle='--', linewidth=1)

      # Annotate standout subreddits with staggered offsets to avoid overlap.
      standouts = pd.concat([
          sdf.nlargest(4, 'posts_matched'),
          sdf.nlargest(3, 'pass_rate'),
          sdf.nsmallest(3, 'pass_rate'),
      ]).drop_duplicates(subset=['sub']).sort_values(
          ['pass_rate', 'posts_matched']
      )
      placed: list[tuple[float, float]] = []
      for _, row in standouts.iterrows():
        x_val = float(row['posts_matched'])
        y_val = float(row['pass_rate']) * 100.0
        dy = 4
        dx = 5
        ha = 'left'
        if x_val > sdf['posts_matched'].max() * 0.88:
          dx = -6
          ha = 'right'
        for px, py in placed:
          if abs(x_val - px) < 28 and abs(y_val - py) < 4:
            dy -= 11
        placed.append((x_val, y_val))
        ax.annotate(
            str(row['sub']),
            (x_val, y_val),
            xytext=(dx, dy),
            textcoords='offset points',
            fontsize=7.5,
            ha=ha,
            alpha=0.9,
        )
      ax.legend(fontsize=7.5, loc='lower right', ncol=2)
    ax.set_xlabel('Posts Matched')
    ax.set_ylabel('Gemini Match Pass Rate (%)')
    ax.set_ylim(0, 105)
    ax.set_title(
        f'Match Pass Rate vs Matched Volume (>=10 matches, {latest_graded})'
    )
  else:
    ax.set_title('Match Pass Rate vs Matched Volume (No Graded Data)')
  ax.grid(linestyle='--', alpha=0.3)
  fig.tight_layout()
  fig.savefig(out_path, dpi=150)
  plt.close(fig)


def _plot_retention_heatmap(
    history_df: pd.DataFrame,
    metrics_df: pd.DataFrame,
    out_path: Path,
) -> None:
  """Plots multi-year post count heatmap for top 30 active/purgatory subs."""
  years = sorted(
      [int(y) for y in history_df['year'].unique() if int(y) >= 2021]
  )
  fig, ax = plt.subplots(figsize=(9.5, 9.0))
  if years and not metrics_df.empty:
    eligible = metrics_df[
        metrics_df['status'].isin(['active', 'purgatory'])
    ].sort_values('total_scraped', ascending=False).head(30)
    if not eligible.empty:
      y_cols = [f'y{y}' for y in years if f'y{y}' in eligible.columns]
      mat = eligible[y_cols].to_numpy(dtype=float)
      log_mat = np.log1p(mat)
      im = ax.imshow(log_mat, aspect='auto', cmap='YlGnBu')
      ax.set_xticks(np.arange(len(y_cols)))
      ax.set_xticklabels([c[1:] for c in y_cols])
      ax.set_yticks(np.arange(len(eligible)))
      ax.set_yticklabels(eligible['sub'].tolist(), fontsize=8)
      max_log = float(log_mat.max()) if log_mat.size else 1.0
      for r_idx in range(mat.shape[0]):
        for c_idx in range(mat.shape[1]):
          val = int(mat[r_idx, c_idx])
          color = 'white' if log_mat[r_idx, c_idx] > max_log * 0.58 else 'black'
          ax.text(
              c_idx,
              r_idx,
              str(val),
              ha='center',
              va='center',
              fontsize=7,
              color=color,
          )
      fig.colorbar(im, ax=ax, shrink=0.65, label='log(1 + posts)')
      ax.set_title('Multi-Year Retention Heatmap (Top 30 Active Subreddits)')
  else:
    ax.set_title('Multi-Year Retention Heatmap (No Data)')
  fig.tight_layout()
  fig.savefig(out_path, dpi=150)
  plt.close(fig)


def generate_plots(
    history_df: pd.DataFrame,
    yt_xr_df: pd.DataFrame,
    plots_dir: Path,
    metrics_df: pd.DataFrame | None = None,
) -> list[str]:
  """Generates all 7 PNG analytics charts into `plots_dir`.

  Args:
    history_df: Canonical scrape history DataFrame.
    yt_xr_df: Parsed YTMusic `xr *` playlists DataFrame.
    plots_dir: Output directory for PNG images.
    metrics_df: Optional wide summary DataFrame for the retention heatmap.

  Returns:
    List of generated PNG filenames (basenames).
  """
  plots_dir.mkdir(parents=True, exist_ok=True)
  summary_df = (
      metrics_df
      if metrics_df is not None
      else build_yearly_metrics(history_df, yt_xr_df)
  )

  _plot_yearly_volume(history_df, plots_dir / 'yearly_scrape_volume.png')
  _plot_top_subreddits(history_df, plots_dir / 'top_subreddits_latest.png')
  _plot_match_pass_rate(history_df, plots_dir / 'match_pass_rate_latest.png')
  _plot_playlist_buckets(yt_xr_df, plots_dir / 'ytmusic_xr_playlist_sizes.png')
  _plot_cluster_breakdown(history_df, plots_dir / 'cluster_breakdown.png')
  _plot_pass_rate_scatter(
      history_df, plots_dir / 'pass_rate_vs_volume_scatter.png'
  )
  _plot_retention_heatmap(
      history_df, summary_df, plots_dir / 'subreddit_retention_heatmap.png'
  )

  return [
      'yearly_scrape_volume.png',
      'top_subreddits_latest.png',
      'match_pass_rate_latest.png',
      'ytmusic_xr_playlist_sizes.png',
      'cluster_breakdown.png',
      'pass_rate_vs_volume_scatter.png',
      'subreddit_retention_heatmap.png',
  ]


def _md_table(rows: list[list[Any]], headers: list[str]) -> str:
  """Renders a GitHub-flavored Markdown table."""
  lines = [
      '| ' + ' | '.join(headers) + ' |',
      '| ' + ' | '.join(['---'] * len(headers)) + ' |',
  ]
  for row in rows:
    lines.append('| ' + ' | '.join(str(cell) for cell in row) + ' |')
  return '\n'.join(lines)


def write_markdown_report(
    history_df: pd.DataFrame,
    metrics_df: pd.DataFrame,
    yt_xr_df: pd.DataFrame,
    report_path: Path,
) -> None:
  """Writes the consolidated Markdown analytics report.

  Args:
    history_df: Canonical scrape history DataFrame.
    metrics_df: Wide per-subreddit metrics summary DataFrame.
    yt_xr_df: Parsed YTMusic `xr *` playlists DataFrame.
    report_path: Destination Markdown file path.
  """
  report_path.parent.mkdir(parents=True, exist_ok=True)
  years = sorted(history_df['year'].dropna().astype(int).unique().tolist())
  latest_year = max(years) if years else 0
  graded_years = sorted(
      history_df.loc[history_df['posts_matched'] > 0, 'year']
      .dropna()
      .astype(int)
      .unique()
      .tolist()
  )
  latest_graded = max(graded_years) if graded_years else 0

  active_count = len(subreddit_config.get_active_subreddits())
  purgatory_count = len(subreddit_config.PURGATORY_SUBS)
  graveyard_count = len(subreddit_config.GRAVEYARD)
  banned_count = len(subreddit_config.BANNED_SUBS)
  allowlist_count = len(subreddit_config.ALBUMS_ALLOWLIST)
  total_hist_rows = len(history_df)
  xr_count = len(yt_xr_df)
  small_xr_count = (
      int(
          (
              yt_xr_df['track_count'] < subreddit_config.MIN_TRACKS_FOR_NEW_PLAYLIST
          ).sum()
      )
      if not yt_xr_df.empty
      else 0
  )

  sections: list[str] = [
      '> **Navigation**: [README](../README.md) | [TODO](../TODO.md) | '
      '[Historical Report](historical_scrape_report.md)',
      '',
      '# Reddit Scraper Historical Report',
      '',
      'Consolidated from `reports/data/scrape_history.tsv` and current '
      'YouTube Music playlists.',
      '',
      '## KPI Summary',
      '',
      _md_table(
          [
              ['Active targets (2026 config)', active_count],
              ['Purgatory watchlist', purgatory_count],
              ['Graveyard (dated archive)', graveyard_count],
              ['Banned list', banned_count],
              ['Albums allowlist', allowlist_count],
              ['`scrape_history.tsv` rows', total_hist_rows],
              ['Latest scrape year', latest_year or 'N/A'],
              ['Latest graded year', latest_graded or 'N/A'],
              ['Current YTMusic `xr *` playlists', xr_count],
              [
                  f'Small `xr *` playlists (< '
                  f'{subreddit_config.MIN_TRACKS_FOR_NEW_PLAYLIST} tracks)',
                  small_xr_count,
              ],
          ],
          ['Metric', 'Value'],
      ),
      '',
      '## Yearly Scrape Volume',
      '',
      '![Yearly Scrape Volume](plots/yearly_scrape_volume.png)',
      '',
  ]

  if not history_df.empty:
    yearly_rows: list[list[Any]] = []
    for year, grp in history_df.groupby('year'):
      label = '2020 (uploaded)' if int(year) == 2020 else str(int(year))
      matched = int(grp['posts_matched'].sum())
      passed = int(grp['posts_passed'].sum())
      prate = f'{(passed / matched) * 100:.1f}%' if matched else '—'
      yearly_rows.append([
          label,
          int((grp['posts_scraped'] > 0).sum()),
          f"{int(grp['posts_scraped'].sum()):,}",
          f'{matched:,}' if matched else '—',
          f'{passed:,}' if passed else '—',
          prate,
          int(grp['albums_passed'].sum()) if matched else '—',
      ])
    sections.append(
        _md_table(
            yearly_rows,
            [
                'Year',
                'Subs w/ Posts',
                'Total Posts',
                'Matched',
                'Passed',
                'Pass Rate',
                'Albums Passed',
            ],
        )
    )
    sections.append('')

  sections.extend([
      '## Cluster Breakdown',
      '',
      '![Cluster Breakdown](plots/cluster_breakdown.png)',
      '',
      f'## Top 20 Subreddits ({latest_year})',
      '',
      '![Top Subreddits](plots/top_subreddits_latest.png)',
      '',
  ])
  if latest_year and not metrics_df.empty:
    top20 = metrics_df.head(20)
    top_rows = [
        [
            r['sub'],
            r['status'],
            int(r['latest_scraped']),
            f"{float(r['latest_pass_rate']) * 100:.1f}%"
            if int(r['latest_matched']) > 0
            else '—',
            r['merge_target'] or '—',
            int(r['target_yt_tracks']),
        ]
        for _, r in top20.iterrows()
    ]
    sections.append(
        _md_table(
            top_rows,
            [
                'Subreddit',
                'Status',
                'Scraped',
                'Pass Rate',
                'Merge Target',
                'Effective YT Tracks',
            ],
        )
    )
    sections.append('')

  sections.extend([
      f'## Match Quality ({latest_graded})',
      '',
      '![Match Pass Rate](plots/match_pass_rate_latest.png)',
      '',
      '![Match Pass Rate vs Volume](plots/pass_rate_vs_volume_scatter.png)',
      '',
      '## Multi-Year Retention',
      '',
      '![Retention Heatmap](plots/subreddit_retention_heatmap.png)',
      '',
      f'## Top Album-Producing Subreddits ({latest_graded})',
      '',
  ])
  if latest_graded and not metrics_df.empty:
    alb_df = (
        metrics_df[metrics_df['latest_albums_passed'] > 0]
        .sort_values(['latest_albums_passed', 'sub'], ascending=[False, True])
        .head(15)
    )
    if not alb_df.empty:
      thresh = subreddit_config.MIN_UNIQUE_ALBUMS_FOR_NEW_PLAYLIST
      alb_rows = [
          [
              r['sub'],
              int(r['latest_albums_passed']),
              'yes'
              if str(r['sub']).lower().replace('-', '_')
              in subreddit_config.ALBUMS_ALLOWLIST
              else 'no',
              'create/keep'
              if subreddit_config.should_create_albums_playlist(
                  str(r['sub']), int(r['latest_albums_passed'])
              )
              else f'merge (<{thresh})',
          ]
          for _, r in alb_df.iterrows()
      ]
      sections.append(
          _md_table(
              alb_rows,
              ['Subreddit', 'Albums Passed', 'Allowlisted', 'Action'],
          )
      )
      sections.append('')

  sections.extend([
      f'## Bottom 20 Active Subreddits ({latest_year})',
      '',
  ])
  if latest_year and not metrics_df.empty:
    bot20 = (
        metrics_df[metrics_df['status'].isin(['active', 'purgatory'])]
        .sort_values(['latest_scraped', 'total_scraped', 'sub'])
        .head(20)
    )
    bot_rows = [
        [
            r['sub'],
            r['status'],
            int(r['latest_scraped']),
            int(r['total_scraped']),
            r['merge_target'] or '—',
            int(r['target_yt_tracks']),
            r['recommendation'],
        ]
        for _, r in bot20.iterrows()
    ]
    sections.append(
        _md_table(
            bot_rows,
            [
                'Subreddit',
                'Status',
                f'{latest_year} Posts',
                'All-Time',
                'Merge Target',
                'Effective YT Tracks',
                'Recommendation',
            ],
        )
    )
    sections.append('')

  sections.extend(['## Purgatory Watchlist', ''])
  purg_rows: list[list[Any]] = []
  for sub, reason in subreddit_config.PURGATORY_SUBS.items():
    mrow = metrics_df[metrics_df['sub'].str.lower() == sub.lower()]
    if not mrow.empty:
      rec = mrow.iloc[0]
      scraped = int(rec['latest_scraped'])
      yt_tracks = int(rec['target_yt_tracks'])
    else:
      scraped, yt_tracks = 0, 0
    purg_rows.append([sub, scraped, yt_tracks, reason])
  sections.append(
      _md_table(
          purg_rows, ['Subreddit', 'Latest Posts',
                      'Effective YT Tracks', 'Note']
      )
  )
  sections.append('')

  sections.extend(['## Re-Added Subreddits Watch (2026)', ''])
  watch_rows: list[list[Any]] = []
  for sub in READDED_WATCHLIST:
    mrow = metrics_df[metrics_df['sub'].str.lower() == sub.lower()]
    if not mrow.empty:
      rec = mrow.iloc[0]
      watch_rows.append([
          sub,
          rec['status'],
          int(rec['total_scraped']),
          int(rec['yt_playlists']),
          int(rec['target_yt_tracks']),
      ])
    else:
      watch_rows.append([sub, 'active', 0, 0, 0])
  sections.append(
      _md_table(
          watch_rows,
          ['Subreddit', 'Status', 'Hist Posts', 'YT xr* Lists', 'Effective Tracks'],
      )
  )
  sections.append('')

  sections.extend([
      '## YTMusic `xr *` Playlist Health',
      '',
      '![YTMusic xr* Playlist Sizes](plots/ytmusic_xr_playlist_sizes.png)',
      '',
  ])
  if not yt_xr_df.empty:
    kind_rows = [
        [
            kind,
            int(len(grp)),
            int(grp['track_count'].sum()),
            int(grp['track_count'].median()),
            int((grp['track_count'] < 10).sum()),
        ]
        for kind, grp in yt_xr_df.groupby('kind')
    ]
    sections.append(
        _md_table(
            kind_rows,
            ['Type', 'Playlists', 'Total Tracks', 'Median Tracks', '< 10 Tracks'],
        )
    )
    sections.append('')

  sections.extend([
      '## Anomalies, Audit Notes',
      '',
      '- **Zero-post staple subreddits in 2025**: 16 major subreddits '
      '(including `Rock`, `indie`, `indieheads`, `blues`, `futurebass`, '
      '`90shiphop`, `jazz`, `ClassicRock`, `shoegaze`) had no TSV saved in '
      '`legacy/2025/logs/`. Likely caused by the media-link filter shift or '
      'caching; `scrape_run_stats_2026.tsv` will confirm status directly in the '
      '2026 run.',
      '- **Recovered unlisted 2025 subreddits**: Five active 2025 subreddits '
      'were missing from the old PowerShell script and restored to '
      '`subreddit_config.py`: `complextro` (141 posts), `garagepunk` (88), '
      '`electroswing` (66), `neosoul` (38), and `motown` (11).',
      '- **Archive completeness check**: Scanned PC drives `D:\\D_Archive`, '
      '`D:\\B_Archive`, and `W:\\` on 2026-12-19; confirmed local `db/` plus '
      '`legacy/2019-2025` contain the complete historical archive.',
      '- **Archived subs in 2025 charts**: One graveyard entry appears under '
      '`Archived (Graveyard)` in 2025 plots: `HeavyMetal` (5 posts, 100% '
      'pass; merged to `xr metal radio`). `RunningMusic` (98 posts, 84.7% '
      'pass in 2025; 25 live YT/SC links in 2026) was revived on 2026-12-19.',
      '',
  ])

  report_path.write_text('\n'.join(sections) + '\n', encoding='utf-8')


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
  """Parses CLI arguments for the analytics report generator."""
  parser = argparse.ArgumentParser(
      description='Consolidate Reddit scraper history and generate reports.'
  )
  parser.add_argument(
      '--db_dir',
      default='db',
      type=str,
      help='Path to db/ directory (default: db).',
  )
  parser.add_argument(
      '--graded_dir',
      default='logs/ytmusic',
      type=str,
      help='Directory with year-specific Gemini-graded TSVs.',
  )
  parser.add_argument(
      '--yt_playlists_tsv',
      default='../ytmusic/playlists/_playlists.tsv',
      type=str,
      help='Path to YTMusic _playlists.tsv export.',
  )
  parser.add_argument(
      '--reports_dir',
      default='reports',
      type=str,
      help='Output reports directory (default: reports).',
  )
  return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
  """Runs history consolidation, metrics export, plotting, and reporting."""
  logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
  args = parse_args(argv)

  reports_dir = Path(args.reports_dir)
  data_dir = reports_dir / 'data'
  plots_dir = reports_dir / 'plots'
  data_dir.mkdir(parents=True, exist_ok=True)
  plots_dir.mkdir(parents=True, exist_ok=True)

  history_df = consolidate_history(
      db_dir=Path(args.db_dir),
      graded_dir=Path(args.graded_dir),
      reports_data_dir=data_dir,
  )
  history_path = data_dir / 'scrape_history.tsv'
  history_df.to_csv(history_path, sep='\t', index=False)
  LOGGER.info(
      'Wrote canonical history ledger: %s (%d rows)',
      history_path,
      len(history_df),
  )

  yt_tsv = Path(args.yt_playlists_tsv)
  yt_xr_df = load_ytmusic_xr_playlists(yt_tsv)
  all_pls_map = load_all_ytmusic_playlists(yt_tsv)
  metrics_df = build_yearly_metrics(history_df, yt_xr_df, all_pls_map)
  metrics_path = data_dir / 'subreddit_yearly_metrics.tsv'
  metrics_df.to_csv(metrics_path, sep='\t', index=False)
  LOGGER.info(
      'Wrote wide metrics summary: %s (%d rows)', metrics_path, len(metrics_df)
  )

  plots = generate_plots(history_df, yt_xr_df, plots_dir, metrics_df)
  LOGGER.info('Generated %d plots in %s: %s', len(plots), plots_dir, plots)

  report_path = reports_dir / 'historical_scrape_report.md'
  write_markdown_report(history_df, metrics_df, yt_xr_df, report_path)
  LOGGER.info('Wrote Markdown report: %s', report_path)
  return 0


if __name__ == '__main__':
  raise SystemExit(main())
