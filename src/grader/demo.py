"""End-to-end demo. Run with ``python -m grader`` or ``python examples/demo.py``.

Shows the two layers working together on the Qassim deduction preset, then the
same submission graded with an additive band rubric.
"""
from __future__ import annotations

from grader.annotation.heuristic import HeuristicAnnotator
from grader.inputs.text import TextInput
from grader.models import Annotation, CEFRLevel
from grader.output.feedback import class_summary_csv, feedback_markdown
from grader.pipeline import grade
from grader.rubrics.presets import cefr_analytic_preset, qassim_deduction_preset

SAMPLE = (
    "My name is Ali. I am student at university. He book is very good and i read "
    "it everyday becuase i like English. My freind he go to the library with me "
    "and we study together for the exam next week which is very important."
)


def run_demo() -> None:
    confirmed = TextInput().read(SAMPLE)

    # --- Deduction model, Qassim preset at A1, Arabic L1 ---------------------
    qassim = qassim_deduction_preset(level=CEFRLevel.A1)
    report = grade(
        confirmed, qassim, annotator=HeuristicAnnotator(), student_id="S001"
    )
    print("=" * 70)
    print("DEDUCTION MODEL (heuristic annotator)")
    print("=" * 70)
    print(feedback_markdown(report))

    # --- Same student, additive band rubric (teacher-entered bands) ---------
    analytic = cefr_analytic_preset(level=CEFRLevel.A2)
    awards = {
        "Task achievement": 3,
        "Grammar": 2,
        "Vocabulary": 3,
        "Coherence": 3,
    }
    report2 = grade(confirmed, analytic, awards=awards, student_id="S001")
    print("=" * 70)
    print("ADDITIVE MODEL (teacher-entered bands)")
    print("=" * 70)
    print(feedback_markdown(report2))

    # --- Manual annotations to show exact deduction math --------------------
    manual = [
        Annotation("FR", 0, 13, "fragment"),
        Annotation("sp", 20, 27, "spelling"),
        Annotation("WW", 30, 33, "wrong word"),
    ]
    report3 = grade(
        confirmed, qassim, manual_annotations=manual, student_id="S002"
    )
    print("=" * 70)
    print("CLASS SUMMARY (CSV)")
    print("=" * 70)
    print(class_summary_csv([report, report3]))


if __name__ == "__main__":
    run_demo()
