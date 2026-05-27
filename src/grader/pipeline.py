"""Pipeline: confirmed text -> annotate -> score -> flag (brief §1, §7, §8).

This orchestrator ties the two layers together while keeping them separate:
the annotation layer always runs; the scoring layer is chosen by the rubric.
"""
from __future__ import annotations

from typing import Optional

from grader.flags import compute_flags
from grader.models import (
    AnnotatedSubmission,
    Annotation,
    ConfirmedText,
    GradeReport,
    count_sentences,
    count_words,
)
from grader.rubrics.template import RubricTemplate
from grader.scoring.additive import score_additive
from grader.scoring.deduction import score_deduction
from grader.scoring.holistic import score_holistic


def annotate(
    confirmed: ConfirmedText,
    rubric: RubricTemplate,
    annotator=None,
    manual_annotations: Optional[list[Annotation]] = None,
) -> AnnotatedSubmission:
    if annotator is not None:
        annotations = annotator.annotate(confirmed.text, rubric)
    else:
        annotations = list(manual_annotations or [])
    return AnnotatedSubmission(
        text=confirmed.text,
        annotations=annotations,
        word_count=count_words(confirmed.text),
        sentence_count=count_sentences(confirmed.text),
    )


def grade(
    confirmed: ConfirmedText,
    rubric: RubricTemplate,
    annotator=None,
    *,
    manual_annotations: Optional[list[Annotation]] = None,
    awards: Optional[dict[str, float]] = None,
    holistic_overall: Optional[float] = None,
    holistic_level: Optional[str] = None,
    holistic_rationale: str = "",
    student_id: Optional[str] = None,
) -> GradeReport:
    if not confirmed.confirmed:
        raise ValueError(
            "Refusing to grade unconfirmed text (transcription confirm step skipped)."
        )

    annotated = annotate(confirmed, rubric, annotator, manual_annotations)

    if rubric.scoring_model == "deduction":
        score = score_deduction(annotated, rubric)
    elif rubric.scoring_model == "additive":
        score = score_additive(rubric, awards)
    elif rubric.scoring_model == "holistic":
        score = score_holistic(
            rubric, holistic_overall, holistic_level, holistic_rationale
        )
    else:
        raise ValueError(f"unknown scoring model: {rubric.scoring_model}")

    flags = compute_flags(confirmed, annotated, score)
    return GradeReport(
        rubric_name=rubric.name,
        confirmed_text=confirmed,
        annotated=annotated,
        score=score,
        flags=flags,
        student_id=student_id,
    )
