"""Tiny CLI to try the grader on your own text.

Examples:
    PYTHONPATH=src python -m grader.cli --text "He book is good. I am student."
    PYTHONPATH=src python -m grader.cli --file essay.txt --preset cefr_analytic \
        --bands "Task achievement=3,Grammar=2,Vocabulary=3,Coherence=3"
    PYTHONPATH=src python -m grader.cli --preset qassim --level A2 --base 10 --text "..."
"""
from __future__ import annotations

import argparse
import json
import sys

from grader.annotation.heuristic import HeuristicAnnotator
from grader.inputs.text import TextInput
from grader.models import CEFRLevel
from grader.output.feedback import feedback_markdown, report_to_dict
from grader.pipeline import grade
from grader.rubrics.presets import PRESETS


def _parse_bands(raw: str) -> dict[str, float]:
    bands: dict[str, float] = {}
    for part in filter(None, (p.strip() for p in raw.split(","))):
        name, _, value = part.partition("=")
        bands[name.strip()] = float(value)
    return bands


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Grade a writing sample.")
    src = parser.add_mutually_exclusive_group(required=True)
    src.add_argument("--text", help="text to grade")
    src.add_argument("--file", help="path to a .txt/.md file to grade")
    parser.add_argument("--preset", default="qassim", choices=sorted(PRESETS))
    parser.add_argument("--level", default="A1", choices=[l.value for l in CEFRLevel])
    parser.add_argument("--base", type=float, help="override deduction base score")
    parser.add_argument(
        "--bands", default="", help="additive bands, e.g. 'Grammar=3,Vocabulary=4'"
    )
    parser.add_argument("--student", default="student", help="student id label")
    parser.add_argument("--json", action="store_true", help="emit JSON instead of Markdown")
    args = parser.parse_args(argv)

    text = args.text if args.text is not None else open(args.file, encoding="utf-8").read()

    rubric = PRESETS[args.preset](level=CEFRLevel(args.level))
    if args.base is not None and rubric.deduction is not None:
        rubric.deduction.base_score = args.base

    confirmed = TextInput().read(text)
    annotator = HeuristicAnnotator() if rubric.scoring_model == "deduction" else None
    report = grade(
        confirmed,
        rubric,
        annotator=annotator,
        awards=_parse_bands(args.bands) if args.bands else None,
        student_id=args.student,
    )

    if args.json:
        print(json.dumps(report_to_dict(report), indent=2))
    else:
        print(feedback_markdown(report))
    return 0


if __name__ == "__main__":
    sys.exit(main())
