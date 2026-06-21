"""Convenience wrapper so you can run scoring without -m. See scoreboard.cli."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from scoreboard.cli import main  # noqa: E402

if __name__ == "__main__":
    main()
