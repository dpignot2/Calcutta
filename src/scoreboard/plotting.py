"""Plots: top-N models overlaid on ground truth, per-origin or across origins."""
from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # headless / CI safe
import matplotlib.pyplot as plt
import pandas as pd

from . import config
from .io import quantile_columns


def _truth_series(actuals: pd.DataFrame, industry: str, pg: str, region: str) -> pd.DataFrame:
    s = actuals[
        (actuals["industry"] == industry)
        & (actuals["product_group"] == pg)
        & (actuals["region"] == region)
    ]
    return s.sort_values("date")


def plot_origin_paths(
    eval_df: pd.DataFrame,
    actuals: pd.DataFrame,
    industry: str,
    pg: str,
    region: str,
    origin,
    model_ids: list[str],
    out_path: Path | None = None,
    show_insample: bool = True,
):
    """Overlay the top models' forecast path from a single origin on ground truth.

    Shades the 13-15 month cumulative-demand window.
    """
    origin = pd.Timestamp(origin)
    truth = _truth_series(actuals, industry, pg, region)

    fig, ax = plt.subplots(figsize=(12, 6))
    ax.plot(truth["date"], truth["actual"], color="black", lw=2.2, label="Ground truth", zorder=5)

    sub = eval_df[
        (eval_df["industry"] == industry)
        & (eval_df["product_group"] == pg)
        & (eval_df["region"] == region)
        & (eval_df["origin"] == origin)
        & (eval_df["submission_id"].isin(model_ids))
    ]
    for sid in model_ids:
        m = sub[sub["submission_id"] == sid].sort_values("date")
        if m.empty:
            continue
        name = m["model_name"].iloc[0]
        oos = m[m["sample"] == "out"]
        ax.plot(oos["date"], oos["forecast"], lw=1.8, marker="o", ms=3, label=f"{name} (OOS)")
        if show_insample:
            ins = m[m["sample"] == "in"]
            if not ins.empty:
                ax.plot(ins["date"], ins["forecast"], lw=1.0, ls=":", alpha=0.6)

    # Shade the 13-15 month window relative to origin.
    win_start = origin + pd.DateOffset(months=config.WINDOW_START_MONTH)
    win_end = origin + pd.DateOffset(months=config.WINDOW_END_MONTH)
    ax.axvspan(win_start, win_end, color="orange", alpha=0.15, label="13-15 mo window")
    ax.axvline(origin, color="grey", ls="--", lw=1, alpha=0.7)
    ax.annotate("origin", (origin, ax.get_ylim()[1]), color="grey", fontsize=8,
                ha="center", va="top")

    ax.set_title(f"{industry} · {pg} / {region} — forecasts from origin {origin.date()}")
    ax.set_xlabel("Date")
    ax.set_ylabel("Demand")
    ax.legend(loc="upper left", fontsize=8)
    ax.grid(alpha=0.25)
    fig.tight_layout()
    if out_path:
        out_path.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(out_path, dpi=110)
        plt.close(fig)
    return fig


def has_quantiles(eval_df: pd.DataFrame, model_id: str) -> bool:
    """True if this model submitted any out-of-sample quantile columns."""
    sub = eval_df[(eval_df["submission_id"] == model_id) & (eval_df["sample"] == "out")]
    qcols = quantile_columns(sub.columns)
    return any(sub[c].notna().any() for c in qcols)


