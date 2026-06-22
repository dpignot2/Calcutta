"""Competition + statistics enrichment layered on top of the base metrics.

Adds, per model: team / is_ensemble, skill scores vs the seasonal-naive
baseline, a baseline-gate flag, pairwise win-rate, and bootstrap confidence
intervals; and, per series, an adjacent-rank significance ladder.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from . import config
from .baseline import SeasonalNaiveBaseline, skill_score
from .io import Submission
from .significance import bootstrap_wape_ci, bootstrap_wape_diff, per_origin_components


def win_rates(components: pd.DataFrame) -> pd.DataFrame:
    """Average pairwise win-rate (%) per model: fraction of opponents beaten,
    averaged over origins (a Borda-style robustness measure)."""
    if components.empty:
        return pd.DataFrame(columns=["submission_id", *config.SERIES_KEYS, "win_rate"])
    c = components.copy()
    c["wape"] = c["oos_abs_err"] / c["oos_abs_actual"].replace(0, np.nan)
    rows = []
    for origin_keys, go in c.groupby([*config.SERIES_KEYS, "origin"]):
        n = len(go)
        if n < 2:
            continue
        rk = go["wape"].rank(method="average")  # 1 = best (lowest WAPE)
        frac = (n - rk) / (n - 1)               # 1.0 = beat everyone
        for sid, f in zip(go["submission_id"], frac):
            rows.append({"submission_id": sid,
                         **dict(zip(config.SERIES_KEYS, origin_keys[:-1])),
                         "frac": float(f)})
    if not rows:
        return pd.DataFrame(columns=["submission_id", *config.SERIES_KEYS, "win_rate"])
    d = pd.DataFrame(rows)
    out = d.groupby(["submission_id", *config.SERIES_KEYS], as_index=False)["frac"].mean()
    out["win_rate"] = out["frac"] * 100.0
    return out.drop(columns="frac")


def bootstrap_cis(components: pd.DataFrame) -> pd.DataFrame:
    """Per-model bootstrap CIs for window and OOS WAPE (resampling origins)."""
    rows = []
    for sid, g in components.groupby("submission_id"):
        _, ow_lo, ow_hi = bootstrap_wape_ci(g["oos_abs_err"], g["oos_abs_actual"])
        _, ww_lo, ww_hi = bootstrap_wape_ci(g["win_abs_err"], g["win_asum"])
        rows.append({"submission_id": sid,
                     "oos_wape_lo": ow_lo, "oos_wape_hi": ow_hi,
                     "window_wape_lo": ww_lo, "window_wape_hi": ww_hi})
    return pd.DataFrame(rows)


def enrich_metrics(
    model_metrics: pd.DataFrame,
    submissions: list[Submission],
    actuals: pd.DataFrame,
    eval_df: pd.DataFrame,
    window_df: pd.DataFrame,
) -> tuple[pd.DataFrame, pd.DataFrame, SeasonalNaiveBaseline]:
    """Return (enriched_metrics, per_origin_components, baseline)."""
    if model_metrics.empty:
        return model_metrics, pd.DataFrame(), SeasonalNaiveBaseline(actuals, eval_df)

    baseline = SeasonalNaiveBaseline(actuals, eval_df)
    components = per_origin_components(eval_df, window_df)
    meta = {s.submission_id: s for s in submissions}

    mm = model_metrics.copy()
    mm["submitter"] = mm["submission_id"].map(
        lambda x: meta[x].submitter if x in meta else config.DEFAULT_SUBMITTER)
    mm["is_ensemble"] = mm["submission_id"].map(lambda x: meta[x].is_ensemble if x in meta else False)

    origins_by_sub = (
        components.groupby("submission_id")["origin"].agg(lambda s: sorted(pd.unique(s)))
        if not components.empty else pd.Series(dtype=object)
    )

    sk_w, sk_o, beats = [], [], []
    for _, r in mm.iterrows():
        key = (r["industry"], r["product_group"], r["region"])
        origins = origins_by_sub.get(r["submission_id"], [])
        ref_w = baseline.window_wape(key, origins)
        ref_o = baseline.oos_wape(key, origins)
        s_w = skill_score(r["window_wape"], ref_w)
        s_o = skill_score(r["oos_wape"], ref_o)
        sk_w.append(s_w)
        sk_o.append(s_o)
        beats.append(bool(np.isfinite(s_o) and s_o > 0))
    mm["skill_window"] = sk_w
    mm["skill_oos"] = sk_o
    mm["beats_baseline"] = beats

    if not components.empty:
        mm = mm.merge(win_rates(components), on=["submission_id", *config.SERIES_KEYS], how="left")
        mm = mm.merge(bootstrap_cis(components), on="submission_id", how="left")
    return mm, components, baseline


def add_significance(leaderboard: pd.DataFrame, components: pd.DataFrame) -> pd.DataFrame:
    """Mark whether each rank is significantly better than the next on window WAPE.

    Adds ``p_vs_next`` and ``sig_vs_next`` (True when the paired bootstrap CI of
    the window-WAPE gap to the next-ranked model excludes zero).
    """
    if leaderboard.empty or components.empty:
        leaderboard = leaderboard.copy()
        leaderboard["p_vs_next"] = np.nan
        leaderboard["sig_vs_next"] = False
        return leaderboard

    comp_by_sid = {sid: g for sid, g in components.groupby("submission_id")}
    out = []
    for _, grp in leaderboard.groupby(config.SERIES_KEYS):
        g = grp.sort_values("rank").reset_index(drop=True)
        p_vals, sig = [], []
        for i in range(len(g)):
            if i == len(g) - 1:
                p_vals.append(np.nan)
                sig.append(False)
                continue
            a = comp_by_sid.get(g.loc[i, "submission_id"])
            b = comp_by_sid.get(g.loc[i + 1, "submission_id"])
            if a is None or b is None:
                p_vals.append(np.nan)
                sig.append(False)
                continue
            res = bootstrap_wape_diff(a, b, "win_abs_err", "win_asum")
            p_vals.append(res["p_value"])
            sig.append(res["significant"])
        g["p_vs_next"] = p_vals
        g["sig_vs_next"] = sig
        out.append(g)
    return pd.concat(out, ignore_index=True)
