# Holt-Winters ETS

**Series:** Consumer Electronics · Gadgets / North  
**Type:** ETS  |  **Submitter:** ravi  |  **Rank:** 5  |  ✅ beats baseline

| Metric | Value |
|---|---|
| Window WAPE% (13-15mo) | 3.48 [1.76–5.56] |
| Window skill vs naive | 44.3% |
| OOS WAPE% | 4.71 [4.06–5.57] |
| OOS skill vs naive | 16.6% |
| OOS MASE | 0.97 |
| OOS bias% | 2.69 |
| Stability (WAPE std) | 1.16 |
| Win rate vs field | 25% |
| OOS WQL% (intervals) | 1.72 |
| PI coverage% (nominal 80) | 86.67 |

## Accuracy by lead time

| Horizon (mo) | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 | 16 | 17 | 18 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| WAPE% | 2.0 | 3.0 | 3.5 | 3.0 | 5.1 | 5.3 | 5.8 | 3.6 | 5.1 | 4.9 | 4.0 | 3.0 | 3.4 | 6.6 | 2.9 | 4.5 | 6.4 | 13.4 |

## Plots
- Accuracy vs lead time: `plots/ConsumerElectronics__Gadgets__North__horizon_curves.png`
- All-origins window: `plots/ConsumerElectronics__Gadgets__North__window_all_origins.png`
