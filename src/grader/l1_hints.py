"""L1 transfer-hint library (brief §5).

Per-L1 hint sets seed the annotation layer with patterns commonly transferred
from a learner's first language. Hints improve detection *relevance*; they are
not rules and are not guaranteed to match a given cohort (brief §5, §13).

The library is intentionally extensible: add a new ISO code -> list[L1Hint].
"""
from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class L1Hint:
    pattern_name: str
    description: str
    suggested_code: str  # which error code this typically maps to
    examples: tuple[str, ...] = field(default_factory=tuple)


# Seeded from the AHEE 101 (Arabic L1) observations in the brief.
L1_HINTS: dict[str, list[L1Hint]] = {
    "ar": [
        L1Hint(
            "pronoun_he_his",
            "he/his confusion (gender/possessive transfer)",
            "WW",
            ("He book is new.", "His go to school."),
        ),
        L1Hint(
            "third_person_s",
            "missing 3rd-person singular -s",
            "^",
            ("She go to school.", "He play football."),
        ),
        L1Hint(
            "missing_function_words",
            "missing articles / function words",
            "^",
            ("I am student.", "He went school."),
        ),
        L1Hint(
            "off_task_self_intro",
            "self-introduction given in answer to an other-person prompt -> off-task",
            "NAQ",
            ("Prompt: Describe your friend. Answer: My name is ...",),
        ),
        L1Hint(
            "run_on",
            "run-on sentences (clauses joined without punctuation)",
            "RO",
            ("I woke up I ate breakfast I went to school.",),
        ),
    ],
}


def hints_for(*l1_codes: str) -> list[L1Hint]:
    out: list[L1Hint] = []
    for code in l1_codes:
        out.extend(L1_HINTS.get(code, []))
    return out
