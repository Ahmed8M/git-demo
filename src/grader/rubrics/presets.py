"""Shipped rubric presets (brief §3).

The instructor's deduction rubric ships as the "Qassim deduction preset" — a
preset, not the engine. Other presets show the additive and checklist styles.
All are clone-and-edit starting points.
"""
from __future__ import annotations

from grader.levels import defaults_for
from grader.models import CEFRLevel, CountUnit, ErrorCode
from grader.rubrics.template import (
    AdditiveConfig,
    Criterion,
    DeductionConfig,
    HolisticConfig,
    RubricTemplate,
)


def _qassim_codes() -> dict[str, ErrorCode]:
    # Magnitudes from brief §6 (authored against base 5). Descriptions are the
    # scaffold's reading of the marks and are fully editable by the teacher.
    codes = [
        ErrorCode("FR", "Fragment / incomplete sentence", 1.00),
        ErrorCode("NAQ", "Not answering the question (off-task)", 0.50),
        ErrorCode("?", "Unclear meaning / illegible", 0.50),
        ErrorCode("WW", "Wrong word / word choice", 0.25),
        ErrorCode("^", "Missing word (insertion needed)", 0.25),
        ErrorCode("RO", "Run-on sentence", 0.25),
        ErrorCode("sp", "Spelling", 0.25),
        ErrorCode("r", "Repeated error (marker only)", 0.0, counts_toward_repeat=False),
    ]
    return {c.code: c for c in codes}


def qassim_deduction_preset(level: CEFRLevel = CEFRLevel.A1) -> RubricTemplate:
    d = defaults_for(level)
    return RubricTemplate(
        name="Qassim deduction preset",
        scoring_model="deduction",
        level=level,
        count_unit=CountUnit.SENTENCES,
        expected_count=d.expected_sentences,
        l1=["ar"],
        deduction=DeductionConfig(
            base_score=5.0,
            reference_base=5.0,
            floor=0.0,
            error_codes=_qassim_codes(),
            repeat_rule_first_n=2,
            repeat_marker="r",
            # Tiered count penalty, sentence mode (brief §6). 0 is a cliff.
            count_penalty={4: 0.75, 3: 1.50, 2: 2.25, 1: 3.00, 0: 5.00},
            stacking_mode="stack",
            scaling_mode="proportional",
        ),
    )


def cefr_analytic_preset(level: CEFRLevel = CEFRLevel.A2) -> RubricTemplate:
    """A CEFR-aligned analytic rubric (additive bands)."""
    d = defaults_for(level)
    return RubricTemplate(
        name="CEFR analytic rubric",
        scoring_model="additive",
        level=level,
        count_unit=CountUnit.WORDS,
        expected_count=d.expected_words,
        additive=AdditiveConfig(
            criteria=[
                Criterion("Task achievement", 5, weight=1.0),
                Criterion("Grammar", 5, weight=1.0),
                Criterion("Vocabulary", 5, weight=1.0),
                Criterion("Coherence", 5, weight=1.0),
            ],
            total_mode="weighted",
        ),
    )


def band_rubric_preset(level: CEFRLevel = CEFRLevel.B1) -> RubricTemplate:
    """An IELTS/Cambridge-style band rubric (additive bands)."""
    d = defaults_for(level)
    return RubricTemplate(
        name="Band rubric (IELTS-style)",
        scoring_model="additive",
        level=level,
        count_unit=CountUnit.WORDS,
        expected_count=d.expected_words,
        additive=AdditiveConfig(
            criteria=[
                Criterion("Task response", 9, weight=1.0),
                Criterion("Coherence & cohesion", 9, weight=1.0),
                Criterion("Lexical resource", 9, weight=1.0),
                Criterion("Grammatical range & accuracy", 9, weight=1.0),
            ],
            total_mode="weighted",
        ),
    )


def school_checklist_preset(level: CEFRLevel = CEFRLevel.A1) -> RubricTemplate:
    """A simple school checklist (additive, each item worth 1 point)."""
    d = defaults_for(level)
    return RubricTemplate(
        name="School checklist",
        scoring_model="additive",
        level=level,
        count_unit=CountUnit.SENTENCES,
        expected_count=d.expected_sentences,
        additive=AdditiveConfig(
            criteria=[
                Criterion("On topic", 1),
                Criterion("Meets length", 1),
                Criterion("Uses target vocabulary", 1),
                Criterion("Uses target grammar", 1),
                Criterion("Capitalisation & punctuation", 1),
            ],
            total_mode="sum",
        ),
    )


def holistic_preset(level: CEFRLevel = CEFRLevel.A2) -> RubricTemplate:
    """A holistic level-judgment rubric (brief §2C)."""
    d = defaults_for(level)
    return RubricTemplate(
        name="Holistic level judgment",
        scoring_model="holistic",
        level=level,
        count_unit=CountUnit.WORDS,
        expected_count=d.expected_words,
        holistic=HolisticConfig(
            scale_max=None,
            level_targets=[
                f"meets {level.value}",
                f"approaching {level.value}",
                f"below {level.value}",
            ],
        ),
    )


PRESETS = {
    "qassim": qassim_deduction_preset,
    "cefr_analytic": cefr_analytic_preset,
    "band": band_rubric_preset,
    "checklist": school_checklist_preset,
    "holistic": holistic_preset,
}
