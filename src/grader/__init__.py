"""AI Writing Grader — annotation/scoring engine for TESOL & English teachers.

Architecture (see README): the annotation layer and the scoring layer are
separate, so one annotation engine feeds deduction, additive-band, or holistic
scoring. The Qassim deduction rubric ships as one preset, not the engine.
"""
from grader.models import (
    Annotation,
    AnnotatedSubmission,
    CEFRLevel,
    ConfirmedText,
    CountUnit,
    ErrorCode,
    Flag,
    GradeReport,
    ScoreResult,
)
from grader.pipeline import grade

__all__ = [
    "Annotation",
    "AnnotatedSubmission",
    "CEFRLevel",
    "ConfirmedText",
    "CountUnit",
    "ErrorCode",
    "Flag",
    "GradeReport",
    "ScoreResult",
    "grade",
]

__version__ = "0.1.0"
