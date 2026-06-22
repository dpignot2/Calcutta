"""Generate dummy ground truth + example model submissions.

Replace data/ground_truth/actuals.csv with your real actuals and drop real
submissions under submissions/ — the scoring pipeline is identical.

Run:  python scripts/generate_dummy_data.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

GT_PATH = ROOT / "data" / "ground_truth" / "actuals.csv"
SUB_DIR = ROOT / "submissions"

RNG = np.random.default_rng(42)

# Each product group belongs to one industry: (industry, product_group).
CATALOG = [
    ("Consumer Electronics", "Widgets"),
    ("Consumer Electronics", "Gadgets"),
    ("Industrial", "Sprockets"),
]
REGIONS = ["North", "South"]
START = "2018-01-01"
END = "2026-12-01"  # must extend >= 18 months past the last origin
ORIGINS = ["2023-06-01", "2023-12-01", "2024-06-01", "2024-12-01", "2025-06-01"]
MAX_H = 18
TRAIN_WINDOW = 24  # months of in-sample fit emitted per origin

# Quantile levels emitted as q10/q25/q50/q75/q90 columns, with normal z-scores.
QUANTILE_Z = {"q10": -1.2816, "q25": -0.6745, "q50": 0.0, "q75": 0.6745, "q90": 1.2816}

# (model_name, model_type, features, bias_per_month, noise_frac, lag_skill, submitter)
# bias_per_month: systematic drift in forecast as horizon grows (fraction)
# noise_frac: random noise as fraction of level
# lag_skill: 0 = seasonal-naive (last-year copy), 1 = tracks trend perfectly
# submitter: who owns the model (attribution only; winners are tracked per series)
MODEL_SPECS = [
    ("Seasonal Naive", "Baseline", ["lag12"], 0.0, 0.03, 0.0, "sam"),
    ("Holt-Winters ETS", "ETS", ["trend", "seasonality"], 0.004, 0.05, 0.7, "ravi"),
    ("SARIMA", "SARIMA", ["ar", "seasonal_diff"], 0.002, 0.04, 0.85, "priya"),
    ("GBM (LightGBM)", "ML", ["lag1", "lag12", "calendar", "promo"], 0.0015, 0.035, 0.95, "lena"),
]


def make_truth() -> pd.DataFrame:
    dates = pd.date_range(START, END, freq="MS")
    rows = []
    for industry, pg in CATALOG:
        for region in REGIONS:
            base = RNG.uniform(800, 2000)
            trend = RNG.uniform(0.001, 0.004)          # monthly growth
            amp = RNG.uniform(0.15, 0.35)              # seasonal amplitude
            phase = RNG.uniform(0, 2 * np.pi)
            for i, d in enumerate(dates):
                seasonal = 1 + amp * np.sin(2 * np.pi * (d.month / 12) + phase)
                level = base * (1 + trend) ** i * seasonal
                noise = RNG.normal(1.0, 0.04)
                rows.append((industry, pg, region, d, max(0.0, level * noise)))
    df = pd.DataFrame(rows, columns=["industry", "product_group", "region", "date", "actual"])
    df["actual"] = df["actual"].round(1)
    return df


def make_forecast(truth: pd.DataFrame, industry: str, pg: str, region: str,
                  origin: pd.Timestamp, spec) -> pd.DataFrame:
    name, mtype, feats, bias_pm, noise_frac, lag_skill = spec[:6]
    s = truth[
        (truth["industry"] == industry)
        & (truth["product_group"] == pg)
        & (truth["region"] == region)
    ].set_index("date")["actual"]
    rows = []

    cols = ["origin", "date", "forecast", "sample", *QUANTILE_Z]

    def blank_quantiles() -> dict:
        return {q: np.nan for q in QUANTILE_Z}

    # In-sample fitted values over the training window before the origin.
    train_dates = pd.date_range(origin - pd.DateOffset(months=TRAIN_WINDOW),
                                origin, freq="MS")
    for d in train_dates:
        if d not in s.index:
            continue
        fitted = s[d] * RNG.normal(1.0, noise_frac * 0.6)
        rows.append({"origin": origin, "date": d, "forecast": round(fitted, 1),
                     "sample": "in", **blank_quantiles()})

    # Out-of-sample forecasts (point + prediction intervals), horizons 1..MAX_H.
    for h in range(1, MAX_H + 1):
        d = origin + pd.DateOffset(months=h)
        if d not in s.index:
            continue
        actual = s[d]
        lag = s.get(d - pd.DateOffset(months=12), actual)  # seasonal-naive anchor
        # Blend a pure seasonal-naive anchor with the true level by skill.
        signal = lag_skill * actual + (1 - lag_skill) * lag
        drift = 1 + bias_pm * h                            # grows with horizon
        fc = signal * drift * RNG.normal(1.0, noise_frac)
        # Intervals widen with horizon; better (lower-noise) models -> tighter.
        sigma = noise_frac * signal * drift * (1 + 0.04 * h)
        quants = {q: round(max(0.0, fc + z * sigma), 1) for q, z in QUANTILE_Z.items()}
        quants["q50"] = round(max(0.0, fc), 1)
        rows.append({"origin": origin, "date": d, "forecast": round(max(0.0, fc), 1),
                     "sample": "out", **quants})

    return pd.DataFrame(rows, columns=cols)


def slug(*parts: str) -> str:
    return "__".join(p.lower().replace(" ", "_").replace("(", "").replace(")", "")
                      for p in parts)


def main() -> None:
    GT_PATH.parent.mkdir(parents=True, exist_ok=True)
    truth = make_truth()
    truth.to_csv(GT_PATH, index=False)
    print(f"Wrote ground truth: {GT_PATH} ({len(truth)} rows)")

    origins = [pd.Timestamp(o) for o in ORIGINS]
    n = 0
    for industry, pg in CATALOG:
        for region in REGIONS:
            for spec in MODEL_SPECS:
                name, mtype, feats, submitter = spec[0], spec[1], spec[2], spec[6]
                fc = pd.concat(
                    [make_forecast(truth, industry, pg, region, o, spec) for o in origins],
                    ignore_index=True,
                )
                folder = SUB_DIR / slug(mtype, pg, region)
                folder.mkdir(parents=True, exist_ok=True)
                meta = {
                    "model_name": name,
                    "model_type": mtype,
                    "industry": industry,
                    "product_group": pg,
                    "region": region,
                    "features_used": feats,
                    "submitter": submitter,
                    "description": f"Dummy {name} forecast for {industry}/{pg}/{region}.",
                }
                (folder / "metadata.yaml").write_text(yaml.safe_dump(meta, sort_keys=False))
                fc.to_csv(folder / "forecasts.csv", index=False)
                n += 1
    print(f"Wrote {n} dummy submissions under {SUB_DIR}")


if __name__ == "__main__":
    main()
