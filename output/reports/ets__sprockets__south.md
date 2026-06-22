# Holt-Winters ETS

**Series:** Industrial · Sprockets / South  
**Type:** ETS  |  **Submitter:** ravi  |  **Rank:** 4  |  ✅ beats baseline

| Metric | Value |
|---|---|
| Window WAPE% (13-15mo) | 4.58 [2.66–6.20] |
| Window skill vs naive | 33.5% |
| OOS WAPE% | 5.63 [5.28–5.97] |
| OOS skill vs naive | 3.3% |
| OOS MASE | 1.19 |
| OOS bias% | 3.28 |
| Stability (WAPE std) | 0.51 |
| Win rate vs field | 15% |
| OOS WQL% (intervals) | 1.84 |
| PI coverage% (nominal 80) | 81.11 |

## Accuracy by lead time

| Horizon (mo) | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 | 16 | 17 | 18 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| WAPE% | 6.4 | 5.3 | 4.5 | 5.1 | 4.2 | 5.3 | 2.5 | 3.9 | 4.0 | 10.3 | 7.6 | 4.6 | 2.5 | 7.4 | 6.8 | 6.6 | 7.4 | 6.8 |

## Plots
- Accuracy vs lead time: `plots/Industrial__Sprockets__South__horizon_curves.png`
- All-origins window: `plots/Industrial__Sprockets__South__window_all_origins.png`
