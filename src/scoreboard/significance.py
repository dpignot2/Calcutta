"""Statistical rigor: bootstrap confidence intervals and significance tests.

With only a handful of forecast origins, point metrics are noisy. These tools
quantify that noise so the leaderboard can show whether rank i is *significantly*
better than rank i+1 or whether the gap is within sampling error (a "tie").

  * per_origin_components -> the additive pieces of pooled WAPE, per (model, origin)
  * bootstrap_wape_ci     -> CI for a model's pooled WAPE (resampling origins)
  * bootstrap_wape_diff   -> paired CI + p-value for the gap between two models
  * diebold_mariano       -> classic DM test on per-origin loss differentials
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from . import config


def per_origin_components(eval_df: pd.DataFrame, window_df: pd.DataFrame) -> pd.DataFrame:
    """Per (submission, series, origin) additive WAPE pieces.

    Columns: submission_id, <series keys>, origin,
             oos_abs_err, oos_abs_actual, win_abs_err, win_asum.
    Pooling over any subset of origins is then just a ratio of sums.
    """
    if eval_df.empty:
        return pd.DataFrame()
    oos = eval_df[
        (eval_df["sample"] == "out") & (eval_df["horizon"] <= config.MAX_OOS_HORIZON)
    ].dropna(subset=["actual"]).copy()
    oos["abs_err"] = (oos["forecast"] - oos["actual"]).abs()
    oos["abs_act"] = oos["actual"].abs()
    base = (
        oos.groupby(["submission_id", *config.SERIES_KEYS, "origin"], as_index=False)
        .agg(oos_abs_err=("abs_err", "sum"), oos_abs_actual=("abs_act", "sum"))
    )
    win = window_df.copy()
    win["win_abs_err"] = (win["forecast_sum"] - win["actual_sum"]).abs()
    win = win.rename(columns={"actual_sum": "win_asum"})[
        ["submission_id", *config.SERIES_KEYS, "origin", "win_abs_err", "win_asum"]
    ]
    return base.merge(win, on=["submission_id", *config.SERIES_KEYS, "origin"], how="left")


def _rng(seed: int | None) -> np.random.Generator:
    return np.random.default_rng(config.RANDOM_SEED if seed is None else seed)


def bootstrap_wape_ci(
    abs_err: np.ndarray, denom: np.ndarray,
    iters: int = None, alpha: float = None, seed: int | None = None,
) -> tuple[float, float, float]:
    """Point estimate and (1-alpha) CI for pooled WAPE%, resampling origins."""
    abs_err = np.asarray(abs_err, float)
    denom = np.asarray(denom, float)
    mask = ~(np.isnan(abs_err) | np.isnan(denom))
    abs_err, denom = abs_err[mask], denom[mask]
    n = abs_err.size
    if n == 0 or denom.sum() == 0:
        return (np.nan, np.nan, np.nan)
    point = abs_err.sum() / denom.sum() * 100.0
    if n < 2:
        return (point, np.nan, np.nan)
    iters = iters or config.BOOTSTRAP_ITERS
    alpha = config.BOOTSTRAP_ALPHA if alpha is None else alpha
    rng = _rng(seed)
    idx = rng.integers(0, n, size=(iters, n))
    num = abs_err[idx].sum(axis=1)
    den = denom[idx].sum(axis=1)
    stat = np.where(den != 0, num / den * 100.0, np.nan)
    lo, hi = np.nanpercentile(stat, [100 * alpha / 2, 100 * (1 - alpha / 2)])
    return (float(point), float(lo), float(hi))


def bootstrap_wape_diff(
    comp_a: pd.DataFrame, comp_b: pd.DataFrame, err_col: str, den_col: str,
    iters: int = None, alpha: float = None, seed: int | None = None,
) -> dict:
    """Paired bootstrap of (WAPE_a - WAPE_b) over shared origins.

    Returns {diff, lo, hi, p_value, significant}. ``diff`` < 0 means A is better.
    Significant when the (1-alpha) CI excludes zero.
    """
    a = comp_a[["origin", err_col, den_col]].rename(columns={err_col: "ea", den_col: "da"})
    b = comp_b[["origin", err_col, den_col]].rename(columns={err_col: "eb", den_col: "db"})
    m = a.merge(b, on="origin", how="inner").dropna()
    n = len(m)
    if n == 0 or m["da"].sum() == 0 or m["db"].sum() == 0:
        return {"diff": np.nan, "lo": np.nan, "hi": np.nan, "p_value": np.nan, "significant": False}
    wa = m["ea"].sum() / m["da"].sum() * 100.0
    wb = m["eb"].sum() / m["db"].sum() * 100.0
    point = wa - wb
    if n < 2:
        return {"diff": float(point), "lo": np.nan, "hi": np.nan, "p_value": np.nan, "significant": False}
    iters = iters or config.BOOTSTRAP_ITERS
    alpha = config.SIGNIFICANCE_ALPHA if alpha is None else alpha
    rng = _rng(seed)
    ea, da, eb, db = (m["ea"].to_numpy(), m["da"].to_numpy(),
                      m["eb"].to_numpy(), m["db"].to_numpy())
    idx = rng.integers(0, n, size=(iters, n))
    wa_bs = ea[idx].sum(1) / da[idx].sum(1) * 100.0
    wb_bs = eb[idx].sum(1) / db[idx].sum(1) * 100.0
    diffs = wa_bs - wb_bs
    lo, hi = np.nanpercentile(diffs, [100 * alpha / 2, 100 * (1 - alpha / 2)])
    # Two-sided bootstrap p-value for H0: diff == 0.
    p = 2.0 * min((diffs >= 0).mean(), (diffs <= 0).mean())
    p = float(min(1.0, p))
    return {"diff": float(point), "lo": float(lo), "hi": float(hi),
            "p_value": p, "significant": bool(lo > 0 or hi < 0)}


def diebold_mariano(loss_a, loss_b) -> tuple[float, float]:
    """Diebold-Mariano test on paired per-origin loss differentials.

    Returns (DM statistic, two-sided p-value) with the Harvey-Leybourne-Newbold
    small-sample correction (h=1) and a Student-t p-value (n-1 df), which is the
    appropriate reference distribution for the small samples of origins here.
    A negative statistic means loss_a < loss_b (A is better).
    """
    from scipy.stats import t as student_t

    d = np.asarray(loss_a, float) - np.asarray(loss_b, float)
    d = d[~np.isnan(d)]
    n = d.size
    if n < 2 or d.var(ddof=1) == 0:
        return (np.nan, np.nan)
    dm = d.mean() / np.sqrt(d.var(ddof=1) / n)
    dm *= np.sqrt((n + 1) / n)  # HLN correction for h=1
    p = 2.0 * (1.0 - student_t.cdf(abs(dm), df=n - 1))
    return (float(dm), float(p))
