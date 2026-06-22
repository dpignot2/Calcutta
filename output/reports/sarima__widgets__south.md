# SARIMA

**Series:** Consumer Electronics · Widgets / South  
**Type:** SARIMA  |  **Submitter:** priya  |  **Rank:** 3  |  ✅ beats baseline

| Metric | Value |
|---|---|
| Window WAPE% (13-15mo) | 2.89 [1.98–4.28] |
| Window skill vs naive | 54.7% |
| OOS WAPE% | 3.32 [3.07–3.54] |
| OOS skill vs naive | 44.7% |
| OOS MASE | 0.65 |
| OOS bias% | 1.26 |
| Stability (WAPE std) | 0.36 |
| Win rate vs field | 70% |
| OOS WQL% (intervals) | 1.20 |
| PI coverage% (nominal 80) | 93.33 |

## Accuracy by lead time

| Horizon (mo) | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 | 16 | 17 | 18 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| WAPE% | 2.7 | 2.5 | 3.1 | 2.6 | 1.7 | 3.1 | 2.8 | 2.9 | 3.6 | 3.6 | 5.5 | 3.9 | 2.6 | 4.4 | 3.1 | 6.8 | 2.5 | 1.9 |

## Plots
- Accuracy vs lead time: `plots/ConsumerElectronics__Widgets__South__horizon_curves.png`
- All-origins window: `plots/ConsumerElectronics__Widgets__South__window_all_origins.png`
