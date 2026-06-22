"""Pipeline entry point: validate -> score -> rank -> compete -> write outputs.

Run with:  python -m scoreboard.cli   (or scripts/run_scoring.py)
Outputs land in ``output/`` and are what CI commits / the dashboard reads.
"""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from . import champions, competition, config, ensemble, plotting, reports, validation
from .io import discover_submissions, load_ground_truth
from .scoring import (
    build_eval_frame,
    compute_model_metrics,
    per_horizon_metrics,
    rank_leaderboard,
    window_demand,
)

# Columns surfaced (for the dashboard's raw table view).
LEADERBOARD_COLS = [
    "rank", "model_name", "submitter", "model_type", "window_wape", "skill_window",
    "oos_wape", "skill_oos", "oos_mase", "oos_wape_std", "win_rate",
    "oos_wql", "oos_pi_coverage", "beats_baseline", "n_origins", "composite_score",
]

PRETTY = {
    "rank": "Rank", "model_name": "Model", "submitter": "Submitter", "model_type": "Type",
    "window_wape": "Window WAPE% (13-15mo)", "skill_window": "Window skill%",
    "window_bias": "Window Bias%", "oos_wape": "OOS WAPE%", "skill_oos": "OOS skill%",
    "oos_mase": "OOS MASE", "oos_bias": "OOS Bias%",
    "oos_wape_std": "OOS WAPE std (stability)", "win_rate": "Win%",
    "oos_wql": "OOS WQL% (quantile)", "oos_pi_coverage": "PI coverage%",
    "beats_baseline": "Beats baseline", "insample_wape": "In-sample WAPE%",
    "n_origins": "#Origins", "composite_score": "Composite",
}


# --------------------------------------------------------------------------
# Markdown leaderboard ("competition board")
# --------------------------------------------------------------------------
def render_board(leaderboard: pd.DataFrame) -> str:
    w = config.DEFAULT_WEIGHTS
    lines = ["# Forecast Model Scoreboard", ""]
    lines.append(
        f"_Ranking weights — 13-15mo window {w.window:.0%}, out-of-sample {w.oos:.0%}, "
        f"stability {w.stability:.0%}, interval quality (WQL) {w.quantile:.0%}. "
        "Lower is better for all error metrics; skill% and win% are higher-is-better._"
    )
    lines.append("")
    lines.append("Legend: **skill%** = improvement over a seasonal-naive baseline "
                 "(>0 beats it); **win%** = average share of rivals beaten across origins; "
                 "**vs next** ✓ = significantly ahead of the next model (window WAPE, "
                 "bootstrap), ≈ = a statistical tie; 🤝 = ensemble benchmark.")
    lines.append("")
    header = ("| Rank | Model | Submitter | Window WAPE% | Skill | OOS WAPE% | Stab. | "
              "Win% | WQL% | Cov% | vs next | Status |")
    sep = "|---:|---|---|---|---:|---|---:|---:|---:|---:|:--:|---|"
    for keys, grp in leaderboard.groupby(config.SERIES_KEYS):
        industry, pg, region = keys
        lines.append(f"## {industry} · {pg} — {region}")
        lines.append("")
        lines.append(header)
        lines.append(sep)
        for _, r in grp.sort_values("rank").iterrows():
            lines.append(
                "| " + " | ".join([
                    str(int(r["rank"])),
                    r["model_name"],
                    str(r.get("submitter", "—")),
                    reports._ci(r.get("window_wape"), r.get("window_wape_lo"), r.get("window_wape_hi")),
                    reports._f(r.get("skill_window"), 1, "%"),
                    reports._ci(r.get("oos_wape"), r.get("oos_wape_lo"), r.get("oos_wape_hi")),
                    reports._f(r.get("oos_wape_std")),
                    reports._f(r.get("win_rate"), 0, "%"),
                    reports._f(r.get("oos_wql")),
                    reports._f(r.get("oos_pi_coverage"), 0),
                    reports._sig_marker(r),
                    reports._badge(r),
                ]) + " |"
            )
        lines.append("")
    return "\n".join(lines)


def write_report_cards(leaderboard: pd.DataFrame, per_horizon: pd.DataFrame) -> int:
    config.REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    n = 0
    for _, r in leaderboard.iterrows():
        if r.get("is_ensemble"):
            continue
        tag = f"{r['industry']}__{r['product_group']}__{r['region']}".replace(" ", "")
        md = reports.per_model_report(r, per_horizon, tag)
        (config.REPORTS_DIR / f"{r['submission_id']}.md").write_text(md)
        n += 1
    return n


