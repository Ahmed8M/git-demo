"""A zero-dependency, deterministic annotator.

This is a *placeholder* for the real LLM annotator (see ``llm.py``). It does a
few simple, explainable detections so the pipeline and demo run without any
external API. It is intentionally conservative, not a grading authority.
"""
from __future__ import annotations

import re

from grader.l1_hints import hints_for
from grader.models import Annotation
from grader.rubrics.template import RubricTemplate

# A tiny seed list; the real annotator would not rely on this.
COMMON_MISSPELLINGS = {
    "recieve": "receive",
    "teh": "the",
    "alot": "a lot",
    "becuase": "because",
    "freind": "friend",
    "wich": "which",
    "definately": "definitely",
}

RUN_ON_MAX_WORDS = 25


class HeuristicAnnotator:
    def __init__(self, run_on_max_words: int = RUN_ON_MAX_WORDS):
        self.run_on_max_words = run_on_max_words

    def annotate(self, text: str, rubric: RubricTemplate) -> list[Annotation]:
        out: list[Annotation] = []
        out.extend(self._spelling(text))
        out.extend(self._double_words(text))
        out.extend(self._run_ons(text))
        out.extend(self._l1_pronoun_he(text, rubric))
        out.sort(key=lambda a: (a.start if a.start is not None else -1))
        return out

    def _spelling(self, text: str) -> list[Annotation]:
        out = []
        for m in re.finditer(r"[A-Za-z']+", text):
            word = m.group(0)
            if word.lower() in COMMON_MISSPELLINGS:
                out.append(
                    Annotation(
                        "sp", m.start(), m.end(),
                        f"spelling: {word} -> {COMMON_MISSPELLINGS[word.lower()]}",
                        source="heuristic",
                    )
                )
        return out

    def _double_words(self, text: str) -> list[Annotation]:
        out = []
        for m in re.finditer(r"\b(\w+)\s+\1\b", text, flags=re.IGNORECASE):
            out.append(
                Annotation(
                    "WW", m.start(), m.end(),
                    f"repeated word: {m.group(0)!r}",
                    source="heuristic",
                )
            )
        return out

    def _run_ons(self, text: str) -> list[Annotation]:
        out = []
        pos = 0
        for chunk in re.split(r"([.!?]+)", text):
            if not chunk or re.fullmatch(r"[.!?]+", chunk):
                pos += len(chunk)
                continue
            if len(chunk.split()) > self.run_on_max_words:
                start = pos + (len(chunk) - len(chunk.lstrip()))
                out.append(
                    Annotation(
                        "RO", start, pos + len(chunk.rstrip()),
                        f"possible run-on ({len(chunk.split())} words)",
                        source="heuristic",
                    )
                )
            pos += len(chunk)
        return out

    def _l1_pronoun_he(self, text: str, rubric: RubricTemplate) -> list[Annotation]:
        # Only fires when Arabic L1 hints are selected for the class.
        if "ar" not in rubric.l1:
            return []
        if not any(h.pattern_name == "pronoun_he_his" for h in hints_for("ar")):
            return []
        out = []
        for m in re.finditer(r"\bHe\s+(book|car|name|house|sister|brother)\b", text):
            out.append(
                Annotation(
                    "WW", m.start(), m.end(),
                    "L1 hint (ar): possible he/his confusion",
                    source="hint",
                )
            )
        return out
