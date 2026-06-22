"""Loading & validation of ground truth and model submissions."""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

import pandas as pd
import yaml

from . import config

# Required columns for the two file kinds a submitter provides.
META_REQUIRED = {"model_name", "model_type", "industry", "product_group", "region"}
FORECAST_REQUIRED = {"origin", "date", "forecast", "sample"}
VALID_SAMPLE = {"in", "out"}

# Optional probabilistic columns: q10, q50, q90, ... -> quantile levels .10/.50/.90
QUANTILE_COL_RE = re.compile(r"^q(\d{1,3})$")


def quantile_columns(columns) -> dict[str, float]:
    """Map any qNN columns to their tau level, e.g. {'q10': 0.10, 'q90': 0.90}."""
    out: dict[str, float] = {}
    for c in columns:
        m = QUANTILE_COL_RE.match(str(c))
        if m:
            out[c] = int(m.group(1)) / 100.0
    return out


@dataclass
class Submission:
    """One model's submission: metadata + its forecast rows.

    forecasts is a tidy DataFrame with columns:
        origin (datetime), date (datetime), forecast (float),
        sample ('in'|'out'), horizon (int, months from origin),
        plus model_name / model_type / product_group / region / submission_id.
    """

    submission_id: str
    model_name: str
    model_type: str
    industry: str
    product_group: str
    region: str
    features_used: list[str]
    metadata: dict
    forecasts: pd.DataFrame
    quantile_levels: dict[str, float] = field(default_factory=dict)

    @property
    def submitter(self) -> str:
        """Attribution for who owns this model: 'submitter', else 'author'."""
        return str(self.metadata.get("submitter") or self.metadata.get("author")
                   or config.DEFAULT_SUBMITTER)

    @property
    def is_ensemble(self) -> bool:
        return bool(self.metadata.get("is_ensemble", False))


def load_ground_truth(path: Path = config.GROUND_TRUTH_PATH) -> pd.DataFrame:
    """Load actuals. Columns: industry, product_group, region, date, actual."""
    df = pd.read_csv(path, parse_dates=["date"])
    required = {*config.SERIES_KEYS, "date", "actual"}
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"Ground truth {path} missing columns: {sorted(missing)}")
    df = df.sort_values([*config.SERIES_KEYS, "date"]).reset_index(drop=True)
    return df


def _validate_meta(meta: dict, where: Path) -> None:
    missing = META_REQUIRED - set(meta)
    if missing:
        raise ValueError(f"{where}: metadata missing keys {sorted(missing)}")


def _validate_forecasts(df: pd.DataFrame, where: Path) -> None:
    missing = FORECAST_REQUIRED - set(df.columns)
    if missing:
        raise ValueError(f"{where}: forecasts missing columns {sorted(missing)}")
    bad = set(df["sample"].unique()) - VALID_SAMPLE
    if bad:
        raise ValueError(f"{where}: invalid sample values {bad}; expected {VALID_SAMPLE}")


def _horizon_months(origin: pd.Series, date: pd.Series) -> pd.Series:
    return (date.dt.year - origin.dt.year) * 12 + (date.dt.month - origin.dt.month)


def load_submission(folder: Path) -> Submission:
    """Load one submission folder containing metadata.yaml + forecasts.csv."""
    meta_path = folder / "metadata.yaml"
    fc_path = folder / "forecasts.csv"
    if not meta_path.exists() or not fc_path.exists():
        raise FileNotFoundError(
            f"{folder} must contain metadata.yaml and forecasts.csv"
        )

    meta = yaml.safe_load(meta_path.read_text()) or {}
    _validate_meta(meta, meta_path)

    fc = pd.read_csv(fc_path, parse_dates=["origin", "date"])
    _validate_forecasts(fc, fc_path)

    fc["horizon"] = _horizon_months(fc["origin"], fc["date"])
    fc["model_name"] = meta["model_name"]
    fc["model_type"] = meta["model_type"]
    fc["industry"] = meta["industry"]
    fc["product_group"] = meta["product_group"]
    fc["region"] = meta["region"]
    fc["submission_id"] = folder.name

    features = meta.get("features_used", [])
    if isinstance(features, str):
        features = [features]

    qlevels = quantile_columns(fc.columns)

    return Submission(
        submission_id=folder.name,
        model_name=meta["model_name"],
        model_type=meta["model_type"],
        industry=meta["industry"],
        product_group=meta["product_group"],
        region=meta["region"],
        features_used=list(features),
        metadata=meta,
        forecasts=fc,
        quantile_levels=qlevels,
    )


def discover_submissions(root: Path = config.SUBMISSIONS_DIR) -> list[Submission]:
    """Find every submission folder (one with a metadata.yaml) under root."""
    subs: list[Submission] = []
    for meta_path in sorted(root.rglob("metadata.yaml")):
        folder = meta_path.parent
        if folder.name.startswith("_"):  # skip _template etc.
            continue
        subs.append(load_submission(folder))
    return subs
