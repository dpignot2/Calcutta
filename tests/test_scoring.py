"""Integration tests: eval frame, per-horizon, industry grouping, ranking."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from scoreboard import config  # noqa: E402
from scoreboard.io import Submission  # noqa: E402
from scoreboard.scoring import (  # noqa: E402
    compute_model_metrics,
    per_horizon_metrics,
    build_eval_frame,
    rank_leaderboard,
)

INDUSTRY, PG, REGION = "Consumer Electronics", "Widgets", "North"
ORIGINS = [pd.Timestamp("2024-06-01"), pd.Timestamp("2024-12-01")]


def _make_actuals() -> pd.DataFrame:
    dates = pd.date_range("2022-01-01", "2026-12-01", freq="MS")
    base = 1000 + 200 * np.sin(2 * np.pi * dates.month / 12)
    return pd.DataFrame(
        {
            "industry": INDUSTRY,
            "product_group": PG,
            "region": REGION,
            "date": dates,
            "actual": base + np.arange(len(dates)) * 2.0,
        }
    )


def _make_submission(sub_id, name, err_frac, actuals, with_quantiles=False):
    truth = actuals.set_index("date")["actual"]
    rows = []
    for origin in ORIGINS:
        for h in range(1, 16):
            d = origin + pd.DateOffset(months=h)
            if d not in truth.index:
                continue
            fc = float(truth[d]) * (1 + err_frac)
            row = {"origin": origin, "date": d, "forecast": fc, "sample": "out",
                   "horizon": h, "model_name": name, "model_type": "Test",
                   "industry": INDUSTRY, "product_group": PG, "region": REGION,
                   "submission_id": sub_id}
            if with_quantiles:
                row["q10"] = fc * 0.95
                row["q50"] = fc
                row["q90"] = fc * 1.05
            rows.append(row)
    fc_df = pd.DataFrame(rows)
    return Submission(sub_id, name, "Test", INDUSTRY, PG, REGION, [], {}, fc_df,
                      {"q10": 0.1, "q50": 0.5, "q90": 0.9} if with_quantiles else {})


def test_better_model_ranks_first_and_industry_present():
    actuals = _make_actuals()
    subs = [
        _make_submission("good", "Good", 0.02, actuals, with_quantiles=True),
        _make_submission("bad", "Bad", 0.20, actuals, with_quantiles=False),
    ]
    mm = compute_model_metrics(subs, actuals)
    lb = rank_leaderboard(mm)
    assert "industry" in lb.columns
    assert "rank_quantile" in lb.columns  # quantile pillar wired into ranking
    assert lb.sort_values("rank").iloc[0]["model_name"] == "Good"
    # Quantile metrics only populated for the model that submitted intervals.
    good = mm[mm["model_name"] == "Good"].iloc[0]
    bad = mm[mm["model_name"] == "Bad"].iloc[0]
    assert np.isfinite(good["oos_wql"]) and np.isnan(bad["oos_wql"])


def test_per_horizon_has_row_per_model_and_horizon():
    actuals = _make_actuals()
    subs = [_make_submission("good", "Good", 0.02, actuals)]
    eval_df = build_eval_frame(subs, actuals)
    ph = per_horizon_metrics(eval_df)
    assert set(ph["horizon"]) == set(range(1, 16))
    assert {"industry", "product_group", "region", "wape", "mae", "n"} <= set(ph.columns)
    # ~2% constant over-forecast -> WAPE close to 2% at every horizon.
    assert ph["wape"].between(1.5, 2.5).all()
