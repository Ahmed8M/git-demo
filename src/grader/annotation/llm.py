"""LLM annotator — extension point (brief §1).

This is where the real annotation engine lives: a vision/text LLM reads the
confirmed text and returns spans, codes, and comments. The scaffold ships the
*interface* and the prompt contract, not a hard-wired API call, so it stays
dependency-free and credential-free until a teacher wires in a client.

To implement: pass an Anthropic client (``pip install ai-writing-grader[llm]``)
and parse the model's JSON into ``Annotation`` objects. See the ``claude-api``
skill for SDK setup, prompt caching, and model selection.
"""
from __future__ import annotations

import json
from typing import Any, Optional

from grader.models import Annotation
from grader.rubrics.template import RubricTemplate

# The model is asked to return a JSON array of objects with this shape:
#   {"code": "FR", "start": 0, "end": 12, "message": "..."}
# where ``code`` is one of the rubric's error codes (or a criterion name for
# additive rubrics) and start/end are character offsets into the text.
ANNOTATION_JSON_CONTRACT = (
    'Return ONLY a JSON array of {"code","start","end","message"} objects. '
    "code must be one of the rubric codes; start/end are character offsets."
)


class LLMAnnotator:
    def __init__(
        self,
        client: Any = None,
        model: str = "claude-opus-4-7",
        max_tokens: int = 2048,
    ):
        self.client = client
        self.model = model
        self.max_tokens = max_tokens

    def build_prompt(self, text: str, rubric: RubricTemplate) -> str:
        codes = self._code_list(rubric)
        return (
            f"You are grading at level {rubric.level.value}.\n"
            f"Topic: {rubric.context.topic or '(none given)'}.\n"
            f"Available codes: {codes}.\n"
            f"{ANNOTATION_JSON_CONTRACT}\n\n"
            f"Student text:\n{text}"
        )

    def _code_list(self, rubric: RubricTemplate) -> str:
        if rubric.scoring_model == "deduction" and rubric.deduction:
            return ", ".join(rubric.deduction.error_codes)
        if rubric.scoring_model == "additive" and rubric.additive:
            return ", ".join(c.name for c in rubric.additive.criteria)
        return "(holistic: free-form comments)"

    def annotate(self, text: str, rubric: RubricTemplate) -> list[Annotation]:
        if self.client is None:
            raise NotImplementedError(
                "LLMAnnotator needs a client. Wire an Anthropic client here and "
                "parse the response with parse_response(). Until then use "
                "HeuristicAnnotator or ManualAnnotator. See the claude-api skill."
            )
        prompt = self.build_prompt(text, rubric)
        resp = self.client.messages.create(
            model=self.model,
            max_tokens=self.max_tokens,
            messages=[{"role": "user", "content": prompt}],
        )
        raw = resp.content[0].text  # type: ignore[attr-defined]
        return self.parse_response(raw)

    @staticmethod
    def parse_response(raw: str) -> list[Annotation]:
        data = json.loads(raw)
        return [
            Annotation(
                code=item["code"],
                start=item.get("start"),
                end=item.get("end"),
                message=item.get("message", ""),
                source="llm",
            )
            for item in data
        ]
