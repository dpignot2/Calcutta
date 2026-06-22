# Holt-Winters ETS

**Series:** Industrial · Sprockets / North  
**Type:** ETS  |  **Submitter:** ravi  |  **Rank:** 5  |  ✅ beats baseline

| Metric | Value |
|---|---|
| Window WAPE% (13-15mo) | 4.33 [2.90–5.93] |
| Window skill vs naive | 46.3% |
| OOS WAPE% | 4.74 [4.50–4.98] |
| OOS skill vs naive | 30.5% |
| OOS MASE | 0.87 |
| OOS bias% | 1.80 |
| Stability (WAPE std) | 0.37 |
| Win rate vs field | 30% |
| OOS WQL% (intervals) | 1.63 |
| PI coverage% (nominal 80) | 88.89 |

## Accuracy by lead time

| Horizon (mo) | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 | 16 | 17 | 18 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| WAPE% | 2.7 | 2.4 | 4.3 | 4.0 | 4.2 | 4.2 | 5.6 | 3.3 | 6.5 | 2.9 | 5.0 | 7.8 | 6.7 | 6.7 | 3.6 | 4.2 | 6.7 | 4.2 |

## Plots
- Accuracy vs lead time: `plots/Industrial__Sprockets__North__horizon_curves.png`
- All-origins window: `plots/Industrial__Sprockets__North__window_all_origins.png`
