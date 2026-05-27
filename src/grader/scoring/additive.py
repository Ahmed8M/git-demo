"""Additive-bands scoring (brief §2B, §6).

Awards points against named criteria. ``awards`` maps criterion name -> band,
typically produced by the annotation layer or entered by the teacher.
"""
from __future__ import annotations

from typing import Optional

from grader.models import CriterionScore, ScoreResult
from grader.rubrics.template import RubricTemplate


def score_additive(
    rubric: RubricTemplate, awards: Optional[dict[str, float]] = None
) -> ScoreResult:
    cfg = rubric.additive
    assert cfg is not None, "additive rubric requires an AdditiveConfig"
    awards = awards or {}

    lines: list[CriterionScore] = []
    total = 0.0
    max_total = 0.0
    for c in cfg.criteria:
        band = float(awards.get(c.name, 0.0))
        weight = c.weight if cfg.total_mode == "weighted" else 1.0
        total += band * weight
        max_total += c.band_scale * weight
        lines.append(
            CriterionScore(
                c.name, band, c.band_scale, weight,
                c.descriptors.get(int(band), ""),
            )
        )

    return ScoreResult(
        model="additive",
        score=round(total, 4),
        max_score=round(max_total, 4),
        breakdown=lines,
    )
