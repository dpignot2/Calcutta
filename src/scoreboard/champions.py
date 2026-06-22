"""Champion tracking (the competition's persistent state).

``champions.json`` records the current best qualifying model **per series**
(industry -> product group -> region) and is committed by CI so titles persist
across runs. On each run we detect new champions and announce them. There is no
cross-series aggregation: winning is per product group / region only.
"""
from __future__ import annotations

import datetime as _dt
import json
from pathlib import Path

import pandas as pd

from . import config


def _today() -> str:
    return _dt.date.today().isoformat()


def load_champions(path: Path = config.CHAMPIONS_PATH) -> dict:
    if Path(path).exists():
        return json.loads(Path(path).read_text())
    return {}


def save_champions(data: dict, path: Path = config.CHAMPIONS_PATH) -> None:
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(json.dumps(data, indent=2, sort_keys=True))


def _series_label(row) -> str:
    return " · ".join(str(row[k]) for k in config.SERIES_KEYS)


def _eligible(leaderboard: pd.DataFrame) -> pd.DataFrame:
    """Real (non-ensemble) models that clear the baseline gate."""
    df = leaderboard
    if "is_ensemble" in df.columns:
        df = df[~df["is_ensemble"].fillna(False)]
    if "beats_baseline" in df.columns:
        df = df[df["beats_baseline"].fillna(False)]
    return df


def update_champions(
    leaderboard: pd.DataFrame, path: Path = config.CHAMPIONS_PATH, run_id: str | None = None
) -> tuple[dict, list[dict]]:
    """Update champion history; return (data, changes).

    A change is recorded when a series has no champion yet or a different model
    takes #1. ``run_id`` (commit sha / date) stamps when the title was won.
    """
    run_id = run_id or _today()
    data = load_champions(path)
    changes: list[dict] = []

    elig = _eligible(leaderboard)
    for keys, grp in elig.groupby(config.SERIES_KEYS):
        top = grp.sort_values("rank").head(1)
        if top.empty:
            continue
        row = top.iloc[0]
        series_id = " | ".join(str(k) for k in keys)
        new_champ = {
            "submission_id": row["submission_id"],
            "model_name": row["model_name"],
            "submitter": row.get("submitter", config.DEFAULT_SUBMITTER),
            "composite_score": float(row["composite_score"]),
            "window_wape": float(row.get("window_wape", float("nan"))),
            "since": run_id,
        }
        prev = data.get(series_id)
        if prev is None or prev.get("submission_id") != new_champ["submission_id"]:
            changes.append({
                "series": _series_label(row),
                "new": new_champ,
                "previous": prev,
            })
            new_champ["previous_submission_id"] = (prev or {}).get("submission_id")
            data[series_id] = new_champ
        else:
            # Same champion; keep its original "since", refresh current scores.
            new_champ["since"] = prev.get("since", run_id)
            new_champ["previous_submission_id"] = prev.get("previous_submission_id")
            data[series_id] = new_champ
    return data, changes


def champions_markdown(data: dict, changes: list[dict]) -> str:
    """Per-series champions board: who currently holds each product group / region."""
    lines = ["# Champions — by product group / region", ""]
    if changes:
        lines.append("## 🏆 New champions this run")
        lines.append("")
        for c in changes:
            new, prev = c["new"], c["previous"]
            who = f"{new['model_name']} ({new['submitter']})"
            if prev:
                lines.append(
                    f"- **{c['series']}**: {who} unseats {prev.get('model_name', '?')} "
                    f"(window WAPE {new['window_wape']:.2f}%)."
                )
            else:
                lines.append(
                    f"- **{c['series']}**: {who} is the first champion "
                    f"(window WAPE {new['window_wape']:.2f}%)."
                )
        lines.append("")

    lines.append("## Current champions")
    lines.append("")
    lines.append("| Series | Champion | Submitter | Window WAPE% | Holding since |")
    lines.append("|---|---|---|---:|---|")
    for series_id, champ in sorted(data.items()):
        series_label = series_id.replace(" | ", " · ")
        lines.append(
            f"| {series_label} | {champ['model_name']} | {champ.get('submitter', '—')} | "
            f"{champ.get('window_wape', float('nan')):.2f} | {champ.get('since', '?')} |"
        )
    lines.append("")
    return "\n".join(lines)
