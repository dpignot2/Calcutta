"""Seasonal-naive reference forecast and skill scores.

The reference is the classic seasonal-naive forecast: the value from the same
month one (or more) seasons earlier, using only data available at the origin.
Comparing a model to this reference gives a **skill score** -- the % by which it
beats (or trails) the baseline -- which is intuitive and creates a natural
qualification gate (skill <= 0 means "no better than seasonal naive").
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from . import config, metrics


def _seasonal_anchor(origin: pd.Timestamp, h: int, season: int) -> pd.Timestamp:
    """Most recent same-season date at/with the origin for horizon h.

    For h=1..12 this is origin+(h-12) (<= origin); for h=13..24 it is
    origin+(h-24); etc. Always <= origin, so no future information leaks.
    """
    k = math.ceil(h / season)
    return origin + pd.DateOffset(months=h - season * k)


def seasonal_naive_forecasts(
    actuals: pd.DataFrame, series_key: tuple, origins, max_h: int = config.MAX_OOS_HORIZON
) -> pd.DataFrame:
    """Seasonal-naive out-of-sample forecasts for one series across origins."""
    mask = np.logical_and.reduce(
        [actuals[k] == v for k, v in zip(config.SERIES_KEYS, series_key)]
    )
    s = actuals[mask].set_index("date")["actual"].sort_index()
    rows = []
    for origin in origins:
        origin = pd.Timestamp(origin)
        for h in range(1, max_h + 1):
            anchor = _seasonal_anchor(origin, h, config.SEASON_LENGTH)
            if anchor not in s.index:
                continue
            date = origin + pd.DateOffset(months=h)
            rows.append({"origin": origin, "date": date, "horizon": h,
                         "forecast": float(s[anchor])})
    return pd.DataFrame(rows)


class SeasonalNaiveBaseline:
    """Precomputes per-(series, origin) reference error components for skill.

    Stores, per series and origin, the additive pieces needed to pool WAPE over
    an arbitrary subset of origins (so each model is compared to the baseline on
    *its own* origins):
        win_abs_err, win_asum         -> window (13-15mo) pooled WAPE
        oos_abs_err, oos_abs_actual   -> out-of-sample pooled WAPE
    """

    def __init__(self, actuals: pd.DataFrame, eval_df: pd.DataFrame):
        self.components = self._build(actuals, eval_df)

    @staticmethod
    def _build(actuals: pd.DataFrame, eval_df: pd.DataFrame) -> pd.DataFrame:
        if eval_df.empty:
            return pd.DataFrame()
        n_win = config.WINDOW_END_MONTH - config.WINDOW_START_MONTH + 1
        recs = []
        origins_by_series = (
            eval_df[eval_df["sample"] == "out"]
            .groupby(config.SERIES_KEYS)["origin"]
            .agg(lambda s: sorted(pd.unique(s.dropna())))
        )
        for series_key, origins in origins_by_series.items():
            ref = seasonal_naive_forecasts(actuals, series_key, origins)
            if ref.empty:
                continue
            merged = ref.merge(
                actuals, on="date", how="left",
                suffixes=("", "_a"),
            )
            # actuals merge brings every series' rows; filter to this series.
            for k, v in zip(config.SERIES_KEYS, series_key):
                merged = merged[merged[k] == v]
            merged = merged.dropna(subset=["actual"])
            for origin, g in merged.groupby("origin"):
                win = g[(g["horizon"] >= config.WINDOW_START_MONTH)
                        & (g["horizon"] <= config.WINDOW_END_MONTH)]
                win_ok = win["horizon"].nunique() == n_win
                fsum, asum = win["forecast"].sum(), win["actual"].sum()
                recs.append({
                    **dict(zip(config.SERIES_KEYS, series_key)),
                    "origin": origin,
                    "win_abs_err": abs(fsum - asum) if win_ok else np.nan,
                    "win_asum": asum if win_ok else np.nan,
                    "oos_abs_err": (g["forecast"] - g["actual"]).abs().sum(),
                    "oos_abs_actual": g["actual"].abs().sum(),
                })
        return pd.DataFrame(recs)

    def _pooled(self, series_key: tuple, origins, err_col: str, den_col: str) -> float:
        if self.components.empty:
            return np.nan
        c = self.components
        for k, v in zip(config.SERIES_KEYS, series_key):
            c = c[c[k] == v]
        origins = {pd.Timestamp(o) for o in origins}
        c = c[c["origin"].isin(origins)].dropna(subset=[err_col, den_col])
        den = c[den_col].sum()
        return float(c[err_col].sum() / den * 100.0) if den else np.nan

    def window_wape(self, series_key: tuple, origins) -> float:
        return self._pooled(series_key, origins, "win_abs_err", "win_asum")

    def oos_wape(self, series_key: tuple, origins) -> float:
        return self._pooled(series_key, origins, "oos_abs_err", "oos_abs_actual")


def skill_score(model_wape: float, reference_wape: float) -> float:
    """Skill = 1 - model/reference, as a percentage. Positive => beats baseline."""
    if reference_wape is None or not np.isfinite(reference_wape) or reference_wape == 0:
        return np.nan
    if model_wape is None or not np.isfinite(model_wape):
        return np.nan
    return float((1.0 - model_wape / reference_wape) * 100.0)
