"""Turn submissions + ground truth into per-model metrics and leaderboards."""
from __future__ import annotations

import numpy as np
import pandas as pd

from . import config, metrics
from .io import Submission, quantile_columns


def _quantile_metrics(oos: pd.DataFrame) -> dict:
    """Probabilistic metrics for one model's out-of-sample rows.

    Returns weighted quantile loss (WQL%, normalised by mean demand so it is
    comparable across series), plus the empirical coverage of the widest
    submitted interval and that interval's nominal level. NaNs when the model
    submitted no quantile columns.
    """
    qcols = {c: t for c, t in quantile_columns(oos.columns).items() if oos[c].notna().any()}
    if not qcols:
        return {"oos_wql": np.nan, "oos_pi_coverage": np.nan, "oos_pi_nominal": np.nan}

    pin = []
    for col, tau in qcols.items():
        rows = oos.dropna(subset=[col, "actual"])
        pin.append(metrics.pinball_loss(rows["actual"], rows[col], tau))
    mean_demand = oos["actual"].mean()
    wql = float(np.mean(pin) / mean_demand * 100.0) if mean_demand else np.nan

    # Coverage of the widest interval (lowest vs highest submitted quantile).
    lo_col = min(qcols, key=qcols.get)
    hi_col = max(qcols, key=qcols.get)
    nominal = (qcols[hi_col] - qcols[lo_col]) * 100.0
    coverage = (
        metrics.interval_coverage(oos["actual"], oos[lo_col], oos[hi_col])
        if lo_col != hi_col else np.nan
    )
    return {"oos_wql": wql, "oos_pi_coverage": coverage, "oos_pi_nominal": nominal}


def build_eval_frame(
    submissions: list[Submission], actuals: pd.DataFrame
) -> pd.DataFrame:
    """Long, tidy frame of every (model, origin, date) prediction joined to truth.

    Columns: submission_id, model_name, model_type, product_group, region,
             origin, date, horizon, sample, forecast, actual, error, abs_error.
    """
    if not submissions:
        return pd.DataFrame()
    pred = pd.concat([s.forecasts for s in submissions], ignore_index=True)
    merged = pred.merge(
        actuals, on=["product_group", "region", "date"], how="left", validate="m:1"
    )
    merged["error"] = merged["forecast"] - merged["actual"]
    merged["abs_error"] = merged["error"].abs()
    return merged


def _scales(actuals: pd.DataFrame) -> dict[tuple[str, str], tuple[float, float]]:
    """Seasonal-naive MAE / RMSE scales per (product_group, region) for MASE/RMSSE."""
    out: dict[tuple[str, str], tuple[float, float]] = {}
    for (pg, region), grp in actuals.groupby(["product_group", "region"]):
        s = grp.sort_values("date")["actual"]
        out[(pg, region)] = (
            metrics.seasonal_naive_scale(s, config.SEASON_LENGTH),
            metrics.seasonal_naive_scale_sq(s, config.SEASON_LENGTH),
        )
    return out


def window_demand(eval_df: pd.DataFrame) -> pd.DataFrame:
    """Per (model, origin) cumulative demand over the 13-15 month window.

    Returns columns: submission_id, product_group, region, origin,
                     forecast_sum, actual_sum, window_ape (%).
    """
    win = eval_df[
        (eval_df["sample"] == "out")
        & (eval_df["horizon"] >= config.WINDOW_START_MONTH)
        & (eval_df["horizon"] <= config.WINDOW_END_MONTH)
    ]
    # Only count origins where the full window is observable in the ground truth.
    win = win.dropna(subset=["actual"])
    n_expected = config.WINDOW_END_MONTH - config.WINDOW_START_MONTH + 1
    agg = (
        win.groupby(
            ["submission_id", "product_group", "region", "origin"], as_index=False
        )
        .agg(
            forecast_sum=("forecast", "sum"),
            actual_sum=("actual", "sum"),
            n_months=("horizon", "nunique"),
        )
    )
    agg = agg[agg["n_months"] == n_expected].copy()
    agg["window_ape"] = (
        (agg["forecast_sum"] - agg["actual_sum"]).abs()
        / agg["actual_sum"].replace(0, np.nan)
        * 100.0
    )
    return agg


def _oos_per_origin(eval_df: pd.DataFrame) -> pd.DataFrame:
    """Out-of-sample WAPE per (model, origin) -> basis for the stability pillar."""
    oos = eval_df[
        (eval_df["sample"] == "out")
        & (eval_df["horizon"] <= config.MAX_OOS_HORIZON)
    ].dropna(subset=["actual"])
    rows = []
    for (sid, origin), g in oos.groupby(["submission_id", "origin"]):
        rows.append(
            {"submission_id": sid, "origin": origin, "oos_wape": metrics.wape(g["actual"], g["forecast"])}
        )
    return pd.DataFrame(rows)


