# Holt-Winters ETS

**Series:** Consumer Electronics · Widgets / South  
**Type:** ETS  |  **Submitter:** ravi  |  **Rank:** 5  |  ✅ beats baseline

| Metric | Value |
|---|---|
| Window WAPE% (13-15mo) | 3.64 [1.65–6.03] |
| Window skill vs naive | 43.0% |
| OOS WAPE% | 5.46 [4.85–6.05] |
| OOS skill vs naive | 9.0% |
| OOS MASE | 1.07 |
| OOS bias% | 2.28 |
| Stability (WAPE std) | 0.91 |
| Win rate vs field | 15% |
| OOS WQL% (intervals) | 1.79 |
| PI coverage% (nominal 80) | 84.44 |

## Accuracy by lead time

| Horizon (mo) | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 | 16 | 17 | 18 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| WAPE% | 5.3 | 3.7 | 3.5 | 4.2 | 6.9 | 3.7 | 4.8 | 4.4 | 7.4 | 3.9 | 6.0 | 6.0 | 3.4 | 5.9 | 5.7 | 10.6 | 5.1 | 7.9 |

## Plots
- Accuracy vs lead time: `plots/ConsumerElectronics__Widgets__South__horizon_curves.png`
- All-origins window: `plots/ConsumerElectronics__Widgets__South__window_all_origins.png`
