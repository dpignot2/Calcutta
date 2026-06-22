# GBM (LightGBM)

**Series:** Consumer Electronics · Gadgets / South  
**Type:** ML  |  **Submitter:** lena  |  **Rank:** 2  |  ✅ beats baseline

| Metric | Value |
|---|---|
| Window WAPE% (13-15mo) | 3.43 [2.59–4.14] |
| Window skill vs naive | 44.9% |
| OOS WAPE% | 3.02 [2.72–3.31] |
| OOS skill vs naive | 41.6% |
| OOS MASE | 0.63 |
| OOS bias% | 1.56 |
| Stability (WAPE std) | 0.45 |
| Win rate vs field | 65% |
| OOS WQL% (intervals) | 1.01 |
| PI coverage% (nominal 80) | 94.44 |

## Accuracy by lead time

| Horizon (mo) | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 | 16 | 17 | 18 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| WAPE% | 1.2 | 1.4 | 2.2 | 2.2 | 3.6 | 1.9 | 2.8 | 3.0 | 4.2 | 2.9 | 2.1 | 3.8 | 4.6 | 2.4 | 3.5 | 3.0 | 4.4 | 5.3 |

## Plots
- Accuracy vs lead time: `plots/ConsumerElectronics__Gadgets__South__horizon_curves.png`
- All-origins window: `plots/ConsumerElectronics__Gadgets__South__window_all_origins.png`
