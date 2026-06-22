# Seasonal Naive

**Series:** Consumer Electronics · Gadgets / North  
**Type:** Baseline  |  **Submitter:** sam  |  **Rank:** 4  |  ✅ beats baseline

| Metric | Value |
|---|---|
| Window WAPE% (13-15mo) | 3.04 [1.38–4.86] |
| Window skill vs naive | 51.3% |
| OOS WAPE% | 5.36 [4.78–5.97] |
| OOS skill vs naive | 4.9% |
| OOS MASE | 1.10 |
| OOS bias% | -2.82 |
| Stability (WAPE std) | 0.88 |
| Win rate vs field | 10% |
| OOS WQL% (intervals) | 1.97 |
| PI coverage% (nominal 80) | 54.44 |

## Accuracy by lead time

| Horizon (mo) | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 | 16 | 17 | 18 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| WAPE% | 4.9 | 6.8 | 5.4 | 6.1 | 5.3 | 6.7 | 6.0 | 5.1 | 3.4 | 5.7 | 6.7 | 2.7 | 6.1 | 8.9 | 3.9 | 3.4 | 6.0 | 3.3 |

## Plots
- Accuracy vs lead time: `plots/ConsumerElectronics__Gadgets__North__horizon_curves.png`
- All-origins window: `plots/ConsumerElectronics__Gadgets__North__window_all_origins.png`
