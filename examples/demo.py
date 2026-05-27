"""Convenience entry point: ``python examples/demo.py`` (no install needed)."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "src"))

from grader.demo import run_demo  # noqa: E402

if __name__ == "__main__":
    run_demo()
