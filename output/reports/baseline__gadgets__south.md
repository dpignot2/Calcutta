# Seasonal Naive

**Series:** Consumer Electronics · Gadgets / South  
**Type:** Baseline  |  **Submitter:** sam  |  **Rank:** 4  |  ⚠️ below baseline

| Metric | Value |
|---|---|
| Window WAPE% (13-15mo) | 4.16 [2.42–5.51] |
| Window skill vs naive | 33.1% |
| OOS WAPE% | 5.27 [4.90–5.62] |
| OOS skill vs naive | -1.8% |
| OOS MASE | 1.10 |
| OOS bias% | -3.91 |
| Stability (WAPE std) | 0.53 |
| Win rate vs field | 15% |
| OOS WQL% (intervals) | 1.89 |
| PI coverage% (nominal 80) | 54.44 |

## Accuracy by lead time

| Horizon (mo) | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 | 16 | 17 | 18 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| WAPE% | 4.7 | 5.4 | 3.1 | 5.6 | 3.9 | 6.9 | 4.6 | 2.9 | 4.8 | 4.9 | 5.0 | 7.1 | 7.0 | 3.0 | 3.5 | 8.1 | 6.5 | 7.8 |

## Plots
- Accuracy vs lead time: `plots/ConsumerElectronics__Gadgets__South__horizon_curves.png`
- All-origins window: `plots/ConsumerElectronics__Gadgets__South__window_all_origins.png`
