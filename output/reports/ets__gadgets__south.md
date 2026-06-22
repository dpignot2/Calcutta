# Holt-Winters ETS

**Series:** Consumer Electronics · Gadgets / South  
**Type:** ETS  |  **Submitter:** ravi  |  **Rank:** 5  |  ✅ beats baseline

| Metric | Value |
|---|---|
| Window WAPE% (13-15mo) | 4.27 [3.02–5.65] |
| Window skill vs naive | 31.3% |
| OOS WAPE% | 5.09 [4.70–5.47] |
| OOS skill vs naive | 1.5% |
| OOS MASE | 1.06 |
| OOS bias% | 3.17 |
| Stability (WAPE std) | 0.54 |
| Win rate vs field | 10% |
| OOS WQL% (intervals) | 1.77 |
| PI coverage% (nominal 80) | 84.44 |

## Accuracy by lead time

| Horizon (mo) | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 | 16 | 17 | 18 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| WAPE% | 4.8 | 2.3 | 2.7 | 2.3 | 5.3 | 5.0 | 5.0 | 6.9 | 4.2 | 3.3 | 7.7 | 3.6 | 6.2 | 5.0 | 7.2 | 4.7 | 8.4 | 6.9 |

## Plots
- Accuracy vs lead time: `plots/ConsumerElectronics__Gadgets__South__horizon_curves.png`
- All-origins window: `plots/ConsumerElectronics__Gadgets__South__window_all_origins.png`
