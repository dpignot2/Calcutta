# SARIMA

**Series:** Consumer Electronics · Gadgets / North  
**Type:** SARIMA  |  **Submitter:** priya  |  **Rank:** 3  |  ✅ beats baseline

| Metric | Value |
|---|---|
| Window WAPE% (13-15mo) | 1.91 [1.27–2.80] |
| Window skill vs naive | 69.5% |
| OOS WAPE% | 3.59 [3.03–4.08] |
| OOS skill vs naive | 36.3% |
| OOS MASE | 0.74 |
| OOS bias% | 1.41 |
| Stability (WAPE std) | 0.81 |
| Win rate vs field | 50% |
| OOS WQL% (intervals) | 1.24 |
| PI coverage% (nominal 80) | 87.78 |

## Accuracy by lead time

| Horizon (mo) | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 | 16 | 17 | 18 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| WAPE% | 2.6 | 3.3 | 2.7 | 3.7 | 3.3 | 4.3 | 4.6 | 3.4 | 4.4 | 2.5 | 3.6 | 4.9 | 2.0 | 2.4 | 3.3 | 4.5 | 5.2 | 4.5 |

## Plots
- Accuracy vs lead time: `plots/ConsumerElectronics__Gadgets__North__horizon_curves.png`
- All-origins window: `plots/ConsumerElectronics__Gadgets__North__window_all_origins.png`
