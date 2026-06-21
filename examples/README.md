# Example submission

[`example_submission/`](example_submission/) is a complete, valid reference of
exactly what a model owner commits. It is a **seasonal-naive model with
prediction intervals** for `Consumer Electronics · Widgets / North`, and it
demonstrates every part of the format:

- [`metadata.yaml`](example_submission/metadata.yaml) — all required fields
  (`model_name`, `model_type`, `industry`, `product_group`, `region`) plus
  `features_used`, `author`, `description`.
- [`example_submission/forecasts.csv`](example_submission/forecasts.csv) —
  **two origins**, each with 12 in-sample fitted rows and 18 out-of-sample
  rows, and **confidence intervals** in the `q10/q25/q50/q75/q90` columns
  (left blank for in-sample rows).

It is kept here (outside `submissions/`) so it is **not scored**. To see it on
the scoreboard, copy it in and re-run:

```bash
cp -r examples/example_submission submissions/seasonal_naive__widgets__north
python scripts/run_scoring.py
```

The numbers are derived from the bundled dummy ground truth using an honest
seasonal-naive rule (it only uses data available at the forecast origin), so it
scores like a real baseline rather than a perfect oracle.
