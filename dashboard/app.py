"""Streamlit dashboard for exploring the scoreboard interactively.

Run:  streamlit run dashboard/app.py
Lets you filter by product group / region, pick a single origin or "All
origins", choose how many top models to overlay, and view the leaderboard.
"""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from scoreboard import config, plotting  # noqa: E402
from scoreboard.cli import LEADERBOARD_COLS, PRETTY  # noqa: E402
from scoreboard.io import discover_submissions, load_ground_truth  # noqa: E402
from scoreboard.scoring import (  # noqa: E402
    build_eval_frame,
    compute_model_metrics,
    rank_leaderboard,
    window_demand,
)

st.set_page_config(page_title="Forecast Scoreboard", layout="wide")


@st.cache_data(show_spinner="Scoring submissions…")
def load_everything():
    actuals = load_ground_truth()
    subs = discover_submissions()
    metrics_df = compute_model_metrics(subs, actuals)
    leaderboard = rank_leaderboard(metrics_df)
    eval_df = build_eval_frame(subs, actuals)
    window_df = window_demand(eval_df)
    return actuals, leaderboard, eval_df, window_df


actuals, leaderboard, eval_df, window_df = load_everything()

st.title("📊 Forecast Model Scoreboard")
st.caption(
    f"Ranking weights — 13-15mo window {config.DEFAULT_WEIGHTS.window:.0%}, "
    f"out-of-sample {config.DEFAULT_WEIGHTS.oos:.0%}, "
    f"stability {config.DEFAULT_WEIGHTS.stability:.0%}. Lower is better."
)

# --- Sidebar filters -------------------------------------------------------
with st.sidebar:
    st.header("Filters")
    pg = st.selectbox("Product group", sorted(leaderboard["product_group"].unique()))
    region = st.selectbox(
        "Region",
        sorted(leaderboard[leaderboard["product_group"] == pg]["region"].unique()),
    )
    top_n = st.slider("Top models to overlay", 2, 6, 4)
    origins = sorted(
        pd.to_datetime(
            eval_df[(eval_df["product_group"] == pg) & (eval_df["region"] == region)]["origin"]
        ).dropna().unique()
    )
    origin_choice = st.selectbox(
        "Origin",
        ["All origins"] + [pd.Timestamp(o).date().isoformat() for o in origins],
    )

grp = leaderboard[(leaderboard["product_group"] == pg) & (leaderboard["region"] == region)]
top = grp.sort_values("rank").head(top_n)
ids = top["submission_id"].tolist()
names = dict(zip(top["submission_id"], top["model_name"]))

# --- Leaderboard -----------------------------------------------------------
st.subheader(f"Leaderboard — {pg} / {region}")
cols = [c for c in LEADERBOARD_COLS if c in grp.columns]
st.dataframe(
    grp[cols].rename(columns=PRETTY).round(2),
    hide_index=True,
    use_container_width=True,
)

# --- Plot ------------------------------------------------------------------
st.subheader("Top models vs ground truth")
if origin_choice == "All origins":
    fig = plotting.plot_window_across_origins(window_df, pg, region, ids, names)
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
        fig = plotting.plot_fan_chart(eval_df, actuals, pg, region, origin_ts, best_id)
        st.pyplot(fig, use_container_width=True)
        st.caption(
            f"Prediction intervals for the top model ({names[best_id]}) from the "
            "chosen origin. Scored by pinball / weighted-quantile loss (WQL)."
        )
    else:
        fig = plotting.plot_origin_paths(eval_df, actuals, pg, region, origin_ts, ids)
        st.pyplot(fig, use_container_width=True)
        st.caption("Out-of-sample forecast paths from the chosen origin; shaded band is the 13-15 month window.")

with st.expander("All metrics (raw)"):
    st.dataframe(grp.round(3), hide_index=True, use_container_width=True)
