# Forecast Model Scoreboard

_Ranking weights — 13-15mo window 40%, out-of-sample 25%, stability 20%, interval quality (WQL) 15%. Lower is better for all error metrics; skill% and win% are higher-is-better._

Legend: **skill%** = improvement over a seasonal-naive baseline (>0 beats it); **win%** = average share of rivals beaten across origins; **vs next** ✓ = significantly ahead of the next model (window WAPE, bootstrap), ≈ = a statistical tie; 🤝 = ensemble benchmark.

## Consumer Electronics · Gadgets — North

| Rank | Model | Submitter | Window WAPE% | Skill | OOS WAPE% | Stab. | Win% | WQL% | Cov% | vs next | Status |
|---:|---|---|---|---:|---|---:|---:|---:|---:|:--:|---|
| 1 | Ensemble (median) | (benchmark) | 1.68 [0.85–2.53] | 73.0% | 2.30 [2.06–2.57] | 0.40 | 95% | 0.95 | 99 | ≈ | 🤝 benchmark |
| 2 | GBM (LightGBM) | lena | 1.86 [1.15–2.63] | 70.3% | 2.92 [2.72–3.13] | 0.31 | 70% | 1.05 | 92 | ≈ | ✅ beats baseline |
| 3 | SARIMA | priya | 1.91 [1.27–2.80] | 69.5% | 3.59 [3.03–4.08] | 0.81 | 50% | 1.24 | 88 | ≈ | ✅ beats baseline |
| 4 | Seasonal Naive | sam | 3.04 [1.38–4.86] | 51.3% | 5.36 [4.78–5.97] | 0.88 | 10% | 1.97 | 54 | ≈ | ✅ beats baseline |
| 5 | Holt-Winters ETS | ravi | 3.48 [1.76–5.56] | 44.3% | 4.71 [4.06–5.57] | 1.16 | 25% | 1.72 | 87 |  | ✅ beats baseline |

## Consumer Electronics · Gadgets — South

| Rank | Model | Submitter | Window WAPE% | Skill | OOS WAPE% | Stab. | Win% | WQL% | Cov% | vs next | Status |
|---:|---|---|---|---:|---|---:|---:|---:|---:|:--:|---|
| 1 | Ensemble (median) | (benchmark) | 1.83 [1.11–2.42] | 70.6% | 2.18 [1.92–2.45] | 0.40 | 95% | 0.91 | 99 | ✓ | 🤝 benchmark |
| 2 | GBM (LightGBM) | lena | 3.43 [2.59–4.14] | 44.9% | 3.02 [2.72–3.31] | 0.45 | 65% | 1.01 | 94 | ≈ | ✅ beats baseline |
| 3 | SARIMA | priya | 2.65 [1.41–3.70] | 57.4% | 3.02 [2.69–3.35] | 0.49 | 65% | 1.11 | 94 | ≈ | ✅ beats baseline |
| 4 | Seasonal Naive | sam | 4.16 [2.42–5.51] | 33.1% | 5.27 [4.90–5.62] | 0.53 | 15% | 1.89 | 54 | ≈ | ⚠️ below baseline |
| 5 | Holt-Winters ETS | ravi | 4.27 [3.02–5.65] | 31.3% | 5.09 [4.70–5.47] | 0.54 | 10% | 1.77 | 84 |  | ✅ beats baseline |

## Consumer Electronics · Widgets — North

| Rank | Model | Submitter | Window WAPE% | Skill | OOS WAPE% | Stab. | Win% | WQL% | Cov% | vs next | Status |
|---:|---|---|---|---:|---|---:|---:|---:|---:|:--:|---|
| 1 | Ensemble (median) | (benchmark) | 1.58 [0.56–2.70] | 71.1% | 2.37 [2.25–2.53] | 0.21 | 100% | 0.95 | 99 | ≈ | 🤝 benchmark |
| 2 | GBM (LightGBM) | lena | 2.23 [1.81–2.79] | 59.2% | 3.21 [3.03–3.39] | 0.28 | 75% | 1.13 | 86 | ≈ | ✅ beats baseline |
| 3 | SARIMA | priya | 3.02 [2.23–3.70] | 44.7% | 3.83 [3.53–4.13] | 0.47 | 40% | 1.32 | 84 | ≈ | ⚠️ below baseline |
| 4 | Holt-Winters ETS | ravi | 3.75 [2.21–5.35] | 31.3% | 4.81 [4.61–5.00] | 0.29 | 5% | 1.69 | 88 | ≈ | ⚠️ below baseline |
| 5 | Seasonal Naive | sam | 4.05 [1.58–6.28] | 25.8% | 4.34 [3.99–4.62] | 0.50 | 30% | 1.54 | 64 |  | ⚠️ below baseline |

## Consumer Electronics · Widgets — South

