"""Central configuration for the forecast scoreboard.

Edit these values to change scoring behaviour without touching the logic.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

# --- Paths -----------------------------------------------------------------
REPO_ROOT = Path(__file__).resolve().parents[2]
GROUND_TRUTH_PATH = REPO_ROOT / "data" / "ground_truth" / "actuals.csv"
SUBMISSIONS_DIR = REPO_ROOT / "submissions"
OUTPUT_DIR = REPO_ROOT / "output"
PLOTS_DIR = OUTPUT_DIR / "plots"
REPORTS_DIR = OUTPUT_DIR / "reports"
# Champion history is persisted here and committed so it survives CI runs.
CHAMPIONS_PATH = REPO_ROOT / "data" / "champions.json"

# --- Forecasting domain ----------------------------------------------------
SEASON_LENGTH = 12          # monthly data -> seasonal period of 12
MAX_OOS_HORIZON = 18        # evaluate out-of-sample forecasts up to this horizon

# A demand series is identified by these keys; forecasts join to truth on them +
# date, and the leaderboard ranks models within each combination.
SERIES_KEYS = ["industry", "product_group", "region"]

# The "special" cumulative-demand window, measured in months from the origin.
# Inclusive on both ends, i.e. horizons 13, 14, 15.
WINDOW_START_MONTH = 13
WINDOW_END_MONTH = 15

# --- Competition mechanics -------------------------------------------------
# Winners are tracked per series (industry -> product group -> region) only;
# there is no cross-series aggregation. "submitter" is just attribution for who
# owns a model (read from the metadata 'submitter'/'author' field).
DEFAULT_SUBMITTER = "unattributed"
INCLUDE_ENSEMBLE = True            # add a "wisdom of crowds" benchmark per series
ENSEMBLE_METHOD = "median"         # "median" or "mean"
ENSEMBLE_MODEL_TYPE = "Ensemble"

# --- Statistical rigor -----------------------------------------------------
RANDOM_SEED = 12345
BOOTSTRAP_ITERS = 2000             # resamples for confidence intervals / tests
BOOTSTRAP_ALPHA = 0.10             # -> 90% confidence intervals
SIGNIFICANCE_ALPHA = 0.10          # adjacent-rank pairs below this are "ties"
MIN_ORIGINS_FOR_STABILITY = 2      # warn below this many origins


@dataclass(frozen=True)
class ScoreWeights:
    """Weights used to combine the ranking pillars into a final rank.

    The pillars (in priority order):
      1. window    -> accuracy of the 13-15 month cumulative product-group demand
      2. oos       -> general out-of-sample point accuracy across horizons
      3. stability -> consistency of out-of-sample accuracy across origins
      4. quantile  -> prediction-interval quality (weighted quantile loss)

    Ranking is done on *ranks* (1 = best) rather than raw metric values so that
    metrics on different scales combine fairly. The quantile pillar is inert in
    groups where nobody submitted prediction intervals (every model ties), so
    point-only competitions are unaffected.
    """

    window: float = 0.40
    oos: float = 0.25
    stability: float = 0.20
    quantile: float = 0.15

    def as_dict(self) -> dict[str, float]:
        return {
            "window": self.window,
            "oos": self.oos,
            "stability": self.stability,
            "quantile": self.quantile,
        }


DEFAULT_WEIGHTS = ScoreWeights()
