# SARIMA

**Series:** Consumer Electronics · Gadgets / South  
**Type:** SARIMA  |  **Submitter:** priya  |  **Rank:** 3  |  ✅ beats baseline

| Metric | Value |
|---|---|
| Window WAPE% (13-15mo) | 2.65 [1.41–3.70] |
| Window skill vs naive | 57.4% |
| OOS WAPE% | 3.02 [2.69–3.35] |
| OOS skill vs naive | 41.6% |
| OOS MASE | 0.63 |
| OOS bias% | 0.87 |
| Stability (WAPE std) | 0.49 |
| Win rate vs field | 65% |
| OOS WQL% (intervals) | 1.11 |
| PI coverage% (nominal 80) | 94.44 |

## Accuracy by lead time

| Horizon (mo) | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 | 16 | 17 | 18 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| WAPE% | 3.5 | 3.3 | 2.8 | 2.1 | 2.1 | 1.6 | 2.9 | 3.2 | 1.8 | 1.8 | 3.4 | 1.4 | 3.8 | 2.5 | 6.4 | 4.8 | 2.9 | 3.7 |

## Plots
- Accuracy vs lead time: `plots/ConsumerElectronics__Gadgets__South__horizon_curves.png`
- All-origins window: `plots/ConsumerElectronics__Gadgets__South__window_all_origins.png`
