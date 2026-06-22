"""Produce the PR scorecard comment: where each changed model would rank.

Scores everything, then renders a focused summary for the submissions touched by
the PR. Writes output/pr_scorecard.md (the CI workflow posts it as a comment).

Changed submissions are taken from --changed args, or derived from a git diff
against --base-ref.
"""
import argparse
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from scoreboard import cli, config, reports  # noqa: E402


def changed_from_git(base_ref: str) -> list[str]:
    """Submission ids whose folder changed vs base_ref."""
    try:
        out = subprocess.check_output(
            ["git", "diff", "--name-only", f"{base_ref}...HEAD"], text=True, cwd=ROOT
        )
    except subprocess.CalledProcessError:
        out = subprocess.check_output(["git", "diff", "--name-only", base_ref], text=True, cwd=ROOT)
    ids = set()
    for line in out.splitlines():
        parts = Path(line).parts
        if len(parts) >= 2 and parts[0] == "submissions" and not parts[1].startswith("_"):
            ids.add(parts[1])
    return sorted(ids)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--changed", nargs="*", default=None, help="submission ids changed in the PR")
    ap.add_argument("--base-ref", default=None, help="git ref to diff against for changed ids")
    args = ap.parse_args()

    changed = args.changed if args.changed is not None else (
        changed_from_git(args.base_ref) if args.base_ref else []
    )

    # Score everything (no plots; never fail the comment on validation errors).
    result = cli.run(make_plots=False, strict=False)
    md = reports.pr_scorecard(result["leaderboard"], changed)
    config.OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    (config.OUTPUT_DIR / "pr_scorecard.md").write_text(md)
    print(md)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
