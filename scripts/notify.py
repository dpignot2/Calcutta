"""Post champion changes to Slack (or any webhook). No-op without the secret.

Reads output/champion_changes.json (written by run_scoring) and, if there are
changes and SLACK_WEBHOOK_URL is set, posts a short message. Safe to always run
in CI: it does nothing when there is no webhook or no change.
"""
import json
import os
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CHANGES = ROOT / "output" / "champion_changes.json"


def main() -> int:
    if not CHANGES.exists():
        print("No champion_changes.json; nothing to notify.")
        return 0
    changes = json.loads(CHANGES.read_text())
    if not changes:
        print("No champion changes this run.")
        return 0

    webhook = os.environ.get("SLACK_WEBHOOK_URL")
    lines = ["*🏆 Forecast scoreboard — new champions*"]
    for c in changes:
        new = c["new"]
        prev = c.get("previous")
        verb = f"unseats {prev['model_name']}" if prev else "is the first champion"
        lines.append(f"• *{c['series']}*: {new['model_name']} ({new['submitter']}) {verb} "
                     f"— window WAPE {new['window_wape']:.2f}%")
    text = "\n".join(lines)

    if not webhook:
        print("SLACK_WEBHOOK_URL not set; would have posted:\n" + text)
        return 0

    req = urllib.request.Request(
        webhook, data=json.dumps({"text": text}).encode(),
        headers={"Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            print(f"Posted champion update ({resp.status}).")
    except Exception as e:  # noqa: BLE001 - notification must never break CI
        print(f"Notification failed (non-fatal): {e}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