def generate_plots(eval_df, actuals, window_df, per_horizon, leaderboard, top_n: int) -> list[Path]:
    paths: list[Path] = []
    for keys, grp in leaderboard.groupby(config.SERIES_KEYS):
        industry, pg, region = keys
        top = grp.sort_values("rank").head(top_n)
        ids = top["submission_id"].tolist()
        names = dict(zip(top["submission_id"], top["model_name"]))
        tag = f"{industry}__{pg}__{region}".replace(" ", "")

        p = config.PLOTS_DIR / f"{tag}__window_all_origins.png"
        plotting.plot_window_across_origins(window_df, industry, pg, region, ids, names, p)
        paths.append(p)

        p = config.PLOTS_DIR / f"{tag}__horizon_curves.png"
        plotting.plot_horizon_curves(per_horizon, industry, pg, region, ids, names, p)
        paths.append(p)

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
            if plotting.has_quantiles(eval_df, best_id):
                pf = config.PLOTS_DIR / f"{tag}__fan_{ts.date()}.png"
                plotting.plot_fan_chart(eval_df, actuals, industry, pg, region, origin, best_id, pf)
                paths.append(pf)
    return paths


def run(top_n: int = 5, make_plots: bool = True, run_id: str | None = None,
        strict: bool = True) -> dict:
    config.OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    actuals = load_ground_truth()
    submissions = discover_submissions()
    if not submissions:
        raise SystemExit("No submissions found under submissions/.")

    # 1) Validation gate -----------------------------------------------------
    issues = validation.validate_all(submissions, actuals)
    (config.OUTPUT_DIR / "validation_report.md").write_text(validation.report_markdown(issues))
    n_err = sum(i.level == "ERROR" for i in issues)
    n_warn = sum(i.level == "WARNING" for i in issues)
    if n_err:
        print(f"Validation: {n_err} error(s), {n_warn} warning(s) — see output/validation_report.md")
        for i in issues:
            if i.level == "ERROR":
                print(f"  ERROR [{i.submission_id}] {i.code}: {i.message}")
        if strict:
            raise SystemExit(1)
    elif n_warn:
        print(f"Validation: 0 errors, {n_warn} warning(s).")

    # 2) Ensemble benchmark + scoring ---------------------------------------
    ens = ensemble.build_ensembles(submissions) if config.INCLUDE_ENSEMBLE else []
    all_subs = submissions + ens

    eval_df = build_eval_frame(all_subs, actuals)
    window_df = window_demand(eval_df)
    per_horizon = per_horizon_metrics(eval_df)
    model_metrics = compute_model_metrics(all_subs, actuals)

    # 3) Competition + statistics enrichment --------------------------------
    model_metrics, components, _baseline = competition.enrich_metrics(
        model_metrics, all_subs, actuals, eval_df, window_df
    )
    leaderboard = rank_leaderboard(model_metrics)
    leaderboard = competition.add_significance(leaderboard, components)

    # 4) Champions (per series; no cross-series rollup) ---------------------
    champ_data, changes = champions.update_champions(leaderboard, run_id=run_id)
    champions.save_champions(champ_data)
    champions_md = champions.champions_markdown(champ_data, changes)
    (config.OUTPUT_DIR / "champions.md").write_text(champions_md)
    # Machine-readable changes for the notifier (empty list when nothing moved).
    import json
    (config.OUTPUT_DIR / "champion_changes.json").write_text(json.dumps(changes, indent=2))

    # 5) Persist tables + board + report cards ------------------------------
    model_metrics.to_csv(config.OUTPUT_DIR / "model_metrics.csv", index=False)
    leaderboard.to_csv(config.OUTPUT_DIR / "leaderboard.csv", index=False)
    eval_df.to_csv(config.OUTPUT_DIR / "evaluation_long.csv", index=False)
    window_df.to_csv(config.OUTPUT_DIR / "window_demand.csv", index=False)
    per_horizon.to_csv(config.OUTPUT_DIR / "per_horizon.csv", index=False)
    board = render_board(leaderboard) + "\n\n---\n\n" + champions_md
    (config.OUTPUT_DIR / "leaderboard.md").write_text(board)
    n_cards = write_report_cards(leaderboard, per_horizon)

    plots: list[Path] = []
    if make_plots:
        plots = generate_plots(eval_df, actuals, window_df, per_horizon, leaderboard, top_n)

    n_series = leaderboard.groupby(config.SERIES_KEYS).ngroups
    print(f"Scored {len(submissions)} submissions (+{len(ens)} ensembles) across {n_series} series.")
    if changes:
        print(f"🏆 {len(changes)} new champion(s) this run.")
    print(f"Wrote leaderboard.md, champions.md, {n_cards} report cards and {len(plots)} plots "
          f"to {config.OUTPUT_DIR}.")
    return {"leaderboard": leaderboard, "metrics": model_metrics,
            "champions": champ_data, "changes": changes, "issues": issues, "plots": plots}


def main() -> None:
    ap = argparse.ArgumentParser(description="Score forecast model submissions.")
    ap.add_argument("--top-n", type=int, default=5, help="Models to overlay in plots.")
    ap.add_argument("--no-plots", action="store_true", help="Skip plot generation.")
    ap.add_argument("--run-id", default=None, help="Stamp for champion changes (e.g. commit sha).")
    ap.add_argument("--no-strict", action="store_true",
                    help="Do not exit non-zero on validation errors.")
    args = ap.parse_args()
    run(top_n=args.top_n, make_plots=not args.no_plots, run_id=args.run_id,
        strict=not args.no_strict)


if __name__ == "__main__":
    main()
