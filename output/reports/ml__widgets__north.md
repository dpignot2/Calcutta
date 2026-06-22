# GBM (LightGBM)

**Series:** Consumer Electronics · Widgets / North  
**Type:** ML  |  **Submitter:** lena  |  **Rank:** 2  |  ✅ beats baseline

| Metric | Value |
|---|---|
| Window WAPE% (13-15mo) | 2.23 [1.81–2.79] |
| Window skill vs naive | 59.2% |
| OOS WAPE% | 3.21 [3.03–3.39] |
| OOS skill vs naive | 14.7% |
| OOS MASE | 0.87 |
| OOS bias% | 0.61 |
| Stability (WAPE std) | 0.28 |
| Win rate vs field | 75% |
| OOS WQL% (intervals) | 1.13 |
| PI coverage% (nominal 80) | 85.56 |

## Accuracy by lead time

| Horizon (mo) | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 | 16 | 17 | 18 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| WAPE% | 2.4 | 3.0 | 3.8 | 3.0 | 2.4 | 3.6 | 3.3 | 1.5 | 4.3 | 4.0 | 2.5 | 1.9 | 4.3 | 3.1 | 4.5 | 4.1 | 4.1 | 2.1 |

## Plots
- Accuracy vs lead time: `plots/ConsumerElectronics__Widgets__North__horizon_curves.png`
- All-origins window: `plots/ConsumerElectronics__Widgets__North__window_all_origins.png`
