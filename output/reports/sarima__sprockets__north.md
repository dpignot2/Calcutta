# SARIMA

**Series:** Industrial · Sprockets / North  
**Type:** SARIMA  |  **Submitter:** priya  |  **Rank:** 4  |  ✅ beats baseline

| Metric | Value |
|---|---|
| Window WAPE% (13-15mo) | 2.79 [1.59–4.16] |
| Window skill vs naive | 65.4% |
| OOS WAPE% | 3.78 [3.16–4.45] |
| OOS skill vs naive | 44.6% |
| OOS MASE | 0.69 |
| OOS bias% | 1.38 |
| Stability (WAPE std) | 0.98 |
| Win rate vs field | 45% |
| OOS WQL% (intervals) | 1.33 |
| PI coverage% (nominal 80) | 90.00 |

## Accuracy by lead time

| Horizon (mo) | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 | 16 | 17 | 18 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| WAPE% | 3.5 | 2.9 | 4.6 | 1.6 | 2.5 | 2.1 | 2.1 | 2.6 | 3.4 | 4.5 | 4.0 | 5.4 | 4.3 | 3.6 | 4.9 | 4.6 | 5.0 | 6.0 |

## Plots
- Accuracy vs lead time: `plots/Industrial__Sprockets__North__horizon_curves.png`
- All-origins window: `plots/Industrial__Sprockets__North__window_all_origins.png`
