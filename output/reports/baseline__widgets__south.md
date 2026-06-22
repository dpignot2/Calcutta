# Seasonal Naive

**Series:** Consumer Electronics · Widgets / South  
**Type:** Baseline  |  **Submitter:** sam  |  **Rank:** 4  |  ✅ beats baseline

| Metric | Value |
|---|---|
| Window WAPE% (13-15mo) | 3.48 [1.77–5.42] |
| Window skill vs naive | 45.5% |
| OOS WAPE% | 5.86 [5.39–6.32] |
| OOS skill vs naive | 2.4% |
| OOS MASE | 1.15 |
| OOS bias% | -4.22 |
| Stability (WAPE std) | 0.68 |
| Win rate vs field | 10% |
| OOS WQL% (intervals) | 2.18 |
| PI coverage% (nominal 80) | 46.67 |

## Accuracy by lead time

| Horizon (mo) | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 | 16 | 17 | 18 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| WAPE% | 7.7 | 5.8 | 8.2 | 6.6 | 6.2 | 3.2 | 5.5 | 3.5 | 4.4 | 6.2 | 6.6 | 8.0 | 6.2 | 3.9 | 3.6 | 6.4 | 6.0 | 7.0 |

## Plots
- Accuracy vs lead time: `plots/ConsumerElectronics__Widgets__South__horizon_curves.png`
- All-origins window: `plots/ConsumerElectronics__Widgets__South__window_all_origins.png`
