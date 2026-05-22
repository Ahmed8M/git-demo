"""Core data types shared across the annotation and scoring layers.

The product brief (README) separates two layers:
- annotation layer: identifies what is wrong/strong and *where* (``Annotation``)
- scoring layer: turns annotations into a number/level (``ScoreResult``)

These types are deliberately scoring-model agnostic so a single annotation
engine can feed deduction, additive-band, or holistic scoring.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Optional


class CEFRLevel(str, Enum):
    A1 = "A1"
    A2 = "A2"
    B1 = "B1"
    B2 = "B2"
    C1 = "C1"
    C2 = "C2"


class CountUnit(str, Enum):
    SENTENCES = "sentences"
    WORDS = "words"


@dataclass(frozen=True)
class ErrorCode:
    """A marking code and its deduction (brief §6, deduction model).

    ``deduction`` is a positive magnitude (points removed) expressed against
    the rubric's ``reference_base``. A code with ``deduction == 0`` is a pure
    marker (e.g. the repeat marker ``r``).
    """

    code: str
    description: str
    deduction: float = 0.0
    counts_toward_repeat: bool = True


@dataclass
class Annotation:
    """A single piece of feedback located in the confirmed text.

    ``start``/``end`` are character offsets into the confirmed text. They may
    be ``None`` for a document-level observation (e.g. an off-task judgment),
    which never participates in span-based stacking.
    """

    code: str
    start: Optional[int] = None
    end: Optional[int] = None
    message: str = ""
    source: str = "llm"  # llm | heuristic | hint | manual

    @property
    def has_span(self) -> bool:
        return self.start is not None and self.end is not None

    def excerpt(self, text: str) -> str:
        if not self.has_span:
            return ""
        return text[self.start : self.end]


@dataclass
class AnnotatedSubmission:
    """Output of the annotation layer, before any scoring is applied."""

    text: str
    annotations: list[Annotation] = field(default_factory=list)
    word_count: int = 0
    sentence_count: int = 0


@dataclass
class DeductionLine:
    """One row in a deduction-model breakdown."""

    code: str
    span: Optional[tuple[int, int]]
    raw_deduction: float
    applied_deduction: float
    status: str  # applied | repeat | suppressed_by_stacking | count_penalty
    note: str = ""


@dataclass
class CriterionScore:
    """One row in an additive-model breakdown."""

    name: str
    awarded: float
    band_scale: float
    weight: float
    descriptor: str = ""


@dataclass
class ScoreResult:
    """Result of the scoring layer, regardless of model."""

    model: str  # deduction | additive | holistic
    score: Optional[float]
    max_score: Optional[float]
    level_judgment: Optional[str] = None
    rationale: str = ""
    breakdown: list = field(default_factory=list)


@dataclass
class Flag:
    """A review flag (brief §8). Flags surface for human judgment; they never
    auto-decide a grade."""

    kind: str
    message: str
    severity: str = "review"


@dataclass
class ConfirmedText:
    """The single output both input paths converge to before grading (§7)."""

    text: str
    path: str  # "text" | "transcription"
    confirmed: bool = True
    transcription_confidence: Optional[float] = None


@dataclass
class GradeReport:
    """End-to-end result for one submission."""

    rubric_name: str
    confirmed_text: ConfirmedText
    annotated: AnnotatedSubmission
    score: ScoreResult
    flags: list[Flag] = field(default_factory=list)
    student_id: Optional[str] = None


def count_words(text: str) -> int:
    return len(text.split())


def count_sentences(text: str) -> int:
    """Naive sentence count: non-empty runs separated by . ! ? (and ellipses).

    Documented as a starting point, not a linguistic parser.
    """
    import re

    parts = re.split(r"[.!?]+", text)
    return sum(1 for p in parts if p.strip())
