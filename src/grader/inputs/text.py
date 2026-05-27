"""Text-extractable path (brief §7): typed/pasted text or a text-layer PDF."""
from __future__ import annotations

from grader.models import ConfirmedText


class TextInput:
    def read(self, text: str) -> ConfirmedText:
        return ConfirmedText(text=text, path="text", confirmed=True)
