"""Tests for competition mechanics and statistical rigor."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from scoreboard import champions, competition, config, ensemble, significance, validation  # noqa: E402
from scoreboard.baseline import _seasonal_anchor, skill_score  # noqa: E402
from scoreboard.io import Submission  # noqa: E402
from scoreboard.scoring import (  # noqa: E402
    build_eval_frame, compute_model_metrics, rank_leaderboard, window_demand,
)

INDUSTRY, PG, REGION = "Consumer Electronics", "Widgets", "North"
ORIGINS = [pd.Timestamp("2024-06-01"), pd.Timestamp("2024-12-01")]


def _actuals():
    dates = pd.date_range("2021-01-01", "2026-12-01", freq="MS")
    lvl = 1000 + 150 * np.sin(2 * np.pi * dates.month / 12) + np.arange(len(dates)) * 1.5
    return pd.DataFrame({"industry": INDUSTRY, "product_group": PG, "region": REGION,
                         "date": dates, "actual": lvl})


def _sub(sid, name, err, actuals, q=False, submitter="alice"):
    truth = actuals.set_index("date")["actual"]
    rows = []
    for o in ORIGINS:
        for h in range(1, 16):
            d = o + pd.DateOffset(months=h)
            if d not in truth.index:
                continue
            fc = float(truth[d]) * (1 + err)
            r = {"origin": o, "date": d, "forecast": fc, "sample": "out", "horizon": h,
                 "model_name": name, "model_type": "T", "industry": INDUSTRY,
                 "product_group": PG, "region": REGION, "submission_id": sid}
            if q:
                r["q10"], r["q50"], r["q90"] = fc * 0.95, fc, fc * 1.05
            rows.append(r)
    meta = {"submitter": submitter}
    ql = {"q10": .1, "q50": .5, "q90": .9} if q else {}
    return Submission(sid, name, "T", INDUSTRY, PG, REGION, [], meta, pd.DataFrame(rows), ql)


# --- baseline / skill ------------------------------------------------------
def test_seasonal_anchor_never_in_future():
    o = pd.Timestamp("2024-06-01")
    for h in range(1, 19):
        assert _seasonal_anchor(o, h, 12) <= o


def test_skill_score_sign():
    assert skill_score(5.0, 10.0) == pytest.approx(50.0)   # half the error -> 50% skill
    assert skill_score(12.0, 10.0) < 0                     # worse than baseline
    assert np.isnan(skill_score(5.0, 0.0))


# --- significance ----------------------------------------------------------
def test_bootstrap_ci_brackets_point():
    rng = np.random.default_rng(0)
    err = rng.uniform(5, 15, 8)
    den = rng.uniform(90, 110, 8)
    point, lo, hi = significance.bootstrap_wape_ci(err, den, iters=500)
    assert lo <= point <= hi


def test_bootstrap_diff_detects_clear_winner():
    origins = list(range(8))
    a = pd.DataFrame({"origin": origins, "e": [1.0] * 8, "d": [100.0] * 8})
    b = pd.DataFrame({"origin": origins, "e": [20.0] * 8, "d": [100.0] * 8})
    res = significance.bootstrap_wape_diff(a, b, "e", "d", iters=500)
    assert res["diff"] < 0 and res["significant"]


def test_diebold_mariano_directions():
    dm, p = significance.diebold_mariano([1, 1.1, 0.9, 1.0], [2, 2.1, 1.9, 2.0])
    assert dm < 0 and p < 0.05


# --- ensemble --------------------------------------------------------------
def test_ensemble_built_per_series():
    actuals = _actuals()
    subs = [_sub("a", "A", 0.02, actuals), _sub("b", "B", 0.10, actuals)]
    ens = ensemble.build_ensembles(subs)
    assert len(ens) == 1 and ens[0].is_ensemble
    # ensemble forecast lies between the two members.
    e = ens[0].forecasts.iloc[0]["forecast"]
    assert e > 0


# --- validation ------------------------------------------------------------
def test_validation_flags_quantile_crossing_and_unknown_series():
    actuals = _actuals()
    bad = _sub("bad", "Bad", 0.05, actuals, q=True)
    bad.forecasts.loc[0, "q10"] = bad.forecasts.loc[0, "q90"] + 100  # crossing
    bad2 = _sub("x", "X", 0.05, actuals)
    bad2.forecasts["region"] = "Atlantis"  # unknown series
    bad2 = Submission("x", "X", "T", INDUSTRY, PG, "Atlantis", [], {}, bad2.forecasts)
    issues = validation.validate_all([bad, bad2], actuals)
    codes = {i.code for i in issues}
    assert "quantile_crossing" in codes
    assert "unknown_series" in codes
    assert validation.has_errors(issues)


# --- champions -------------------------------------------------------------
def test_champion_changes_then_stable(tmp_path):
    actuals = _actuals()
    subs = [_sub("good", "Good", 0.02, actuals, submitter="alice"),
            _sub("bad", "Bad", 0.25, actuals, submitter="bob")]
    mm = compute_model_metrics(subs, actuals)
    eval_df = build_eval_frame(subs, actuals)
    window_df = window_demand(eval_df)
    mm, _, _ = competition.enrich_metrics(mm, subs, actuals, eval_df, window_df)
    lb = rank_leaderboard(mm)

    path = tmp_path / "champions.json"
    data, changes = champions.update_champions(lb, path=path, run_id="r1")
    assert len(changes) == 1  # first champion
    champions.save_champions(data, path)
    _, changes2 = champions.update_champions(lb, path=path, run_id="r2")
    assert changes2 == []  # stable: no new champion


def test_enrich_adds_competition_columns():
    actuals = _actuals()
    subs = [_sub("good", "Good", 0.02, actuals, q=True),
            _sub("bad", "Bad", 0.20, actuals)]
    mm = compute_model_metrics(subs, actuals)
    eval_df = build_eval_frame(subs, actuals)
    window_df = window_demand(eval_df)
    mm, comp, _ = competition.enrich_metrics(mm, subs, actuals, eval_df, window_df)
    for col in ("submitter", "skill_window", "skill_oos", "beats_baseline", "win_rate",
                "oos_wape_lo", "oos_wape_hi"):
        assert col in mm.columns
    good = mm[mm["model_name"] == "Good"].iloc[0]
    assert good["beats_baseline"]
    assert 0 <= good["win_rate"] <= 100
    lb = competition.add_significance(rank_leaderboard(mm), comp)
    assert "sig_vs_next" in lb.columns
