"""Annotation layer interface (brief §1).

The annotation layer always runs and is scoring-model agnostic: it identifies
what is wrong/strong and where, producing ``Annotation`` objects.
"""
from __future__ import annotations

from typing import Protocol

from grader.models import Annotation
from grader.rubrics.template import RubricTemplate


class Annotator(Protocol):
    def annotate(self, text: str, rubric: RubricTemplate) -> list[Annotation]:
        ...


class ManualAnnotator:
    """Wraps annotations supplied by a teacher (or a test). Useful to exercise
    the scoring layer deterministically without an LLM."""

    def __init__(self, annotations: list[Annotation]):
        self._annotations = list(annotations)

    def annotate(self, text: str, rubric: RubricTemplate) -> list[Annotation]:
        return list(self._annotations)
