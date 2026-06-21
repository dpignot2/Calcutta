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

# --- Forecasting domain ----------------------------------------------------
SEASON_LENGTH = 12          # monthly data -> seasonal period of 12
MAX_OOS_HORIZON = 18        # evaluate out-of-sample forecasts up to this horizon

# The "special" cumulative-demand window, measured in months from the origin.
# Inclusive on both ends, i.e. horizons 13, 14, 15.
WINDOW_START_MONTH = 13
WINDOW_END_MONTH = 15


@dataclass(frozen=True)
class ScoreWeights:
    """Weights used to combine the three ranking pillars into a final rank.

    The three pillars (per the product spec, in priority order):
      1. window   -> accuracy of the 13-15 month cumulative product-group demand
      2. oos      -> general out-of-sample accuracy across horizons
      3. stability-> consistency of out-of-sample accuracy across origins

    Ranking is done on *ranks* (1 = best) rather than raw metric values so that
    metrics on different scales combine fairly.
    """

    window: float = 0.50
    oos: float = 0.30
    stability: float = 0.20

    def as_dict(self) -> dict[str, float]:
        return {"window": self.window, "oos": self.oos, "stability": self.stability}


DEFAULT_WEIGHTS = ScoreWeights()
