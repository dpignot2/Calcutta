# Submitting a model

Each model lives in its own folder under `submissions/`, containing two files:

```
submissions/
  ets__widgets__north/
    metadata.yaml     # who/what: model name, type, product group, region, features
    forecasts.csv     # the numbers: origin, date, forecast, sample
```

## How to submit

1. Copy `submissions/_template/` to `submissions/<your_model_id>/`
   (e.g. `submissions/gbm__widgets__north/`). Use one folder per
   product-group × region a model covers.
2. Fill in `metadata.yaml` (see the comments in the template). Set `submitter`
   to your name/handle — it's shown next to your model on the board (winning is
   tracked per product group / region; there's no cross-series ranking of people).
3. Write your forecasts into `forecasts.csv`:
   - **`origin`** — the forecast origin (the month cutoff you forecast from).
   - **`date`** — the target month the row refers to.
   - **`forecast`** — your predicted demand.
   - **`sample`** — `in` for in-sample fitted values (`date <= origin`),
     `out` for out-of-sample forecasts (`date > origin`).
   - The **horizon** (months from origin) is derived automatically.
   - **Optional quantiles** — add `q10`, `q50`, `q90` (or any `qNN` percentile,
     e.g. `q25`, `q75`) for out-of-sample rows to submit prediction intervals.
     They're scored with pinball / weighted-quantile loss (WQL) and drawn as a
     fan chart. Leave them blank for in-sample rows; omit them entirely for a
     point-only submission (everything still works).
4. Include **multiple origins** so your model is judged across many origins,
   and forecast at least **15 months** out so the 13-15 month window is scored.
5. Commit and push. CI scores everything and updates the scoreboard.

`product_group` and `region` in `metadata.yaml` must match the values in
`data/ground_truth/actuals.csv`, which is how forecasts are joined to truth.
