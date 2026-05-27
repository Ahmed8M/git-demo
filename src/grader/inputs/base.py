"""Input layer (brief §7).

Two paths, one output: everything converges to ``ConfirmedText`` before
grading. The transcription path REQUIRES an instructor confirm step, which
protects the annotation count from OCR misreads.
"""
from __future__ import annotations

import os

TEXT_EXTENSIONS = {".txt", ".md"}
IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".heic", ".tif", ".tiff"}


def detect_path(filename: str) -> str:
    """Auto-detect which input path a file should take (brief §7).

    Returns one of: "text", "transcription", "ambiguous".
    PDFs are reported as "ambiguous": a text-layer PDF can be extracted, while a
    scanned PDF needs transcription. The caller confirms the fallback.
    """
    ext = os.path.splitext(filename)[1].lower()
    if ext in TEXT_EXTENSIONS:
        return "text"
    if ext in IMAGE_EXTENSIONS:
        return "transcription"
    if ext == ".pdf":
        return "ambiguous"
    return "ambiguous"
