"""Auto-built ensemble benchmark ("wisdom of crowds").

For each series we combine all submitted models into one ensemble forecast
(median or mean per origin/date), scored alongside the real models as a
benchmark to beat. Ensembles are flagged so they are excluded from champion
selection and team standings.
"""
from __future__ import annotations

import pandas as pd

from . import config
from .io import Submission, quantile_columns


def _slug(*parts: str) -> str:
    return "__".join(str(p).lower().replace(" ", "_") for p in parts)


def build_ensembles(
    submissions: list[Submission], method: str = None
) -> list[Submission]:
    """One ensemble Submission per series, combining all real models there."""
    method = method or config.ENSEMBLE_METHOD
    agg = "median" if method == "median" else "mean"

    real = [s for s in submissions if not s.is_ensemble]
    if not real:
        return []

    by_series: dict[tuple, list[Submission]] = {}
    for s in real:
        by_series.setdefault((s.industry, s.product_group, s.region), []).append(s)

    ensembles: list[Submission] = []
    for series_key, subs in by_series.items():
        if len(subs) < 2:
            continue  # an ensemble of one model is just that model
        frames = [s.forecasts for s in subs]
        combined = pd.concat(frames, ignore_index=True)

        value_cols = ["forecast", *quantile_columns(combined.columns)]
        value_cols = [c for c in value_cols if c in combined.columns]
        ens = (
            combined.groupby(["origin", "date", "sample"], as_index=False)[value_cols]
            .agg(agg)
        )
        industry, pg, region = series_key
        sid = _slug("ensemble", industry, pg, region)
        ens["industry"], ens["product_group"], ens["region"] = industry, pg, region
        ens["model_name"] = f"Ensemble ({method})"
        ens["model_type"] = config.ENSEMBLE_MODEL_TYPE
        ens["submission_id"] = sid
        ens["horizon"] = (
            (ens["date"].dt.year - ens["origin"].dt.year) * 12
            + (ens["date"].dt.month - ens["origin"].dt.month)
        )
        qlevels = quantile_columns(ens.columns)
        ensembles.append(
            Submission(
                submission_id=sid,
                model_name=f"Ensemble ({method})",
                model_type=config.ENSEMBLE_MODEL_TYPE,
                industry=industry,
                product_group=pg,
                region=region,
                features_used=[f"combination of {len(subs)} models"],
                metadata={"is_ensemble": True, "submitter": "(benchmark)",
                          "description": f"{method} of all {len(subs)} submitted models."},
                forecasts=ens,
                quantile_levels=qlevels,
            )
        )
    return ensembles
