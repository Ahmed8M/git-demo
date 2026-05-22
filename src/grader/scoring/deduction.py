"""Deduction-based scoring (brief §2A, §6) — the generalized Qassim model.

Pure, deterministic math. Order of operations:
  1. scaling factor (proportional vs absolute) for when the base changes
  2. stacking (decide which overlapping annotations are active)
  3. repeat rule (per code, on the active set)
  4. sum applied deductions
  5. count penalty (under-length, tiered)
  6. score = clamp(base - total, floor, base)
"""
from __future__ import annotations

from grader.models import (
    AnnotatedSubmission,
    Annotation,
    DeductionLine,
    ScoreResult,
)
from grader.rubrics.template import DeductionConfig, RubricTemplate


def _scaling_factor(cfg: DeductionConfig) -> float:
    if cfg.scaling_mode == "absolute" or not cfg.reference_base:
        return 1.0
    return cfg.base_score / cfg.reference_base


def _cluster_overlaps(spanned: list[Annotation]) -> list[list[Annotation]]:
    spanned = sorted(spanned, key=lambda a: (a.start, a.end))
    clusters: list[list[Annotation]] = []
    current: list[Annotation] = []
    current_end = -1
    for a in spanned:
        if current and a.start < current_end:
            current.append(a)
            current_end = max(current_end, a.end)
        else:
            if current:
                clusters.append(current)
            current = [a]
            current_end = a.end
    if current:
        clusters.append(current)
    return clusters


def _deduction_of(cfg: DeductionConfig, a: Annotation) -> float:
    ec = cfg.error_codes.get(a.code)
    return ec.deduction if ec else 0.0


def _apply_stacking(
    cfg: DeductionConfig, anns: list[Annotation]
) -> tuple[list[Annotation], list[Annotation]]:
    """Return (active, suppressed). Document-level annotations are always active."""
    if cfg.stacking_mode == "stack":
        return list(anns), []

    doc_level = [a for a in anns if not a.has_span]
    spanned = [a for a in anns if a.has_span]
    active: list[Annotation] = list(doc_level)
    suppressed: list[Annotation] = []

    for cluster in _cluster_overlaps(spanned):
        if len(cluster) == 1:
            active.append(cluster[0])
            continue
        if cfg.stacking_mode == "max":
            keep = max(cluster, key=lambda a: _deduction_of(cfg, a))
        elif cfg.stacking_mode == "replace":
            keep = cluster[-1]  # last by position wins
        else:
            keep = cluster[0]
        for a in cluster:
            (active if a is keep else suppressed).append(a)
    return active, suppressed


def score_deduction(
    annotated: AnnotatedSubmission, rubric: RubricTemplate
) -> ScoreResult:
    cfg = rubric.deduction
    assert cfg is not None, "deduction rubric requires a DeductionConfig"

    factor = _scaling_factor(cfg)
    anns = sorted(
        annotated.annotations,
        key=lambda a: (a.start if a.start is not None else -1, a.end or -1),
    )
    active, suppressed = _apply_stacking(cfg, anns)

    lines: list[DeductionLine] = []
    total = 0.0
    seen: dict[str, int] = {}

    for a in active:
        span = (a.start, a.end) if a.has_span else None
        ec = cfg.error_codes.get(a.code)
        raw = ec.deduction if ec else 0.0

        if ec and ec.counts_toward_repeat and raw > 0:
            seen[a.code] = seen.get(a.code, 0) + 1
            if seen[a.code] > cfg.first_n_for(a.code):
                lines.append(
                    DeductionLine(
                        a.code, span, raw, 0.0, "repeat",
                        f"{cfg.repeat_marker}: occurrence {seen[a.code]}",
                    )
                )
                continue

        applied = raw * factor
        total += applied
        lines.append(DeductionLine(a.code, span, raw, applied, "applied", a.message))

    for a in suppressed:
        span = (a.start, a.end) if a.has_span else None
        lines.append(
            DeductionLine(
                a.code, span, _deduction_of(cfg, a), 0.0,
                "suppressed_by_stacking", f"mode={cfg.stacking_mode}",
            )
        )

    # Count penalty: under-length only, keyed by actual count in the unit.
    actual = (
        annotated.sentence_count
        if rubric.count_unit.value == "sentences"
        else annotated.word_count
    )
    if actual < rubric.expected_count and actual in cfg.count_penalty:
        cp = cfg.count_penalty[actual] * factor
        total += cp
        lines.append(
            DeductionLine(
                f"count<{rubric.expected_count}", None, cfg.count_penalty[actual],
                cp, "count_penalty", f"{actual} {rubric.count_unit.value}",
            )
        )

    score = max(cfg.floor, cfg.base_score - total)
    return ScoreResult(
        model="deduction",
        score=round(score, 4),
        max_score=cfg.base_score,
        breakdown=lines,
    )
