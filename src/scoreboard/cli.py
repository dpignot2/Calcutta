"""Pipeline entry point: load -> score -> rank -> write tables & plots.

Run with:  python -m scoreboard.cli   (or scripts/run_scoring.py)
Outputs land in ``output/`` and are what CI commits / the dashboard reads.
"""
from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

from . import config, plotting
from .io import discover_submissions, load_ground_truth
from .scoring import (
    build_eval_frame,
    compute_model_metrics,
    per_horizon_metrics,
    rank_leaderboard,
    window_demand,
)

# Columns surfaced (in order) in the human-readable leaderboard.
LEADERBOARD_COLS = [
    "rank", "model_name", "model_type", "features_used",
    "window_wape", "window_bias", "oos_wape", "oos_mase", "oos_bias",
    "oos_wape_std", "oos_wql", "oos_pi_coverage", "insample_wape",
    "n_origins", "composite_score",
]

PRETTY = {
    "rank": "Rank", "model_name": "Model", "model_type": "Type",
    "features_used": "Features", "window_wape": "Window WAPE% (13-15mo)",
    "window_bias": "Window Bias%", "oos_wape": "OOS WAPE%", "oos_mase": "OOS MASE",
    "oos_bias": "OOS Bias%", "oos_wape_std": "OOS WAPE std (stability)",
    "oos_wql": "OOS WQL% (quantile)", "oos_pi_coverage": "PI coverage%",
    "insample_wape": "In-sample WAPE%", "n_origins": "#Origins",
    "composite_score": "Composite",
}


def _fmt(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    for c in df.select_dtypes("float").columns:
        df[c] = df[c].round(2)
    return df


def write_markdown(leaderboard: pd.DataFrame, out_path: Path) -> None:
    w = config.DEFAULT_WEIGHTS
    lines = ["# Forecast Model Scoreboard", ""]
    lines.append(
        f"_Ranking weights — 13-15mo window: {w.window:.0%}, out-of-sample: "
        f"{w.oos:.0%}, stability across origins: {w.stability:.0%}, "
        f"prediction-interval quality (WQL): {w.quantile:.0%}. "
        "Lower is better for all metrics._"
    )
    lines.append("")
    for keys, grp in leaderboard.groupby(config.SERIES_KEYS):
        industry, pg, region = keys
        lines.append(f"## {industry} · {pg} — {region}")
        lines.append("")
        # Keep listed columns, but hide quantile columns when nobody submitted them.
        cols = [
            c for c in LEADERBOARD_COLS
            if c in grp.columns and not (c in ("oos_wql", "oos_pi_coverage") and grp[c].isna().all())
        ]
        tbl = _fmt(grp[cols]).rename(columns=PRETTY)
        lines.append(tbl.to_markdown(index=False))
        lines.append("")
    out_path.write_text("\n".join(lines))


def generate_plots(eval_df, actuals, window_df, per_horizon, leaderboard, top_n: int) -> list[Path]:
    paths: list[Path] = []
    for keys, grp in leaderboard.groupby(config.SERIES_KEYS):
        industry, pg, region = keys
        top = grp.sort_values("rank").head(top_n)
        ids = top["submission_id"].tolist()
        names = dict(zip(top["submission_id"], top["model_name"]))
        tag = f"{industry}__{pg}__{region}".replace(" ", "")

        # All-origins window view.
        p = config.PLOTS_DIR / f"{tag}__window_all_origins.png"
        plotting.plot_window_across_origins(window_df, industry, pg, region, ids, names, p)
        paths.append(p)

        # Accuracy vs lead time (pooled over origins).
        p = config.PLOTS_DIR / f"{tag}__horizon_curves.png"
        plotting.plot_horizon_curves(per_horizon, industry, pg, region, ids, names, p)
        paths.append(p)

        # One path plot per origin.
        origins = sorted(
            eval_df[
                (eval_df["industry"] == industry)
                & (eval_df["product_group"] == pg)
                & (eval_df["region"] == region)
            ]["origin"].dropna().unique()
        )
        best_id = top.iloc[0]["submission_id"]
        for origin in origins:
            ts = pd.Timestamp(origin)
            p = config.PLOTS_DIR / f"{tag}__origin_{ts.date()}.png"
            plotting.plot_origin_paths(eval_df, actuals, industry, pg, region, origin, ids, p)
            paths.append(p)

            # Fan chart of the top model's prediction intervals (if submitted).
            if plotting.has_quantiles(eval_df, best_id):
                pf = config.PLOTS_DIR / f"{tag}__fan_{ts.date()}.png"
                plotting.plot_fan_chart(eval_df, actuals, industry, pg, region, origin, best_id, pf)
                paths.append(pf)
    return paths


def run(top_n: int = 5, make_plots: bool = True) -> dict:
    config.OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    actuals = load_ground_truth()
    submissions = discover_submissions()
    if not submissions:
        raise SystemExit("No submissions found under submissions/.")

    model_metrics = compute_model_metrics(submissions, actuals)
    leaderboard = rank_leaderboard(model_metrics)
    eval_df = build_eval_frame(submissions, actuals)
    window_df = window_demand(eval_df)
    per_horizon = per_horizon_metrics(eval_df)

    # Persist machine-readable + human-readable outputs.
    model_metrics.to_csv(config.OUTPUT_DIR / "model_metrics.csv", index=False)
    leaderboard.to_csv(config.OUTPUT_DIR / "leaderboard.csv", index=False)
    eval_df.to_csv(config.OUTPUT_DIR / "evaluation_long.csv", index=False)
    window_df.to_csv(config.OUTPUT_DIR / "window_demand.csv", index=False)
    per_horizon.to_csv(config.OUTPUT_DIR / "per_horizon.csv", index=False)
    write_markdown(leaderboard, config.OUTPUT_DIR / "leaderboard.md")

    plots: list[Path] = []
    if make_plots:
        plots = generate_plots(eval_df, actuals, window_df, per_horizon, leaderboard, top_n)

    print(f"Scored {len(submissions)} submissions across "
          f"{leaderboard.groupby(config.SERIES_KEYS).ngroups} series.")
    print(f"Wrote leaderboard.md, leaderboard.csv and {len(plots)} plots to {config.OUTPUT_DIR}.")
    return {"leaderboard": leaderboard, "metrics": model_metrics, "plots": plots}


def main() -> None:
    ap = argparse.ArgumentParser(description="Score forecast model submissions.")
    ap.add_argument("--top-n", type=int, default=5, help="Models to overlay in plots.")
    ap.add_argument("--no-plots", action="store_true", help="Skip plot generation.")
    args = ap.parse_args()
    run(top_n=args.top_n, make_plots=not args.no_plots)


if __name__ == "__main__":
    main()
