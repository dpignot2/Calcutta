# Forecast Model Scoreboard

A scoring & comparison tool for time-series **demand** models. Your team commits
their model's forecasts to a branch; CI scores every submission against ground
truth and publishes a **leaderboard** (best → worst) per *product group × region*,
plus overlay plots of the top models versus the actuals.

It is built around the priorities you set:

1. **13-15 month cumulative product-group demand** — the most important metric.
2. **Out-of-sample accuracy** — second.
3. **Consistency across many origins** — third.

---

## Quick start

```bash
pip install -r requirements.txt

# 1. (demo) generate dummy ground truth + example submissions
python scripts/generate_dummy_data.py

# 2. score everything -> writes output/leaderboard.md, .csv and plots
python scripts/run_scoring.py

# 3. explore interactively
streamlit run dashboard/app.py
```

Replace `data/ground_truth/actuals.csv` with your real actuals and drop real
models under `submissions/` — nothing else changes.

---

## How submissions work

One folder per model under `submissions/` (see
[`submissions/README.md`](submissions/README.md)):

```
submissions/<model_id>/
  metadata.yaml   # model_name, model_type, product_group, region, features_used
  forecasts.csv   # origin, date, forecast, sample  (in | out)
```

A model provides forecasts from **several origins**; for each origin it supplies
in-sample fitted values (`date <= origin`) and out-of-sample forecasts
(`date > origin`). The **horizon** (months from origin) is derived. Forecasts are
joined to ground truth on `product_group + region + date`.

When someone pushes a submission, the GitHub Action
([`.github/workflows/score.yml`](.github/workflows/score.yml)) re-scores
everything, updates `output/leaderboard.md`, regenerates the plots, and uploads
them as build artifacts. The leaderboard also appears in the Action's run summary.

---

## The metrics — and why these

### The special metric: 13-15 month cumulative demand (weighted highest)
For each origin we sum the forecast over horizons **13, 14, 15** and compare it
to the actual sum over the same window:

- **Window WAPE%** — pooled `Σ|forecast_sum − actual_sum| / Σ actual_sum` across
  origins. The headline accuracy number for the window.
- **Window Bias%** — signed version; tells you if the window total is
  systematically over- or under-forecast (critical for planning/inventory).

We score the **sum** over the window (not each month) because that cumulative
total is what matters for lead-time planning, and summing cancels month-to-month
noise so the metric reflects whether the *total* lands.

### Is "MAPE aggregated over all origins" good? Short answer: no — use WAPE/MASE.

MAPE has real problems for demand data:
- **Undefined / explodes** when actuals are zero or tiny (common in demand).
- **Asymmetric** — it punishes over-forecasting more than under-forecasting, so
  optimising MAPE quietly biases models *low*.
- **Equal-weights every point**, so a tiny-volume month can dominate the average.

Better, and what this tool ranks on:

| Metric | What it is | Why it's here |
|---|---|---|
| **WAPE / wMAPE** *(primary)* | `Σ|A−F| / Σ|A|` | Volume-weighted, defined at zeros, hard to game. The robust replacement for MAPE. |
| **MASE** | MAE ÷ in-sample seasonal-naive MAE | Scale-free, comparable across products/regions; <1 means "beats seasonal naive". (M4 standard.) |
| **RMSSE** | scaled RMSE | Like MASE but penalises large misses; M5 competition metric. |
| **Bias (signed WAPE)** | `Σ(F−A) / Σ|A|` | Accuracy alone hides systematic over/under-forecasting — track it separately. |
| **sMAPE** | bounded symmetric % error | Kept for familiarity; bounded in [0, 200]. |
| **MAPE** | classic % error | Reported for continuity, **not** used in ranking. |

**On aggregating over origins:** don't reduce to a single mean and stop. Accuracy
degrades with horizon and varies by origin, so we also measure **stability** —
the standard deviation of out-of-sample WAPE across origins. A model that is
usually great but occasionally terrible is risky; this surfaces that.

### Probabilistic forecasts: pinball loss / WQL (optional)
If a submission includes quantile columns (`q10`, `q50`, `q90`, … — see
[`submissions/README.md`](submissions/README.md)), it is also scored on its
**prediction intervals**:

- **Pinball loss** (a.k.a. quantile loss) scores each quantile: it penalises
  under-forecasting at weight `tau` and over-forecasting at `1−tau`, so it is
  minimised by an honestly-calibrated quantile. (At `tau=0.5` it's just ½·MAE.)
- **OOS WQL%** — weighted quantile loss: the mean pinball loss across the
  submitted quantiles, normalised by mean demand so it's comparable across
  series. This is the M5-Uncertainty competition's headline metric.
- **PI coverage%** — the share of actuals that fell inside the widest submitted
  interval. Compare to its nominal level (e.g. P10-P90 → 80%); far below means
  intervals are too tight, far above means too wide.

These are **reported but not part of the default rank** (your priorities were
window > out-of-sample > stability). Point-only submissions are unaffected.
The dashboard draws a **fan chart** of the top model's intervals; CI saves one
per origin as `output/plots/<group>__<region>__fan_<origin>.png`.

### How the ranking is built
Within each *product group × region*, models are ranked on three pillars, each
turned into a **rank** (1 = best) so different scales combine fairly:

```
composite = 0.50 · rank(Window WAPE)      # 13-15 month window  (most important)
          + 0.30 · rank(OOS WAPE)         # out-of-sample accuracy
          + 0.20 · rank(OOS WAPE std)     # consistency across origins
```

Models are ordered by `composite` and given an integer `rank`. Weights live in
[`src/scoreboard/config.py`](src/scoreboard/config.py) (`ScoreWeights`) — change
them in one place.

---

## Plots

- **Per-origin path** — pick an origin; the top 3-5 models' out-of-sample paths
  are overlaid on the ground truth, with the 13-15 month window shaded.
- **All-origins window view** — predicted vs actual 13-15 month cumulative demand
  at every origin, so you can see which model tracks the window total consistently.
- **Fan chart** — for the top model at a chosen origin, the prediction-interval
  bands (P10-P90, P25-P75, …) around the median, the visual companion to WQL.
  Shown when the model submitted quantiles.

All are available in the Streamlit dashboard via the **Origin** selector
(a specific origin *or* "All origins"), with a slider for how many top models to
overlay and a fan-chart toggle. Static PNGs are written to `output/plots/` by CI.

---

## Project layout

```
src/scoreboard/      core library
  config.py            paths, season length, 13-15 window, ranking weights
  io.py                load & validate ground truth and submissions
  metrics.py           WAPE, MAPE, sMAPE, MASE, RMSSE, bias, scaled-error helpers
  scoring.py           eval frame, window demand, per-model metrics, ranking
  plotting.py          overlay plots
  cli.py               pipeline: load -> score -> rank -> write tables & plots
scripts/             generate_dummy_data.py, run_scoring.py
dashboard/app.py     Streamlit UI
submissions/         model submissions (one folder each) + _template
data/ground_truth/   actuals.csv
output/              generated leaderboard + plots (CI-maintained)
tests/               metric unit tests
```

## Suggestions for later
- Per-horizon error curves (accuracy vs horizon) on the dashboard.
- A held-out "final" set of origins to discourage overfitting the scoreboard.
- Optionally fold WQL into the composite rank if interval quality should affect
  standings (one weight change in `config.py`).
