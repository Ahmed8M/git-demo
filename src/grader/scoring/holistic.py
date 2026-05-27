"""Holistic scoring (brief §2C, §6).

A single overall score or level judgment, with optional rationale. Annotations
are still produced as feedback but do not subtract automatically — so this is a
pass-through that records a human/LLM judgment.
"""
from __future__ import annotations

from typing import Optional

from grader.models import ScoreResult
from grader.rubrics.template import RubricTemplate


def score_holistic(
    rubric: RubricTemplate,
    overall: Optional[float] = None,
    level_judgment: Optional[str] = None,
    rationale: str = "",
) -> ScoreResult:
    cfg = rubric.holistic
    assert cfg is not None, "holistic rubric requires a HolisticConfig"

    if level_judgment is not None and cfg.level_targets:
        if level_judgment not in cfg.level_targets:
            raise ValueError(
                f"level_judgment {level_judgment!r} not in {cfg.level_targets}"
            )

    return ScoreResult(
        model="holistic",
        score=overall,
        max_score=cfg.scale_max,
        level_judgment=level_judgment,
        rationale=rationale,
    )
