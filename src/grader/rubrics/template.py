"""Rubric templates and per-model configuration (brief §3, §6).

A template carries everything needed to grade: the scoring model, its
parameters, the scale, and level defaults. Teachers clone/edit/build these.
"""
from __future__ import annotations

import copy
from dataclasses import dataclass, field, replace
from typing import Optional

from grader.models import CEFRLevel, CountUnit, ErrorCode


# --- Open items (brief §13) -------------------------------------------------
# The brief leaves two defaults open. The scaffold picks the values the brief
# leans toward and keeps them configurable per-rubric:
#   * scaling_mode  -> "proportional" (brief marks this "recommended")
#   * stacking_mode -> "stack"        (the table's listed default)
# Change them on the DeductionConfig instance, not in code.
DEFAULT_SCALING_MODE = "proportional"  # proportional | absolute
DEFAULT_STACKING_MODE = "stack"  # stack | replace | max


@dataclass
class AssignmentContext:
    """Replaces textbook dependency (brief §6, universal)."""

    topic: str = ""
    target_vocabulary: list[str] = field(default_factory=list)
    target_grammar: list[str] = field(default_factory=list)


@dataclass
class DeductionConfig:
    """Parameters for the deduction model (brief §2A, §6)."""

    base_score: float = 5.0
    reference_base: float = 5.0  # base the deduction magnitudes were authored against
    floor: float = 0.0
    error_codes: dict[str, ErrorCode] = field(default_factory=dict)
    # Repeat rule: the first N occurrences of a code deduct; the rest are
    # marked with ``repeat_marker`` and do not deduct (brief §6).
    repeat_rule_first_n: int = 2
    repeat_marker: str = "r"
    repeat_overrides: dict[str, int] = field(default_factory=dict)  # per-code, "later" in brief
    # Count penalty keyed by actual count (in the rubric's unit); applied only
    # when the actual count is below the rubric's expected_count (brief §6).
    count_penalty: dict[int, float] = field(default_factory=dict)
    stacking_mode: str = DEFAULT_STACKING_MODE
    scaling_mode: str = DEFAULT_SCALING_MODE

    def first_n_for(self, code: str) -> int:
        return self.repeat_overrides.get(code, self.repeat_rule_first_n)


@dataclass
class Criterion:
    """One named criterion for the additive model (brief §2B)."""

    name: str
    band_scale: float
    weight: float = 1.0
    descriptors: dict[int, str] = field(default_factory=dict)


@dataclass
class AdditiveConfig:
    """Parameters for the additive-bands model (brief §2B, §6)."""

    criteria: list[Criterion] = field(default_factory=list)
    total_mode: str = "weighted"  # weighted | sum


@dataclass
class HolisticConfig:
    """Parameters for the holistic model (brief §2C, §6)."""

    scale_max: Optional[float] = None  # numeric overall scale, if used
    level_targets: list[str] = field(default_factory=list)  # e.g. ["meets A2", ...]


@dataclass
class RubricTemplate:
    """A complete, cloneable grading template."""

    name: str
    scoring_model: str  # deduction | additive | holistic
    level: CEFRLevel
    count_unit: CountUnit
    expected_count: int
    l1: list[str] = field(default_factory=list)
    context: AssignmentContext = field(default_factory=AssignmentContext)
    deduction: Optional[DeductionConfig] = None
    additive: Optional[AdditiveConfig] = None
    holistic: Optional[HolisticConfig] = None

    def clone(self, name: Optional[str] = None, **overrides) -> "RubricTemplate":
        """Deep-copy this template so edits never mutate the source preset."""
        new = copy.deepcopy(self)
        if name is not None:
            new.name = name
        return replace(new, **overrides) if overrides else new

    def active_config(self):
        return getattr(self, self.scoring_model)
