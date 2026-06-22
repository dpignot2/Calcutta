"""Standalone validation gate. Exits non-zero on any ERROR.

Use as a required CI check so malformed or leaking submissions are caught before
scoring. Writes output/validation_report.md.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from scoreboard import config, validation  # noqa: E402
from scoreboard.io import discover_submissions, load_ground_truth  # noqa: E402


def main() -> int:
    actuals = load_ground_truth()
    submissions = discover_submissions()
    issues = validation.validate_all(submissions, actuals)
    config.OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    report = validation.report_markdown(issues)
    (config.OUTPUT_DIR / "validation_report.md").write_text(report)
    print(report)
    return 1 if validation.has_errors(issues) else 0


if __name__ == "__main__":
    raise SystemExit(main())
