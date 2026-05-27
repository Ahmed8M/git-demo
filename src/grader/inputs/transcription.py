"""Transcription path (brief §7): handwriting photo or scanned PDF.

Flow: vision LLM produces a draft transcription + confidence, the instructor
CONFIRMS (and edits) it, and only then does it become ``ConfirmedText``. The
confirm step is required because transcription accuracy varies with handwriting
and protects the downstream annotation count.

The actual vision call is an injected callable so the scaffold stays
dependency-free; wire a vision LLM there (see the claude-api skill).
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, Optional

from grader.models import ConfirmedText

# A transcriber takes a source path and returns (draft_text, confidence 0..1).
Transcriber = Callable[[str], tuple[str, float]]


@dataclass
class TranscriptionDraft:
    text: str
    confidence: float
    source_path: str


class TranscriptionInput:
    def __init__(self, transcriber: Optional[Transcriber] = None):
        self._transcriber = transcriber

    def transcribe(self, source_path: str) -> TranscriptionDraft:
        if self._transcriber is None:
            raise NotImplementedError(
                "No transcriber wired. Inject a vision-LLM callable that returns "
                "(text, confidence). See the claude-api skill."
            )
        text, confidence = self._transcriber(source_path)
        return TranscriptionDraft(text=text, confidence=confidence, source_path=source_path)

    def confirm(self, draft: TranscriptionDraft, edited_text: Optional[str] = None) -> ConfirmedText:
        """Instructor confirm step — required on this path (brief §7)."""
        final = draft.text if edited_text is None else edited_text
        return ConfirmedText(
            text=final,
            path="transcription",
            confirmed=True,
            transcription_confidence=draft.confidence,
        )
