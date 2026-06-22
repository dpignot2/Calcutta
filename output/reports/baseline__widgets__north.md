# Seasonal Naive

**Series:** Consumer Electronics · Widgets / North  
**Type:** Baseline  |  **Submitter:** sam  |  **Rank:** 5  |  ⚠️ below baseline

| Metric | Value |
|---|---|
| Window WAPE% (13-15mo) | 4.05 [1.58–6.28] |
| Window skill vs naive | 25.8% |
| OOS WAPE% | 4.34 [3.99–4.62] |
| OOS skill vs naive | -15.4% |
| OOS MASE | 1.18 |
| OOS bias% | -2.72 |
| Stability (WAPE std) | 0.50 |
| Win rate vs field | 30% |
| OOS WQL% (intervals) | 1.54 |
| PI coverage% (nominal 80) | 64.44 |

## Accuracy by lead time

| Horizon (mo) | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 | 16 | 17 | 18 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| WAPE% | 5.0 | 4.4 | 7.0 | 3.1 | 2.5 | 2.4 | 6.8 | 4.0 | 4.5 | 4.6 | 2.3 | 4.1 | 6.2 | 5.0 | 6.1 | 2.8 | 3.8 | 3.5 |

## Plots
- Accuracy vs lead time: `plots/ConsumerElectronics__Widgets__North__horizon_curves.png`
- All-origins window: `plots/ConsumerElectronics__Widgets__North__window_all_origins.png`
