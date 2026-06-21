"""Error metrics for forecast evaluation.

All functions operate on aligned 1-D numpy arrays / pandas Series of equal
length: ``actual`` (ground truth) and ``forecast`` (model output).

Why these metrics (see README for the longer discussion):
  * WAPE   - volume-weighted, robust to zeros, the primary accuracy metric.
  * MAPE   - kept for familiarity, but it is asymmetric and blows up near zero.
  * sMAPE  - bounded symmetric alternative to MAPE.
  * MASE / RMSSE - scale-free, comparable across series (M4/M5 standard).
  * Bias   - signed error; catches systematic over/under-forecasting.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

ArrayLike = np.ndarray | pd.Series


def _clean(actual: ArrayLike, forecast: ArrayLike) -> tuple[np.ndarray, np.ndarray]:
    a = np.asarray(actual, dtype=float)
    f = np.asarray(forecast, dtype=float)
    mask = ~(np.isnan(a) | np.isnan(f))
    return a[mask], f[mask]


def mae(actual: ArrayLike, forecast: ArrayLike) -> float:
    a, f = _clean(actual, forecast)
    if a.size == 0:
        return np.nan
    return float(np.mean(np.abs(a - f)))


def rmse(actual: ArrayLike, forecast: ArrayLike) -> float:
    a, f = _clean(actual, forecast)
    if a.size == 0:
        return np.nan
    return float(np.sqrt(np.mean((a - f) ** 2)))


def mape(actual: ArrayLike, forecast: ArrayLike) -> float:
    """Mean Absolute Percentage Error (%). Undefined points (actual==0) dropped."""
    a, f = _clean(actual, forecast)
    nz = a != 0
    if nz.sum() == 0:
        return np.nan
    return float(np.mean(np.abs((a[nz] - f[nz]) / a[nz])) * 100.0)


def wape(actual: ArrayLike, forecast: ArrayLike) -> float:
    """Weighted Absolute Percentage Error (%), a.k.a. WAPE / wMAPE.

    sum|a-f| / sum|a|. Volume-weighted and defined as long as total demand != 0,
    which makes it far more robust than MAPE for demand data.
    """
    a, f = _clean(actual, forecast)
    denom = np.sum(np.abs(a))
    if denom == 0:
        return np.nan
    return float(np.sum(np.abs(a - f)) / denom * 100.0)


def smape(actual: ArrayLike, forecast: ArrayLike) -> float:
    """Symmetric MAPE (%), bounded in [0, 200]."""
    a, f = _clean(actual, forecast)
    denom = np.abs(a) + np.abs(f)
    nz = denom != 0
    if nz.sum() == 0:
        return np.nan
    return float(np.mean(2.0 * np.abs(a[nz] - f[nz]) / denom[nz]) * 100.0)


def bias(actual: ArrayLike, forecast: ArrayLike) -> float:
    """Signed weighted bias (%). Positive => over-forecast, negative => under."""
    a, f = _clean(actual, forecast)
    denom = np.sum(np.abs(a))
    if denom == 0:
        return np.nan
    return float(np.sum(f - a) / denom * 100.0)


def seasonal_naive_scale(series: ArrayLike, season: int = 12) -> float:
    """In-sample MAE of a seasonal-naive forecast; the denominator for MASE.

    series must be the ground-truth values ordered in time. Falls back to a
    one-step naive scale if the series is too short for the seasonal lag.
    """
    y = np.asarray(series, dtype=float)
    y = y[~np.isnan(y)]
    if y.size > season:
        diffs = np.abs(y[season:] - y[:-season])
    elif y.size > 1:
        diffs = np.abs(np.diff(y))
    else:
        return np.nan
    scale = float(np.mean(diffs))
    return scale if scale > 0 else np.nan


def seasonal_naive_scale_sq(series: ArrayLike, season: int = 12) -> float:
    """In-sample RMSE of a seasonal-naive forecast; the denominator for RMSSE."""
    y = np.asarray(series, dtype=float)
    y = y[~np.isnan(y)]
    if y.size > season:
        diffs = (y[season:] - y[:-season]) ** 2
    elif y.size > 1:
        diffs = np.diff(y) ** 2
    else:
        return np.nan
    scale = float(np.sqrt(np.mean(diffs)))
    return scale if scale > 0 else np.nan


def pinball_loss(actual: ArrayLike, q_forecast: ArrayLike, tau: float) -> float:
    """Mean pinball (a.k.a. quantile) loss for quantile level ``tau`` in (0, 1).

    For each point: tau*(a-q) if the actual is at/above the quantile forecast,
    else (1-tau)*(q-a). Minimised when ``q`` is the true tau-quantile, so it
    rewards honestly-calibrated quantile forecasts. tau=0.5 reduces to 0.5*MAE.
    """
    a, f = _clean(actual, q_forecast)
    if a.size == 0:
        return np.nan
    diff = a - f
    return float(np.mean(np.where(diff >= 0, tau * diff, (tau - 1) * diff)))


def interval_coverage(actual: ArrayLike, lower: ArrayLike, upper: ArrayLike) -> float:
    """Empirical coverage (%) of a prediction interval [lower, upper].

    Compare against the interval's *nominal* coverage (e.g. P10-P90 -> 80%):
    much lower => intervals too tight, much higher => too wide.
    """
    a = np.asarray(actual, dtype=float)
    lo = np.asarray(lower, dtype=float)
    hi = np.asarray(upper, dtype=float)
    mask = ~(np.isnan(a) | np.isnan(lo) | np.isnan(hi))
    if mask.sum() == 0:
        return np.nan
    a, lo, hi = a[mask], lo[mask], hi[mask]
    return float(np.mean((a >= lo) & (a <= hi)) * 100.0)


def mase(actual: ArrayLike, forecast: ArrayLike, scale: float) -> float:
    """Mean Absolute Scaled Error. scale = seasonal_naive_scale(history)."""
    if scale is None or np.isnan(scale) or scale == 0:
        return np.nan
    return float(mae(actual, forecast) / scale)


def rmsse(actual: ArrayLike, forecast: ArrayLike, scale_sq: float) -> float:
    """Root Mean Squared Scaled Error (M5 metric)."""
    if scale_sq is None or np.isnan(scale_sq) or scale_sq == 0:
        return np.nan
    return float(rmse(actual, forecast) / scale_sq)


# Registry of the simple (a, f) -> value metrics, for convenient tabulation.
POINT_METRICS = {
    "WAPE": wape,
    "MAPE": mape,
    "sMAPE": smape,
    "Bias": bias,
    "MAE": mae,
    "RMSE": rmse,
}
