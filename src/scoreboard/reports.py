"""Markdown report cards and the PR scorecard comment."""
from __future__ import annotations

import numpy as np
import pandas as pd

from . import config


def _f(x, nd=2, suffix=""):
    return "—" if x is None or (isinstance(x, float) and not np.isfinite(x)) else f"{x:.{nd}f}{suffix}"


def _ci(point, lo, hi):
    if point is None or not np.isfinite(point):
        return "—"
    if lo is None or not np.isfinite(lo) or not np.isfinite(hi):
        return _f(point)
    return f"{point:.2f} [{lo:.2f}–{hi:.2f}]"


def _badge(row) -> str:
    if row.get("is_ensemble"):
        return "🤝 benchmark"
    return "✅ beats baseline" if row.get("beats_baseline") else "⚠️ below baseline"


def per_model_report(row: pd.Series, per_horizon: pd.DataFrame, series_tag: str) -> str:
    name = row["model_name"]
    lines = [f"# {name}", ""]
    lines.append(f"**Series:** {row['industry']} · {row['product_group']} / {row['region']}  ")
    lines.append(f"**Type:** {row['model_type']}  |  **Submitter:** {row.get('submitter', '—')}  |  "
                 f"**Rank:** {int(row['rank'])}  |  {_badge(row)}")
    lines.append("")
    lines.append("| Metric | Value |")
    lines.append("|---|---|")
    lines.append(f"| Window WAPE% (13-15mo) | {_ci(row.get('window_wape'), row.get('window_wape_lo'), row.get('window_wape_hi'))} |")
    lines.append(f"| Window skill vs naive | {_f(row.get('skill_window'), 1, '%')} |")
    lines.append(f"| OOS WAPE% | {_ci(row.get('oos_wape'), row.get('oos_wape_lo'), row.get('oos_wape_hi'))} |")
    lines.append(f"| OOS skill vs naive | {_f(row.get('skill_oos'), 1, '%')} |")
    lines.append(f"| OOS MASE | {_f(row.get('oos_mase'))} |")
    lines.append(f"| OOS bias% | {_f(row.get('oos_bias'))} |")
    lines.append(f"| Stability (WAPE std) | {_f(row.get('oos_wape_std'))} |")
    lines.append(f"| Win rate vs field | {_f(row.get('win_rate'), 0, '%')} |")
    if np.isfinite(row.get("oos_wql", np.nan)):
        lines.append(f"| OOS WQL% (intervals) | {_f(row.get('oos_wql'))} |")
        lines.append(f"| PI coverage% (nominal {_f(row.get('oos_pi_nominal'),0)}) | {_f(row.get('oos_pi_coverage'))} |")
    lines.append("")

    ph = per_horizon[per_horizon["submission_id"] == row["submission_id"]].sort_values("horizon")
    if not ph.empty:
        lines.append("## Accuracy by lead time")
        lines.append("")
        lines.append("| Horizon (mo) | " + " | ".join(str(int(h)) for h in ph["horizon"]) + " |")
        lines.append("|" + "---|" * (len(ph) + 1))
        lines.append("| WAPE% | " + " | ".join(f"{v:.1f}" for v in ph["wape"]) + " |")
        lines.append("")

    lines.append("## Plots")
    lines.append(f"- Accuracy vs lead time: `plots/{series_tag}__horizon_curves.png`")
    lines.append(f"- All-origins window: `plots/{series_tag}__window_all_origins.png`")
    lines.append("")
    return "\n".join(lines)


def _sig_marker(row) -> str:
    if not np.isfinite(row.get("p_vs_next", np.nan)):
        return ""
    return "✓" if row.get("sig_vs_next") else "≈"


def pr_scorecard(leaderboard: pd.DataFrame, changed_ids: list[str]) -> str:
    """Comment posted on a PR: where each changed model lands and why."""
    lines = ["<!-- forecast-scoreboard:scorecard -->", "## 🤖 Forecast Scoreboard — submission scorecard", ""]
    changed = leaderboard[leaderboard["submission_id"].isin(changed_ids)]
    changed = changed[~changed.get("is_ensemble", pd.Series(False, index=changed.index)).fillna(False)]
    if changed.empty:
        lines.append("_No scored model submissions detected in this PR's changes._")
        return "\n".join(lines)

    for _, row in changed.sort_values("rank").iterrows():
        series_grp = leaderboard[
            np.logical_and.reduce([leaderboard[k] == row[k] for k in config.SERIES_KEYS])
        ].sort_values("rank")
        n = len(series_grp)
        verdict = "🥇 **new leader**" if row["rank"] == 1 else f"ranks **#{int(row['rank'])} of {n}**"
        lines.append(f"### {row['model_name']} — {row['industry']} · {row['product_group']} / {row['region']}")
        lines.append("")
        lines.append(
            f"- {verdict} in its series  |  {_badge(row)}"
        )
        lines.append(
            f"- Window WAPE% **{_ci(row.get('window_wape'), row.get('window_wape_lo'), row.get('window_wape_hi'))}** "
            f"(skill vs naive {_f(row.get('skill_window'),1,'%')})"
        )
        lines.append(
            f"- OOS WAPE% {_ci(row.get('oos_wape'), row.get('oos_wape_lo'), row.get('oos_wape_hi'))} "
            f"·  win rate {_f(row.get('win_rate'),0,'%')}"
            + (f"  ·  intervals: WQL {_f(row.get('oos_wql'))}, coverage {_f(row.get('oos_pi_coverage'),0,'%')}"
               if np.isfinite(row.get("oos_wql", np.nan)) else "")
        )
        lines.append("")
        # Series leaderboard slice highlighting the changed model.
        lines.append("| Rank | Model | Submitter | Window WAPE% | OOS WAPE% | vs next |")
        lines.append("|---:|---|---|---:|---:|:--:|")
        for _, r in series_grp.head(6).iterrows():
            star = " ⭐" if r["submission_id"] == row["submission_id"] else ""
            lines.append(
                f"| {int(r['rank'])} | {r['model_name']}{star} | {r.get('submitter','—')} | "
                f"{_f(r.get('window_wape'))} | {_f(r.get('oos_wape'))} | {_sig_marker(r)} |"
            )
        lines.append("")
    lines.append("_✓ = significantly better than the next model (window WAPE, bootstrap); ≈ = statistical tie._")
    return "\n".join(lines)
