import pathlib
import sys

# Make ``src`` importable so tests run without an editable install.
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "src"))
