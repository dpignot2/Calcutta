# Seasonal Naive

**Series:** Industrial · Sprockets / South  
**Type:** Baseline  |  **Submitter:** sam  |  **Rank:** 5  |  ✅ beats baseline

| Metric | Value |
|---|---|
| Window WAPE% (13-15mo) | 4.78 [3.54–6.18] |
| Window skill vs naive | 30.6% |
| OOS WAPE% | 5.82 [5.51–6.13] |
| OOS skill vs naive | 0.1% |
| OOS MASE | 1.23 |
| OOS bias% | -2.83 |
| Stability (WAPE std) | 0.52 |
| Win rate vs field | 10% |
| OOS WQL% (intervals) | 2.15 |
| PI coverage% (nominal 80) | 52.22 |

## Accuracy by lead time

| Horizon (mo) | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 | 16 | 17 | 18 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| WAPE% | 6.8 | 8.7 | 9.1 | 6.0 | 4.6 | 3.9 | 5.7 | 9.0 | 5.6 | 2.2 | 3.7 | 6.9 | 5.8 | 5.4 | 7.5 | 3.2 | 4.7 | 6.3 |

## Plots
- Accuracy vs lead time: `plots/Industrial__Sprockets__South__horizon_curves.png`
- All-origins window: `plots/Industrial__Sprockets__South__window_all_origins.png`
