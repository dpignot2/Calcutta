# Seasonal Naive

**Series:** Industrial · Sprockets / North  
**Type:** Baseline  |  **Submitter:** sam  |  **Rank:** 3  |  ✅ beats baseline

| Metric | Value |
|---|---|
| Window WAPE% (13-15mo) | 2.58 [1.06–4.18] |
| Window skill vs naive | 67.9% |
| OOS WAPE% | 6.76 [6.50–7.00] |
| OOS skill vs naive | 1.0% |
| OOS MASE | 1.23 |
| OOS bias% | -3.27 |
| Stability (WAPE std) | 0.38 |
| Win rate vs field | 0% |
| OOS WQL% (intervals) | 2.56 |
| PI coverage% (nominal 80) | 40.00 |

## Accuracy by lead time

| Horizon (mo) | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 | 16 | 17 | 18 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| WAPE% | 6.2 | 3.5 | 8.9 | 7.5 | 3.8 | 9.7 | 5.0 | 5.7 | 7.2 | 8.9 | 5.1 | 8.7 | 7.5 | 5.5 | 5.3 | 8.6 | 6.7 | 7.9 |

## Plots
- Accuracy vs lead time: `plots/Industrial__Sprockets__North__horizon_curves.png`
- All-origins window: `plots/Industrial__Sprockets__North__window_all_origins.png`
