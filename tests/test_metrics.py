"""Unit tests for the error metrics and the window/ranking logic."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from scoreboard import metrics  # noqa: E402


def test_perfect_forecast_is_zero_error():
    a = np.array([10.0, 20.0, 30.0])
    assert metrics.wape(a, a) == 0
    assert metrics.mape(a, a) == 0
    assert metrics.mae(a, a) == 0
    assert metrics.bias(a, a) == 0


def test_wape_matches_hand_calc():
    a = np.array([100.0, 200.0])
    f = np.array([110.0, 180.0])  # abs errors 10 + 20 = 30; sum|a| = 300
    assert metrics.wape(a, f) == pytest.approx(10.0)


def test_wape_robust_to_zero_actual():
    # MAPE is undefined for the zero point; WAPE stays finite.
    a = np.array([0.0, 100.0])
    f = np.array([5.0, 90.0])
    assert np.isfinite(metrics.wape(a, f))
    assert metrics.wape(a, f) == pytest.approx(15.0)  # (5 + 10) / 100


def test_bias_sign():
    a = np.array([100.0, 100.0])
    over = np.array([120.0, 110.0])
    under = np.array([80.0, 90.0])
    assert metrics.bias(a, over) > 0
    assert metrics.bias(a, under) < 0


def test_mase_uses_scale():
    a = np.array([10.0, 12.0, 11.0])
    f = np.array([11.0, 11.0, 12.0])  # MAE = 1
    assert metrics.mase(a, f, scale=2.0) == pytest.approx(0.5)
    assert np.isnan(metrics.mase(a, f, scale=0.0))


def test_seasonal_naive_scale_falls_back_for_short_series():
    short = np.array([1.0, 2.0, 3.0])  # shorter than season=12
    scale = metrics.seasonal_naive_scale(short, season=12)
    assert scale == pytest.approx(1.0)  # mean |diff| of [1,1]


def test_smape_bounded():
    a = np.array([1.0, 1000.0])
    f = np.array([1000.0, 1.0])
    assert 0 <= metrics.smape(a, f) <= 200
