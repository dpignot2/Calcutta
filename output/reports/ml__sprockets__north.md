# GBM (LightGBM)

**Series:** Industrial · Sprockets / North  
**Type:** ML  |  **Submitter:** lena  |  **Rank:** 2  |  ✅ beats baseline

| Metric | Value |
|---|---|
| Window WAPE% (13-15mo) | 1.76 [1.06–2.64] |
| Window skill vs naive | 78.1% |
| OOS WAPE% | 2.97 [2.65–3.30] |
| OOS skill vs naive | 56.5% |
| OOS MASE | 0.54 |
| OOS bias% | 0.36 |
| Stability (WAPE std) | 0.48 |
| Win rate vs field | 85% |
| OOS WQL% (intervals) | 1.06 |
| PI coverage% (nominal 80) | 92.22 |

## Accuracy by lead time

| Horizon (mo) | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 | 16 | 17 | 18 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| WAPE% | 1.8 | 1.3 | 3.5 | 4.1 | 2.8 | 1.3 | 4.6 | 3.3 | 3.1 | 3.6 | 2.5 | 3.5 | 3.9 | 2.8 | 2.9 | 2.2 | 3.0 | 3.3 |

## Plots
- Accuracy vs lead time: `plots/Industrial__Sprockets__North__horizon_curves.png`
- All-origins window: `plots/Industrial__Sprockets__North__window_all_origins.png`