| Rank | Model | Submitter | Window WAPE% | Skill | OOS WAPE% | Stab. | Win% | WQL% | Cov% | vs next | Status |
|---:|---|---|---|---:|---|---:|---:|---:|---:|:--:|---|
| 1 | Ensemble (median) | (benchmark) | 1.76 [1.00–2.71] | 72.4% | 2.59 [2.48–2.71] | 0.17 | 95% | 0.98 | 98 | ≈ | 🤝 benchmark |
| 2 | GBM (LightGBM) | lena | 2.21 [0.62–4.27] | 65.4% | 3.23 [2.95–3.52] | 0.41 | 60% | 1.14 | 91 | ≈ | ✅ beats baseline |
| 3 | SARIMA | priya | 2.89 [1.98–4.28] | 54.7% | 3.32 [3.07–3.54] | 0.36 | 70% | 1.20 | 93 | ≈ | ✅ beats baseline |
| 4 | Seasonal Naive | sam | 3.48 [1.77–5.42] | 45.5% | 5.86 [5.39–6.32] | 0.68 | 10% | 2.18 | 47 | ≈ | ✅ beats baseline |
| 5 | Holt-Winters ETS | ravi | 3.64 [1.65–6.03] | 43.0% | 5.46 [4.85–6.05] | 0.91 | 15% | 1.79 | 84 |  | ✅ beats baseline |

## Industrial · Sprockets — North

| Rank | Model | Submitter | Window WAPE% | Skill | OOS WAPE% | Stab. | Win% | WQL% | Cov% | vs next | Status |
|---:|---|---|---|---:|---|---:|---:|---:|---:|:--:|---|
| 1 | Ensemble (median) | (benchmark) | 0.95 [0.30–1.65] | 88.2% | 2.78 [2.32–3.27] | 0.72 | 90% | 1.05 | 98 | ✓ | 🤝 benchmark |
| 2 | GBM (LightGBM) | lena | 1.76 [1.06–2.64] | 78.1% | 2.97 [2.65–3.30] | 0.48 | 85% | 1.06 | 92 | ≈ | ✅ beats baseline |
| 3 | Seasonal Naive | sam | 2.58 [1.06–4.18] | 67.9% | 6.76 [6.50–7.00] | 0.38 | 0% | 2.56 | 40 | ≈ | ✅ beats baseline |
| 4 | SARIMA | priya | 2.79 [1.59–4.16] | 65.4% | 3.78 [3.16–4.45] | 0.98 | 45% | 1.33 | 90 | ✓ | ✅ beats baseline |
| 5 | Holt-Winters ETS | ravi | 4.33 [2.90–5.93] | 46.3% | 4.74 [4.50–4.98] | 0.37 | 30% | 1.63 | 89 |  | ✅ beats baseline |

## Industrial · Sprockets — South

| Rank | Model | Submitter | Window WAPE% | Skill | OOS WAPE% | Stab. | Win% | WQL% | Cov% | vs next | Status |
|---:|---|---|---|---:|---|---:|---:|---:|---:|:--:|---|
| 1 | Ensemble (median) | (benchmark) | 1.56 [0.69–2.41] | 77.4% | 2.68 [2.47–2.89] | 0.30 | 95% | 1.01 | 97 | ≈ | 🤝 benchmark |
| 2 | GBM (LightGBM) | lena | 2.14 [1.09–3.63] | 68.9% | 3.45 [3.16–3.77] | 0.45 | 65% | 1.17 | 88 | ≈ | ✅ beats baseline |
| 3 | SARIMA | priya | 2.60 [1.57–3.72] | 62.3% | 3.42 [3.13–3.78] | 0.51 | 65% | 1.20 | 93 | ✓ | ✅ beats baseline |
| 4 | Holt-Winters ETS | ravi | 4.58 [2.66–6.20] | 33.5% | 5.63 [5.28–5.97] | 0.51 | 15% | 1.84 | 81 | ≈ | ✅ beats baseline |
| 5 | Seasonal Naive | sam | 4.78 [3.54–6.18] | 30.6% | 5.82 [5.51–6.13] | 0.52 | 10% | 2.15 | 52 |  | ✅ beats baseline |


---

# Champions — by product group / region

## 🏆 New champions this run

- **Consumer Electronics · Gadgets · North**: GBM (LightGBM) (lena) is the first champion (window WAPE 1.86%).
- **Consumer Electronics · Gadgets · South**: GBM (LightGBM) (lena) is the first champion (window WAPE 3.43%).
- **Consumer Electronics · Widgets · North**: GBM (LightGBM) (lena) is the first champion (window WAPE 2.23%).
- **Consumer Electronics · Widgets · South**: GBM (LightGBM) (lena) is the first champion (window WAPE 2.21%).
- **Industrial · Sprockets · North**: GBM (LightGBM) (lena) is the first champion (window WAPE 1.76%).
- **Industrial · Sprockets · South**: GBM (LightGBM) (lena) is the first champion (window WAPE 2.14%).

## Current champions

| Series | Champion | Submitter | Window WAPE% | Holding since |
|---|---|---|---:|---|
| Consumer Electronics · Gadgets · North | GBM (LightGBM) | lena | 1.86 | demo-run-1 |
| Consumer Electronics · Gadgets · South | GBM (LightGBM) | lena | 3.43 | demo-run-1 |
| Consumer Electronics · Widgets · North | GBM (LightGBM) | lena | 2.23 | demo-run-1 |
| Consumer Electronics · Widgets · South | GBM (LightGBM) | lena | 2.21 | demo-run-1 |
| Industrial · Sprockets · North | GBM (LightGBM) | lena | 1.76 | demo-run-1 |
| Industrial · Sprockets · South | GBM (LightGBM) | lena | 2.14 | demo-run-1 |
