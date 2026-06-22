# GBM (LightGBM)

**Series:** Industrial · Sprockets / South  
**Type:** ML  |  **Submitter:** lena  |  **Rank:** 2  |  ✅ beats baseline

| Metric | Value |
|---|---|
| Window WAPE% (13-15mo) | 2.14 [1.09–3.63] |
| Window skill vs naive | 68.9% |
| OOS WAPE% | 3.45 [3.16–3.77] |
| OOS skill vs naive | 40.8% |
| OOS MASE | 0.73 |
| OOS bias% | 1.44 |
| Stability (WAPE std) | 0.45 |
| Win rate vs field | 65% |
| OOS WQL% (intervals) | 1.17 |
| PI coverage% (nominal 80) | 87.78 |

## Accuracy by lead time

| Horizon (mo) | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 | 16 | 17 | 18 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| WAPE% | 1.2 | 2.3 | 3.9 | 3.6 | 3.5 | 4.6 | 3.8 | 3.1 | 3.1 | 1.3 | 3.5 | 3.2 | 2.6 | 5.4 | 4.1 | 2.9 | 5.0 | 4.6 |

## Plots
- Accuracy vs lead time: `plots/Industrial__Sprockets__South__horizon_curves.png`
- All-origins window: `plots/Industrial__Sprockets__South__window_all_origins.png`
