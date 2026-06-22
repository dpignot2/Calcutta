"""Streamlit dashboard for exploring the scoreboard interactively.

Run:  streamlit run dashboard/app.py
Filter by industry / product group / region, pick a single origin or "All
origins", choose how many top models to overlay, and view the leaderboard,
accuracy-vs-lead-time curves, and (for probabilistic models) a fan chart.
"""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from scoreboard import competition, config, ensemble, plotting  # noqa: E402
from scoreboard.cli import LEADERBOARD_COLS, PRETTY  # noqa: E402
from scoreboard.io import discover_submissions, load_ground_truth  # noqa: E402
from scoreboard.scoring import (  # noqa: E402
    build_eval_frame,
    compute_model_metrics,
    per_horizon_metrics,
    rank_leaderboard,
    window_demand,
)

st.set_page_config(page_title="Forecast Scoreboard", layout="wide")


@st.cache_data(show_spinner="Scoring submissions…")
def load_everything():
    actuals = load_ground_truth()
    subs = discover_submissions()
    all_subs = subs + (ensemble.build_ensembles(subs) if config.INCLUDE_ENSEMBLE else [])
    eval_df = build_eval_frame(all_subs, actuals)
    window_df = window_demand(eval_df)
    per_horizon = per_horizon_metrics(eval_df)
    metrics_df = compute_model_metrics(all_subs, actuals)
    metrics_df, components, _ = competition.enrich_metrics(
        metrics_df, all_subs, actuals, eval_df, window_df
    )
    leaderboard = rank_leaderboard(metrics_df)
    leaderboard = competition.add_significance(leaderboard, components)
    return actuals, leaderboard, eval_df, window_df, per_horizon


actuals, leaderboard, eval_df, window_df, per_horizon = load_everything()
w = config.DEFAULT_WEIGHTS

st.title("📊 Forecast Model Scoreboard")
st.caption(
    f"Ranking weights — 13-15mo window {w.window:.0%}, out-of-sample {w.oos:.0%}, "
    f"stability {w.stability:.0%}, interval quality (WQL) {w.quantile:.0%}. Lower is better."
)

# --- Sidebar filters -------------------------------------------------------
with st.sidebar:
    st.header("Filters")
    industry = st.selectbox("Industry", sorted(leaderboard["industry"].unique()))
    in_ind = leaderboard[leaderboard["industry"] == industry]
    pg = st.selectbox("Product group", sorted(in_ind["product_group"].unique()))
    region = st.selectbox(
        "Region",
        sorted(in_ind[in_ind["product_group"] == pg]["region"].unique()),
    )
    top_n = st.slider("Top models to overlay", 2, 6, 4)
    series_eval = eval_df[
        (eval_df["industry"] == industry)
        & (eval_df["product_group"] == pg)
        & (eval_df["region"] == region)
    ]
    origins = sorted(pd.to_datetime(series_eval["origin"]).dropna().unique())
    origin_choice = st.selectbox(
        "Origin",
        ["All origins"] + [pd.Timestamp(o).date().isoformat() for o in origins],
    )

grp = leaderboard[
    (leaderboard["industry"] == industry)
    & (leaderboard["product_group"] == pg)
    & (leaderboard["region"] == region)
]
top = grp.sort_values("rank").head(top_n)
ids = top["submission_id"].tolist()
names = dict(zip(top["submission_id"], top["model_name"]))

# --- Champion banner -------------------------------------------------------
eligible = grp[~grp.get("is_ensemble", False).fillna(False) & grp.get("beats_baseline", False).fillna(False)]
if not eligible.empty:
    champ = eligible.sort_values("rank").iloc[0]
    c1, c2, c3 = st.columns(3)
    c1.metric("🏆 Champion", champ["model_name"], help=f"Submitter: {champ.get('submitter','—')}")
    c2.metric("Window WAPE% (13-15mo)", f"{champ['window_wape']:.2f}",
              help="Lowest cumulative-demand error over 13-15 months ahead.")
    c3.metric("Skill vs naive", f"{champ.get('skill_window', float('nan')):.0f}%",
              help="Improvement over a seasonal-naive baseline.")

# --- Leaderboard -----------------------------------------------------------
st.subheader(f"Leaderboard — {industry} · {pg} / {region}")
cols = [c for c in LEADERBOARD_COLS if c in grp.columns]
st.dataframe(
    grp[cols].rename(columns=PRETTY).round(2),
    hide_index=True,
    use_container_width=True,
)

# --- Main plot -------------------------------------------------------------
st.subheader("Top models vs ground truth")
if origin_choice == "All origins":
    fig = plotting.plot_window_across_origins(window_df, industry, pg, region, ids, names)
    st.pyplot(fig, use_container_width=True)
    st.caption(
        "Across every origin: predicted vs actual cumulative demand for the "
        "13-15 month window (the highest-weighted metric)."
    )
else:
    origin_ts = pd.Timestamp(origin_choice)
    best_id = top.iloc[0]["submission_id"]
    fan = (
        st.checkbox("Prediction-interval fan chart (top model)", value=False)
        if plotting.has_quantiles(eval_df, best_id) else False
    )
    if fan:
        fig = plotting.plot_fan_chart(eval_df, actuals, industry, pg, region, origin_ts, best_id)
        st.pyplot(fig, use_container_width=True)
        st.caption(
            f"Prediction intervals for the top model ({names[best_id]}) from the "
            "chosen origin. Scored by pinball / weighted-quantile loss (WQL)."
        )
    else:
        fig = plotting.plot_origin_paths(eval_df, actuals, industry, pg, region, origin_ts, ids)
        st.pyplot(fig, use_container_width=True)
        st.caption("Out-of-sample forecast paths from the chosen origin; shaded band is the 13-15 month window.")

# --- Accuracy vs lead time -------------------------------------------------
st.subheader("Accuracy vs lead time")
fig = plotting.plot_horizon_curves(per_horizon, industry, pg, region, ids, names)
st.pyplot(fig, use_container_width=True)
st.caption(
    "WAPE% by forecast horizon, pooled over origins. Shows where each model "
    "degrades; the shaded band is the 13-15 month window."
)

with st.expander("All metrics (raw)"):
    st.dataframe(grp.round(3), hide_index=True, use_container_width=True)
