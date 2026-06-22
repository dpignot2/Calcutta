# Holt-Winters ETS

**Series:** Consumer Electronics · Widgets / North  
**Type:** ETS  |  **Submitter:** ravi  |  **Rank:** 4  |  ⚠️ below baseline

| Metric | Value |
|---|---|
| Window WAPE% (13-15mo) | 3.75 [2.21–5.35] |
| Window skill vs naive | 31.3% |
| OOS WAPE% | 4.81 [4.61–5.00] |
| OOS skill vs naive | -27.7% |
| OOS MASE | 1.31 |
| OOS bias% | 3.70 |
| Stability (WAPE std) | 0.29 |
| Win rate vs field | 5% |
| OOS WQL% (intervals) | 1.69 |
| PI coverage% (nominal 80) | 87.78 |

## Accuracy by lead time

| Horizon (mo) | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 | 16 | 17 | 18 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| WAPE% | 2.2 | 3.0 | 2.4 | 4.1 | 3.3 | 6.0 | 2.8 | 3.6 | 4.9 | 5.0 | 4.3 | 5.9 | 2.9 | 4.1 | 6.0 | 8.0 | 9.4 | 8.8 |

## Plots
- Accuracy vs lead time: `plots/ConsumerElectronics__Widgets__North__horizon_curves.png`
- All-origins window: `plots/ConsumerElectronics__Widgets__North__window_all_origins.png`
