"""Level scaling (brief §4).

The level setting adjusts *defaults* (expected count, vocabulary scope, error
tolerance) — it does not change the rubric itself. These values are starting
points, NOT validated cut-offs for any cohort (brief §4, §13).
"""
from __future__ import annotations

from dataclasses import dataclass

from grader.models import CEFRLevel


@dataclass(frozen=True)
class LevelDefaults:
    expected_sentences: int
    expected_words: int
    vocabulary_scope: str
    error_tolerance: str  # qualitative starting point


LEVEL_DEFAULTS: dict[CEFRLevel, LevelDefaults] = {
    CEFRLevel.A1: LevelDefaults(5, 50, "high-frequency everyday words", "high"),
    CEFRLevel.A2: LevelDefaults(6, 80, "familiar concrete topics", "high"),
    CEFRLevel.B1: LevelDefaults(8, 130, "common abstract topics", "medium"),
    CEFRLevel.B2: LevelDefaults(10, 200, "broad, some specialised", "medium"),
    CEFRLevel.C1: LevelDefaults(12, 280, "wide, idiomatic", "low"),
    CEFRLevel.C2: LevelDefaults(14, 350, "near-native range", "low"),
}


def defaults_for(level: CEFRLevel) -> LevelDefaults:
    return LEVEL_DEFAULTS[level]
