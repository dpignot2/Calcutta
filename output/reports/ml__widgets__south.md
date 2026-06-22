# GBM (LightGBM)

**Series:** Consumer Electronics · Widgets / South  
**Type:** ML  |  **Submitter:** lena  |  **Rank:** 2  |  ✅ beats baseline

| Metric | Value |
|---|---|
| Window WAPE% (13-15mo) | 2.21 [0.62–4.27] |
| Window skill vs naive | 65.4% |
| OOS WAPE% | 3.23 [2.95–3.52] |
| OOS skill vs naive | 46.2% |
| OOS MASE | 0.63 |
| OOS bias% | 1.50 |
| Stability (WAPE std) | 0.41 |
| Win rate vs field | 60% |
| OOS WQL% (intervals) | 1.14 |
| PI coverage% (nominal 80) | 91.11 |

## Accuracy by lead time

| Horizon (mo) | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 | 16 | 17 | 18 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| WAPE% | 1.9 | 2.2 | 3.9 | 2.5 | 4.3 | 2.2 | 1.5 | 3.0 | 3.5 | 2.9 | 3.5 | 6.3 | 3.2 | 3.2 | 3.7 | 1.9 | 4.2 | 4.0 |

## Plots
- Accuracy vs lead time: `plots/ConsumerElectronics__Widgets__South__horizon_curves.png`
- All-origins window: `plots/ConsumerElectronics__Widgets__South__window_all_origins.png`
