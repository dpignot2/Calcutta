"""Submission validation: schema, sanity, and leakage checks.

Run as a required CI gate. ERRORs block scoring (a malformed or leaking
submission); WARNINGs are surfaced but allowed. Returns structured issues so the
same logic powers both the CLI gate and the PR scorecard.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

from . import config, metrics
from .io import Submission, quantile_columns


@dataclass
class Issue:
    submission_id: str
    level: str   # "ERROR" | "WARNING"
    code: str
    message: str


def _series_set(actuals: pd.DataFrame) -> set[tuple]:
    return set(map(tuple, actuals[config.SERIES_KEYS].drop_duplicates().to_numpy()))


def validate_submission(sub: Submission, actuals: pd.DataFrame,
                        known_series: set[tuple]) -> list[Issue]:
    sid = sub.submission_id
    issues: list[Issue] = []
    fc = sub.forecasts

    def err(code, msg):
        issues.append(Issue(sid, "ERROR", code, msg))

    def warn(code, msg):
        issues.append(Issue(sid, "WARNING", code, msg))

    # --- series exists in ground truth
    key = (sub.industry, sub.product_group, sub.region)
    if key not in known_series:
        err("unknown_series",
            f"series {key} is not in the ground truth (check industry/product_group/region).")

    # --- NaNs / duplicates
    if fc["forecast"].isna().any():
        err("nan_forecast", "forecast column contains missing values.")
    dup = fc.duplicated(subset=["origin", "date", "sample"]).sum()
    if dup:
        err("duplicate_rows", f"{dup} duplicate (origin, date, sample) rows.")

    # --- sample/date consistency
    bad_in = ((fc["sample"] == "in") & (fc["date"] > fc["origin"])).sum()
    bad_out = ((fc["sample"] == "out") & (fc["date"] <= fc["origin"])).sum()
    if bad_in:
        err("insample_future", f"{bad_in} in-sample rows have date > origin.")
    if bad_out:
        err("outsample_past", f"{bad_out} out-of-sample rows have date <= origin.")

    # --- window coverage: must forecast far enough to score the 13-15mo window
    out = fc[fc["sample"] == "out"]
    if out.empty:
        err("no_oos", "no out-of-sample rows; nothing to score.")
    elif out["horizon"].max() < config.WINDOW_END_MONTH:
        err("window_unreachable",
            f"max horizon {int(out['horizon'].max())} < {config.WINDOW_END_MONTH}; "
            "the 13-15 month window cannot be scored.")

    # --- enough origins for stability
    n_orig = out["origin"].nunique() if not out.empty else 0
    if 0 < n_orig < config.MIN_ORIGINS_FOR_STABILITY:
        warn("few_origins",
             f"only {n_orig} origin(s); stability across origins cannot be measured.")

    # --- quantiles must be monotonic non-decreasing across levels
    qcols = quantile_columns(fc.columns)
    if qcols:
        ordered = [c for c, _ in sorted(qcols.items(), key=lambda kv: kv[1])]
        present = out[ordered].dropna()
        if not present.empty:
            arr = present.to_numpy()
            crossings = int((np.diff(arr, axis=1) < -1e-9).any(axis=1).sum())
            if crossings:
                err("quantile_crossing",
                    f"{crossings} rows have non-monotonic quantiles (e.g. q10 > q50).")

    # --- leakage heuristics (need actuals)
    e = fc.merge(actuals, on=[*config.SERIES_KEYS, "date"], how="left")
    ins = e[e["sample"] == "in"].dropna(subset=["actual"])
    oos = e[e["sample"] == "out"].dropna(subset=["actual"])
    if not ins.empty:
        ins_wape = metrics.wape(ins["actual"], ins["forecast"])
        if ins_wape is not None and ins_wape < 0.1:
            warn("perfect_insample",
                 f"in-sample WAPE {ins_wape:.3f}% is suspiciously perfect (possible target leakage).")
        if not oos.empty:
            oos_wape = metrics.wape(oos["actual"], oos["forecast"])
            if oos_wape is not None and ins_wape is not None and oos_wape < 0.5 * ins_wape:
                warn("oos_beats_insample",
                     f"out-of-sample WAPE ({oos_wape:.2f}%) far below in-sample "
                     f"({ins_wape:.2f}%); check for look-ahead leakage.")
    return issues


def validate_all(submissions: list[Submission], actuals: pd.DataFrame) -> list[Issue]:
    known = _series_set(actuals)
    issues: list[Issue] = []
    for sub in submissions:
        if sub.is_ensemble:
            continue
        issues.extend(validate_submission(sub, actuals, known))
    return issues


def has_errors(issues: list[Issue]) -> bool:
    return any(i.level == "ERROR" for i in issues)


def report_markdown(issues: list[Issue]) -> str:
    errors = [i for i in issues if i.level == "ERROR"]
    warnings = [i for i in issues if i.level == "WARNING"]
    lines = ["# Submission validation report", ""]
    lines.append(f"**{len(errors)} error(s), {len(warnings)} warning(s).**")
    lines.append("")
    if not issues:
        lines.append("✅ All submissions passed validation.")
        return "\n".join(lines)
    for level, group in (("ERROR", errors), ("WARNING", warnings)):
        if not group:
            continue
        icon = "❌" if level == "ERROR" else "⚠️"
        lines.append(f"## {icon} {level}s")
        lines.append("")
        lines.append("| Submission | Code | Message |")
        lines.append("|---|---|---|")
        for i in group:
            lines.append(f"| `{i.submission_id}` | {i.code} | {i.message} |")
        lines.append("")
    return "\n".join(lines)