def plot_fan_chart(
    eval_df: pd.DataFrame,
    actuals: pd.DataFrame,
    industry: str,
    pg: str,
    region: str,
    origin,
    model_id: str,
    out_path: Path | None = None,
):
    """Prediction-interval fan chart for ONE model from a single origin.

    Shades each pair of symmetric quantiles (e.g. q10/q90, q25/q75) as nested
    bands, draws the median (q50) and the actuals. This is the visual companion
    to the pinball/WQL scores.
    """
    origin = pd.Timestamp(origin)
    truth = _truth_series(actuals, industry, pg, region)
    m = eval_df[
        (eval_df["industry"] == industry)
        & (eval_df["product_group"] == pg)
        & (eval_df["region"] == region)
        & (eval_df["origin"] == origin)
        & (eval_df["submission_id"] == model_id)
        & (eval_df["sample"] == "out")
    ].sort_values("date")

    qcols = quantile_columns(m.columns)
    levels = sorted(qcols.items(), key=lambda kv: kv[1])  # (col, tau) ascending
    name = m["model_name"].iloc[0] if not m.empty else model_id

    fig, ax = plt.subplots(figsize=(12, 6))
    ax.plot(truth["date"], truth["actual"], color="black", lw=2.0, label="Ground truth", zorder=6)

    # Pair lowest-with-highest, inward, for nested shaded bands.
    n = len(levels)
    for i in range(n // 2):
        lo_col, lo_tau = levels[i]
        hi_col, hi_tau = levels[n - 1 - i]
        band = m.dropna(subset=[lo_col, hi_col])
        if band.empty:
            continue
        ax.fill_between(
            band["date"], band[lo_col], band[hi_col],
            alpha=0.18 + 0.12 * i, color="steelblue",
            label=f"P{int(lo_tau*100)}–P{int(hi_tau*100)}",
        )
    # Median, if present.
    med = next((c for c, t in qcols.items() if abs(t - 0.5) < 1e-9), None)
    if med and m[med].notna().any():
        ax.plot(m["date"], m[med], color="navy", lw=1.8, marker="o", ms=3, label="Median (P50)")
    else:
        ax.plot(m["date"], m["forecast"], color="navy", lw=1.8, marker="o", ms=3, label="Point forecast")

    win_start = origin + pd.DateOffset(months=config.WINDOW_START_MONTH)
    win_end = origin + pd.DateOffset(months=config.WINDOW_END_MONTH)
    ax.axvspan(win_start, win_end, color="orange", alpha=0.15, label="13-15 mo window")
    ax.axvline(origin, color="grey", ls="--", lw=1, alpha=0.7)

    # Focus the x-axis on the forecast region for readability.
    ax.set_xlim(origin - pd.DateOffset(months=6), win_end + pd.DateOffset(months=3))
    ax.set_title(f"{industry} · {pg} / {region} — {name}: prediction intervals from origin {origin.date()}")
    ax.set_xlabel("Date")
    ax.set_ylabel("Demand")
    ax.legend(loc="upper left", fontsize=8)
    ax.grid(alpha=0.25)
    fig.tight_layout()
    if out_path:
        out_path.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(out_path, dpi=110)
        plt.close(fig)
    return fig


def plot_window_across_origins(
    window_df: pd.DataFrame,
    industry: str,
    pg: str,
    region: str,
    model_ids: list[str],
    model_names: dict[str, str],
    out_path: Path | None = None,
):
    """Across every origin: predicted vs actual 13-15 month cumulative demand.

    This is the "all origins" view for the special metric — it shows whether a
    model tracks the window total consistently rather than just at one origin.
    """
    sub = window_df[
        (window_df["industry"] == industry)
        & (window_df["product_group"] == pg)
        & (window_df["region"] == region)
    ]
    fig, ax = plt.subplots(figsize=(12, 6))

    truth = (
        sub.drop_duplicates(["origin"]).sort_values("origin")
    )
    ax.plot(truth["origin"], truth["actual_sum"], color="black", lw=2.2,
            marker="s", label="Actual 13-15 mo demand", zorder=5)

    for sid in model_ids:
        m = sub[sub["submission_id"] == sid].sort_values("origin")
        if m.empty:
            continue
        ax.plot(m["origin"], m["forecast_sum"], lw=1.8, marker="o", ms=4,
                label=model_names.get(sid, sid))

    ax.set_title(f"{industry} · {pg} / {region} — 13-15 month cumulative demand across origins")
    ax.set_xlabel("Forecast origin")
    ax.set_ylabel("Sum of demand, months 13-15")
    ax.legend(loc="best", fontsize=8)
    ax.grid(alpha=0.25)
    fig.tight_layout()
    if out_path:
        out_path.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(out_path, dpi=110)
        plt.close(fig)
    return fig


def plot_horizon_curves(
    per_horizon: pd.DataFrame,
    industry: str,
    pg: str,
    region: str,
    model_ids: list[str],
    model_names: dict[str, str],
    out_path: Path | None = None,
):
    """Accuracy vs lead time: WAPE% by forecast horizon, one line per top model.

    Pooled over origins. Shows where each model degrades as the horizon grows
    and highlights the 13-15 month window that the scoreboard weights highest.
    """
    sub = per_horizon[
        (per_horizon["industry"] == industry)
        & (per_horizon["product_group"] == pg)
        & (per_horizon["region"] == region)
    ]
    fig, ax = plt.subplots(figsize=(12, 6))
    for sid in model_ids:
        m = sub[sub["submission_id"] == sid].sort_values("horizon")
        if m.empty:
            continue
        ax.plot(m["horizon"], m["wape"], lw=1.8, marker="o", ms=4,
                label=model_names.get(sid, sid))

    ax.axvspan(config.WINDOW_START_MONTH, config.WINDOW_END_MONTH,
               color="orange", alpha=0.15, label="13-15 mo window")
    ax.set_title(f"{industry} · {pg} / {region} — accuracy vs lead time")
    ax.set_xlabel("Forecast horizon (months ahead)")
    ax.set_ylabel("WAPE% (pooled over origins)")
    ax.set_xticks(range(0, config.MAX_OOS_HORIZON + 1, 2))
    ax.set_ylim(bottom=0)
    ax.legend(loc="best", fontsize=8)
    ax.grid(alpha=0.25)
    fig.tight_layout()
    if out_path:
        out_path.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(out_path, dpi=110)
        plt.close(fig)
    return fig
