# Forecast Model Scoreboard

A scoring & comparison tool for time-series **demand** models. Your team commits
each model's forecasts to a branch; CI scores every submission against ground
truth and publishes a **leaderboard** (best → worst) for each
*industry → product group → region*, plus plots that overlay the top models on
the actuals.

It is built around an explicit set of priorities:

1. **13-15 month cumulative product-group demand** — the most important metric.
2. **Out-of-sample point accuracy** across horizons — second.
3. **Consistency across many forecast origins** — third.
4. **Prediction-interval quality** (if a model submits confidence intervals).

On top of scoring it runs a real **competition**: a seasonal-naive baseline gate
and skill scores, per-series **champions** that persist across runs, an
auto-built ensemble benchmark, **bootstrap confidence intervals** and
significance tests so close gaps aren't over-read, a validation gate, and a
**PR scorecard** comment that tells a submitter where their model landed.

---

## Contents

- [How it works](#how-it-works)
- [Quick start](#quick-start)
- [Repository layout](#repository-layout)
- [Submitting a model](#submitting-a-model)
- [Ground truth format](#ground-truth-format)
- [Running the tool](#running-the-tool)
- [Scoring methodology](#scoring-methodology) — *what every metric is and why*
- [Competition mechanics](#competition-mechanics) — *skill, baseline gate, champions, ensemble*
- [Statistical rigor](#statistical-rigor) — *bootstrap CIs, significance, validation*
- [Plots & dashboard](#plots--dashboard)
- [Continuous scoring & automation (CI)](#continuous-scoring--automation-ci)
- [Configuration](#configuration)
- [Outputs](#outputs)

---

## How it works

```
            commit submission           push                CI runs scoring
 model  ─────────────────────────►  branch  ───────────►  python run_scoring.py
 owner    submissions/<id>/                                       │
                                                                  ▼
                                            leaderboard.md + leaderboard.csv
                                            + plots/   (committed back & uploaded)
                                                                  │
                                                                  ▼
                                            Streamlit dashboard for exploration
```

1. A model owner adds a folder under `submissions/` with two files: metadata and
   forecasts (point forecasts, optionally with confidence intervals).
2. They commit and push. The GitHub Action re-scores **all** submissions.
3. The leaderboard and plots are regenerated, committed back to the repo, and
   uploaded as build artifacts. The leaderboard is also printed in the Action's
   run summary.
4. Anyone can launch the dashboard to filter, pick an origin, and compare the
   top models interactively.

A model is always compared **only against other models for the same
`industry · product_group · region`** — that triple identifies one demand series.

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

To use real data: replace `data/ground_truth/actuals.csv` with your actuals and
put real models under `submissions/`. Nothing else changes.

---

## Repository layout

```
src/scoreboard/      core library
  config.py            paths, season length, the 13-15 window, ranking weights, series keys
  io.py                load & validate ground truth and submissions
  metrics.py           WAPE, MAPE, sMAPE, MASE, RMSSE, bias, pinball, coverage, scaling
  baseline.py          seasonal-naive reference + skill scores (the baseline gate)
  ensemble.py          auto-built "wisdom of crowds" benchmark per series
  significance.py      bootstrap CIs, paired bootstrap, Diebold-Mariano
  validation.py        schema / sanity / leakage checks (the CI gate)
  competition.py       skill, win-rate, CIs, significance ladder enrichment
  champions.py         per-series champion tracking (persisted)
  reports.py           per-model report cards + the PR scorecard comment
  scoring.py           eval frame, window demand, per-horizon, per-model metrics, ranking
  plotting.py          overlay / fan-chart / window / horizon-curve plots
  cli.py               pipeline: validate -> score -> rank -> compete -> write outputs
scripts/             generate_dummy_data.py, run_scoring.py, validate.py,
                     pr_scorecard.py, notify.py
dashboard/app.py     Streamlit UI
submissions/         model submissions (one folder each) + _template/
examples/            a complete reference submission (with confidence intervals)
data/ground_truth/   actuals.csv   ·   data/champions.json  champion history
output/              generated board, champions, reports, metrics, plots (CI-maintained)
tests/               unit + integration tests
```

---

## Submitting a model

See [`submissions/README.md`](submissions/README.md) for the short version and
[`examples/`](examples/) for a complete, valid reference you can copy.

Each model lives in its own folder under `submissions/`:

```
submissions/<model_id>/        e.g. submissions/gbm__widgets__north/
  metadata.yaml
  forecasts.csv
```

Use **one folder per `industry · product_group · region`** a model covers, and
pick a unique `<model_id>`.

### `metadata.yaml`

| Field | Required | Description |
|---|:---:|---|
| `model_name` | ✅ | Human-readable name shown on the scoreboard. |
| `model_type` | ✅ | `ETS` / `SARIMA` / `ML` / `Baseline` / … |
| `industry` | ✅ | Must match the ground truth (e.g. `Consumer Electronics`). |
| `product_group` | ✅ | Must match the ground truth (e.g. `Widgets`). |
| `region` | ✅ | Must match the ground truth (e.g. `North`). |
| `features_used` | – | List of features the model used (free-form). |
| `submitter` | – | Who owns the model (attribution shown on the board; falls back to `author`). |
| `description` | – | Optional one-liner about the approach. |

`industry`, `product_group`, and `region` must match values present in
`data/ground_truth/actuals.csv` — that is how forecasts are joined to truth and
grouped on the leaderboard.

### `forecasts.csv`

| Column | Required | Description |
|---|:---:|---|
| `origin` | ✅ | The forecast origin — the month cutoff you forecast *from*. |
| `date` | ✅ | The target month this row refers to. |
| `forecast` | ✅ | Your point forecast for that month. |
| `sample` | ✅ | `in` for in-sample fitted values (`date <= origin`); `out` for out-of-sample forecasts (`date > origin`). |
| `q10`, `q50`, `q90`, … | – | **Confidence intervals**: any `qNN` percentile columns, for out-of-sample rows. |

- The **horizon** (months from origin) is derived automatically; you do not
  supply it.
- Provide **multiple origins** (rolling-origin evaluation) so the model is
  judged for consistency, and forecast at least **15 months** out so the 13-15
  month window is scored.

### Confidence intervals (optional but encouraged)

Add quantile columns to submit prediction intervals — e.g. `q10`, `q50`, `q90`
(or `q25`, `q75`, any `qNN` percentile). Fill them on out-of-sample rows and
leave them blank for in-sample rows. They are scored with **pinball / weighted
quantile loss (WQL)** and **interval coverage**, drawn as a **fan chart**, and
they count toward the ranking (see
[Scoring methodology](#scoring-methodology)). Omit them entirely for a
point-only submission — everything still works.

Example out-of-sample rows with intervals:

```csv
origin,date,forecast,sample,q10,q50,q90
2024-06-01,2025-07-01,2100.0,out,1880.0,2100.0,2330.0
2024-06-01,2025-08-01,2180.0,out,1940.0,2180.0,2430.0
```

A full, runnable reference lives in
[`examples/example_submission/`](examples/example_submission/).

---

## Ground truth format

`data/ground_truth/actuals.csv` — one row per series-month:

```csv
industry,product_group,region,date,actual
Consumer Electronics,Widgets,North,2024-07-01,2538.6
```

It must extend at least `MAX_OOS_HORIZON` (default 18) months past the latest
origin so out-of-sample forecasts — including the 13-15 month window — are fully
observable. Provide your real numbers here; the dummy generator writes a
realistic stand-in.

---

## Running the tool

```bash
python scripts/generate_dummy_data.py     # (demo) regenerate dummy data
python scripts/run_scoring.py             # score; writes output/
python scripts/run_scoring.py --top-n 3   # overlay only the top 3 in plots
python scripts/run_scoring.py --no-plots  # tables only (fast)
streamlit run dashboard/app.py            # interactive dashboard
python -m pytest tests/ -q                # tests
```

`run_scoring.py` discovers every submission, scores it against the ground truth,
and writes the [outputs](#outputs).

---

## Scoring methodology

Everything is computed per series (`industry · product_group · region`). Lower is
better for every metric used in ranking.

### The special metric — 13-15 month cumulative demand (weighted highest)

For each origin we sum the forecast over horizons **13, 14, 15** and compare it
to the actual sum over the same window:

- **Window WAPE%** — pooled `Σ|forecast_sum − actual_sum| / Σ actual_sum` across
  origins. The headline accuracy of the window total.
- **Window Bias%** — the signed version; reveals whether the window total is
  systematically over- or under-forecast (decisive for lead-time planning and
  inventory).

We score the **sum** over the window rather than each month because the
cumulative total is what planning consumes, and summing cancels month-to-month
noise so the metric reflects whether the *total* lands. Only origins for which
all three months are observable in the ground truth are counted.

### Out-of-sample point accuracy — and why not plain MAPE

> **Is "MAPE aggregated over all origins" good? No.** MAPE is undefined/explosive
> when actuals are near zero, it is **asymmetric** (it punishes over-forecasting
> more than under-forecasting, so minimizing it quietly biases models low), and
> it equal-weights every month so a tiny-volume month can dominate.

The scoreboard uses more robust metrics:

| Metric | Definition | Why it's here |
|---|---|---|
| **WAPE / wMAPE** *(primary)* | `Σ|A−F| / Σ|A|` | Volume-weighted, defined at zeros, hard to game. The robust replacement for MAPE. |
| **MASE** | `MAE ÷ in-sample seasonal-naive MAE` | Scale-free, comparable across products/regions; `<1` means "beats seasonal naive". (M4 standard.) |
| **RMSSE** | scaled RMSE (same denominator family) | Like MASE but penalises large misses; the M5 metric. |
| **Bias** | `Σ(F−A) / Σ|A|` | Accuracy alone hides systematic over/under-forecasting — tracked separately. |
| **sMAPE** | bounded symmetric % error | Reported for familiarity; bounded in `[0, 200]`. |
| **MAPE** | classic % error | Reported for continuity, **not** used in ranking. |

### Stability across origins

A single mean over origins hides risk: accuracy varies by origin and degrades
with horizon. We measure **OOS WAPE std** — the standard deviation of
out-of-sample WAPE across origins. A model that is usually great but
occasionally terrible scores worse here, which is what "must work over many
origins" demands.

### Accuracy vs lead time (per-horizon curves)

For each model we also compute **WAPE by horizon** (1…18 months), pooled over
origins, and plot it. This shows *where* a model degrades — e.g. fine at short
horizons but unreliable around the 13-15 month window — information the single
aggregate numbers hide. Written to `output/per_horizon.csv` and plotted as
`*__horizon_curves.png`.

### Probabilistic forecasts — pinball loss / WQL / coverage

If a submission includes quantile columns, its **prediction intervals** are
scored too:

- **Pinball loss** (a.k.a. quantile loss) scores each quantile `tau`: it
  penalises under-forecasting at weight `tau` and over-forecasting at `1−tau`,
  so it is minimised only by an honestly-calibrated quantile. (At `tau=0.5` it
  is ½·MAE.)
- **OOS WQL%** — weighted quantile loss: mean pinball across the submitted
  quantiles, normalised by mean demand so it is comparable across series. This
  is the M5-Uncertainty competition's headline metric.
- **PI coverage%** — the share of actuals that fell inside the widest submitted
  interval; compare it to the nominal level (P10-P90 → 80%). Far below means
  intervals are too tight; far above means too wide.

### The composite ranking

Within each series, models are ranked on four pillars. Each metric is first
turned into a **rank** (1 = best) so that quantities on different scales combine
fairly, then a weighted average of those ranks gives the composite; models are
ordered by it and assigned an integer `rank` (1 = best).

```
composite = 0.40 · rank(Window WAPE)   # 13-15 month window   (most important)
          + 0.25 · rank(OOS WAPE)      # out-of-sample accuracy
          + 0.20 · rank(OOS WAPE std)  # consistency across origins
          + 0.15 · rank(OOS WQL)       # prediction-interval quality
```

The quantile pillar is **inert** in a series where nobody submitted intervals
(all models tie, so it cannot change the order); where only some submitted, the
rest take last place on that pillar — a mild, deliberate incentive to provide
intervals. Weights live in
[`src/scoreboard/config.py`](src/scoreboard/config.py) (`ScoreWeights`); change
them in one place.

---

## Competition mechanics

These make the scoreboard a living competition rather than a static table.

### Skill score & the baseline gate
Every model is compared to a **seasonal-naive reference** (the value from the
same month a year earlier, using only data available at the origin). The
**skill%** = `1 − model_WAPE / baseline_WAPE` is the intuitive headline ("23%
better than naive"), reported for both the window and out-of-sample. A model
with skill ≤ 0 is **flagged ⚠️ below baseline** and cannot become a champion —
a built-in quality gate that stops no-better-than-naive models from winning.

### Champions (per product group / region)
The current best qualifying model in each series is the **champion**, persisted
in [`data/champions.json`](data/champions.json) and committed by CI so titles
survive across runs. Each run announces new champions ("X unseats Y") in
`output/champions.md` and can post them to Slack. **Winning is per series only —
there is no cross-series/leaderboard-of-people aggregation.** `submitter` (from
the metadata) is shown purely as attribution for who owns each model.

### Ensemble benchmark ("wisdom of crowds")
For every series we auto-build an **ensemble** (median of all submissions) and
score it alongside the real models as a benchmark. It is usually hard to beat,
so it gives everyone a meaningful target; it is marked 🤝 and excluded from
champion selection.

### Win rate
Beyond pooled metrics, **win%** is the average share of rival models a model
beats across origins (a Borda-style measure). It rewards models that win
*consistently* rather than ones rescued by a single lucky origin.

---

## Statistical rigor

With only a handful of origins, a 0.1% gap on the board may be noise. These
tools say when a difference is real.

### Bootstrap confidence intervals
Headline metrics are shown as `point [lo–hi]` (e.g. `2.92 [2.4–3.5]`), a
90% CI obtained by **resampling origins**. Implemented in
[`significance.py`](src/scoreboard/significance.py) (`bootstrap_wape_ci`).

### Significance ladder (is rank *i* really better than *i+1*?)
For each adjacent pair on the board we run a **paired bootstrap** of the
window-WAPE gap (`bootstrap_wape_diff`). The **vs next** column shows `✓` when
rank *i* is significantly ahead of the next model and `≈` when it is a
statistical tie. A classic **Diebold-Mariano** test (`diebold_mariano`, Student-t
p-value with the HLN small-sample correction) is available too.

### Validation gate (schema, sanity, leakage)
[`validation.py`](src/scoreboard/validation.py) runs as a **required CI check**
and blocks scoring on ERRORs: unknown series, NaN/duplicate rows, mislabeled
in/out samples, a horizon that never reaches the 13-15 month window, or
**non-monotonic quantiles** (q10 > q50). It warns on leakage smells — a
suspiciously perfect in-sample fit, or out-of-sample *better* than in-sample.
Report: `output/validation_report.md`.

---

## Plots & dashboard

Generated into `output/plots/` and available interactively in the dashboard:

- **Per-origin overlay** — pick an origin; the top 3-5 models' out-of-sample
  paths are overlaid on the ground truth, 13-15 month window shaded.
- **All-origins window view** — predicted vs actual 13-15 month cumulative demand
  at every origin, to see who tracks the window total consistently.
- **Accuracy vs lead time** — WAPE% by horizon for the top models, window shaded.
- **Fan chart** — the top model's prediction-interval bands (P10-P90, P25-P75)
  around the median, for models that submitted intervals.

The Streamlit dashboard adds **Industry / Product group / Region** filters, an
**Origin** selector (a specific origin *or* "All origins"), a top-N slider, and a
fan-chart toggle.

---

## Continuous scoring & automation (CI)

Two workflows under `.github/workflows/`:

**`score.yml`** runs on any push touching `submissions/`, `data/ground_truth/`,
or the scoring code. It:
1. **Validates** every submission (required gate — a malformed/leaking
   submission fails the build before scoring).
2. Runs the tests.
3. Scores everything (`--run-id ${{ github.sha }}` stamps champion changes).
4. **Notifies** on new champions via `SLACK_WEBHOOK_URL` (a no-op secret-free).
5. Uploads `output/` as an artifact and prints the board to the run summary.
6. On direct pushes, commits `leaderboard.md`, `champions.md`, `leaderboard.csv`,
   `plots/`, and **`data/champions.json`** back, so the board and champion
   history stay current in the repo.

**`pr-scorecard.yml`** runs on pull requests that change `submissions/`. It
validates (required check) and posts a **sticky scorecard comment** showing,
for each changed model: where it would rank, skill vs the baseline, win rate,
interval calibration, and whether it is significantly ahead of the next model.
The killer feature — instant, in-PR feedback without opening the dashboard.

---

## Configuration

All knobs are in [`src/scoreboard/config.py`](src/scoreboard/config.py):

| Setting | Default | Meaning |
|---|---|---|
| `SEASON_LENGTH` | 12 | Seasonal period (monthly data). |
| `MAX_OOS_HORIZON` | 18 | Longest horizon scored. |
| `WINDOW_START_MONTH` / `WINDOW_END_MONTH` | 13 / 15 | The special cumulative-demand window. |
| `SERIES_KEYS` | industry, product_group, region | What identifies a series / leaderboard group. |
| `ScoreWeights` | 0.40 / 0.25 / 0.20 / 0.15 | Ranking weights (window / oos / stability / quantile). |
| `INCLUDE_ENSEMBLE` / `ENSEMBLE_METHOD` | True / median | The wisdom-of-crowds benchmark. |
| `BOOTSTRAP_ITERS` / `BOOTSTRAP_ALPHA` | 2000 / 0.10 | Confidence-interval resamples and width. |
| `SIGNIFICANCE_ALPHA` | 0.10 | Adjacent-rank pairs below this are "ties". |

---

## Outputs

Written to `output/` on every run:

| File | Contents |
|---|---|
| `leaderboard.md` | The competition board (per series) + current champions. |
| `champions.md` | Per-series champions and what changed this run. |
| `leaderboard.csv` | Machine-readable board with all pillar ranks, skill, CIs, significance. |
| `model_metrics.csv` | Every metric for every submission (pre-ranking). |
| `per_horizon.csv` | WAPE / MAE by model and horizon (lead-time curves). |
| `window_demand.csv` | Per-origin 13-15 month forecast vs actual sums. |
| `validation_report.md` | Errors/warnings from the validation gate. |
| `reports/<id>.md` | Per-model report card. |
| `champion_changes.json` | Machine-readable champion changes (drives notifications). |
| `evaluation_long.csv` | Every prediction joined to truth (tidy; gitignored). |
| `plots/*.png` | Overlay, window, horizon-curve, and fan-chart images. |

Persisted at the repo root: **`data/champions.json`** (champion history).

### Suggestions for later
- A held-out "final" set of origins to discourage overfitting the scoreboard.
- Promotion-/event-aware error breakdowns.
- Optional reliability diagrams for the prediction intervals.
