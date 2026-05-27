"""Flag layer (brief §8): surfaces for human judgment, never auto-decisions.

The deterministic flags are implemented here. Judgment-heavy flags
(level-atypical sophistication, AI/copied text) are intentionally LEFT to human
review or an LLM signal — detecting them reliably, especially at low levels, is
hard and the markers differ from L1 writing. We flag, we do not determine.
"""
from __future__ import annotations

from grader.models import (
    AnnotatedSubmission,
    ConfirmedText,
    Flag,
    ScoreResult,
)

NEAR_BLANK_WORDS = 10
LOW_CONFIDENCE = 0.85


def compute_flags(
    confirmed: ConfirmedText,
    annotated: AnnotatedSubmission,
    score: ScoreResult,
) -> list[Flag]:
    flags: list[Flag] = []

    if (
        score.max_score is not None
        and score.score is not None
        and score.score == score.max_score
        and score.max_score > 0
    ):
        flags.append(Flag("perfect_score", "Perfect score — confirm it is warranted."))

    if annotated.word_count < NEAR_BLANK_WORDS:
        flags.append(
            Flag(
                "near_blank",
                f"Near-blank submission ({annotated.word_count} words).",
            )
        )

    if (
        confirmed.path == "transcription"
        and confirmed.transcription_confidence is not None
        and confirmed.transcription_confidence < LOW_CONFIDENCE
    ):
        flags.append(
            Flag(
                "low_transcription_confidence",
                f"Transcription confidence {confirmed.transcription_confidence:.2f} "
                f"< {LOW_CONFIDENCE:.2f} — re-check the confirm step.",
            )
        )

    if any(a.code == "NAQ" for a in annotated.annotations):
        flags.append(
            Flag("off_topic", "Off-task marks present (NAQ) — confirm alignment.")
        )

    return flags