def compute_model_metrics(
    submissions: list[Submission], actuals: pd.DataFrame
) -> pd.DataFrame:
    """One row per submission with all headline metrics (not yet ranked)."""
    eval_df = build_eval_frame(submissions, actuals)
    if eval_df.empty:
        return pd.DataFrame()

    scales = _scales(actuals)
    window = window_demand(eval_df)
    oos_origin = _oos_per_origin(eval_df)

    rows = []
    for sub in submissions:
        sid = sub.submission_id
        key = (sub.product_group, sub.region)
        scale, scale_sq = scales.get(key, (np.nan, np.nan))

        e = eval_df[eval_df["submission_id"] == sid]
        oos = e[(e["sample"] == "out") & (e["horizon"] <= config.MAX_OOS_HORIZON)].dropna(subset=["actual"])
        ins = e[e["sample"] == "in"].dropna(subset=["actual"])

        w = window[window["submission_id"] == sid]
        # Window WAPE: pooled across origins (sum of abs window errors / sum of actual).
        window_wape = (
            (w["forecast_sum"] - w["actual_sum"]).abs().sum()
            / w["actual_sum"].sum() * 100.0
            if not w.empty and w["actual_sum"].sum() != 0
            else np.nan
        )

        oo = oos_origin[oos_origin["submission_id"] == sid]["oos_wape"]

        rows.append(
            {
                "submission_id": sid,
                "model_name": sub.model_name,
                "model_type": sub.model_type,
                "product_group": sub.product_group,
                "region": sub.region,
                "features_used": ", ".join(sub.features_used),
                "n_origins": e.loc[e["sample"] == "out", "origin"].nunique(),
                # --- Special metric: 13-15 month cumulative product-group demand
                "window_wape": window_wape,
                "window_ape_median": w["window_ape"].median() if not w.empty else np.nan,
                "window_bias": (
                    (w["forecast_sum"].sum() - w["actual_sum"].sum()) / w["actual_sum"].sum() * 100.0
                    if not w.empty and w["actual_sum"].sum() != 0 else np.nan
                ),
                # --- Out-of-sample accuracy
                "oos_wape": metrics.wape(oos["actual"], oos["forecast"]),
                "oos_mape": metrics.mape(oos["actual"], oos["forecast"]),
                "oos_smape": metrics.smape(oos["actual"], oos["forecast"]),
                "oos_mase": metrics.mase(oos["actual"], oos["forecast"], scale),
                "oos_rmsse": metrics.rmsse(oos["actual"], oos["forecast"], scale_sq),
                "oos_bias": metrics.bias(oos["actual"], oos["forecast"]),
                # --- Stability across origins (lower = more consistent)
                "oos_wape_std": float(oo.std()) if len(oo) > 1 else np.nan,
                # --- Probabilistic (only populated if quantile columns submitted)
                **_quantile_metrics(oos),
                # --- In-sample fit
                "insample_wape": metrics.wape(ins["actual"], ins["forecast"]),
                "insample_mase": metrics.mase(ins["actual"], ins["forecast"], scale),
            }
        )
    return pd.DataFrame(rows)


def rank_leaderboard(
    model_metrics: pd.DataFrame, weights: config.ScoreWeights = config.DEFAULT_WEIGHTS
) -> pd.DataFrame:
    """Rank models within each (product_group, region).

    Combines three pillars by rank (1 = best, lower metric is better for all):
      window_wape (special metric), oos_wape, oos_wape_std (stability).
    A weighted average of those ranks yields composite_score; models are then
    ordered by it and given an integer ``rank`` (1 = best) per group.
    """
    if model_metrics.empty:
        return model_metrics

    df = model_metrics.copy()
    out = []
    for _, grp in df.groupby(["product_group", "region"]):
        g = grp.copy()
        g["rank_window"] = g["window_wape"].rank(method="min", na_option="bottom")
        g["rank_oos"] = g["oos_wape"].rank(method="min", na_option="bottom")
        g["rank_stability"] = g["oos_wape_std"].rank(method="min", na_option="bottom")
        g["composite_score"] = (
            weights.window * g["rank_window"]
            + weights.oos * g["rank_oos"]
            + weights.stability * g["rank_stability"]
        )
        g = g.sort_values("composite_score", kind="stable").reset_index(drop=True)
        g["rank"] = np.arange(1, len(g) + 1)
        out.append(g)

    cols_front = ["rank", "product_group", "region", "model_name", "model_type", "composite_score"]
    res = pd.concat(out, ignore_index=True)
    other = [c for c in res.columns if c not in cols_front]
    return res[cols_front + other]
