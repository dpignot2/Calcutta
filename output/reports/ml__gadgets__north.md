# GBM (LightGBM)

**Series:** Consumer Electronics · Gadgets / North  
**Type:** ML  |  **Submitter:** lena  |  **Rank:** 2  |  ✅ beats baseline

| Metric | Value |
|---|---|
| Window WAPE% (13-15mo) | 1.86 [1.15–2.63] |
| Window skill vs naive | 70.3% |
| OOS WAPE% | 2.92 [2.72–3.13] |
| OOS skill vs naive | 48.2% |
| OOS MASE | 0.60 |
| OOS bias% | 1.68 |
| Stability (WAPE std) | 0.31 |
| Win rate vs field | 70% |
| OOS WQL% (intervals) | 1.05 |
| PI coverage% (nominal 80) | 92.22 |

## Accuracy by lead time

| Horizon (mo) | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 | 16 | 17 | 18 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| WAPE% | 2.3 | 3.7 | 1.7 | 4.1 | 1.9 | 2.2 | 2.0 | 3.3 | 2.3 | 4.1 | 3.1 | 4.8 | 1.8 | 3.8 | 2.4 | 3.5 | 2.5 | 3.0 |

## Plots
- Accuracy vs lead time: `plots/ConsumerElectronics__Gadgets__North__horizon_curves.png`
- All-origins window: `plots/ConsumerElectronics__Gadgets__North__window_all_origins.png`
