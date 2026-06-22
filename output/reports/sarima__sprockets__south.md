# SARIMA

**Series:** Industrial · Sprockets / South  
**Type:** SARIMA  |  **Submitter:** priya  |  **Rank:** 3  |  ✅ beats baseline

| Metric | Value |
|---|---|
| Window WAPE% (13-15mo) | 2.60 [1.57–3.72] |
| Window skill vs naive | 62.3% |
| OOS WAPE% | 3.42 [3.13–3.78] |
| OOS skill vs naive | 41.2% |
| OOS MASE | 0.72 |
| OOS bias% | 1.80 |
| Stability (WAPE std) | 0.51 |
| Win rate vs field | 65% |
| OOS WQL% (intervals) | 1.20 |
| PI coverage% (nominal 80) | 93.33 |

## Accuracy by lead time

| Horizon (mo) | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 | 16 | 17 | 18 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| WAPE% | 2.8 | 2.0 | 3.5 | 1.0 | 3.2 | 4.4 | 2.3 | 4.0 | 5.6 | 3.5 | 3.4 | 3.1 | 2.2 | 4.7 | 3.4 | 2.8 | 3.9 | 5.9 |

## Plots
- Accuracy vs lead time: `plots/Industrial__Sprockets__South__horizon_curves.png`
- All-origins window: `plots/Industrial__Sprockets__South__window_all_origins.png`
