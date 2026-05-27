# AI Writing Grader (scaffold)

Annotation + scoring engine for an AI writing grader aimed at TESOL and English
teachers. This is a **scaffold** of the engine described in the product brief —
the deterministic core is fully implemented and tested; the AI/vision pieces are
documented extension points (no API keys required to run).

## Architecture: annotation ≠ scoring (brief §1)

Two separate layers, so one engine serves many grading styles:

```
input (text | transcription)  ─►  ConfirmedText
                                       │
                          annotation layer  (always runs)
                                       │  AnnotatedSubmission
                          scoring layer  (model chosen by rubric)
                                       │  ScoreResult
                               flag layer  (review, not auto-decision)
                                       │
                                  GradeReport ─► output (md / json / csv)
```

## Layout

| Path | Brief | What it is |
|------|-------|------------|
| `src/grader/models.py` | §1 | Core data types shared by both layers |
| `src/grader/scoring/deduction.py` | §2A, §6 | **Deduction engine** (generalized Qassim model) — fully implemented |
| `src/grader/scoring/additive.py` | §2B | Additive bands (IELTS/CEFR/criteria) |
| `src/grader/scoring/holistic.py` | §2C | Holistic level judgment |
| `src/grader/rubrics/template.py` | §3, §6 | Rubric templates + clone/edit, per-model config |
| `src/grader/rubrics/presets.py` | §3 | Qassim, CEFR analytic, band, checklist, holistic presets |
| `src/grader/levels.py` | §4 | Level scaling A1–C2 (defaults, not validated cut-offs) |
| `src/grader/l1_hints.py` | §5 | L1 transfer-hint library (Arabic seeded, extensible) |
| `src/grader/inputs/` | §7 | Text + transcription paths → `ConfirmedText` (confirm step required) |
| `src/grader/annotation/` | §1 | `Annotator` protocol, heuristic + LLM annotators |
| `src/grader/flags.py` | §8 | Review flags (flag, never determine) |
| `src/grader/output/feedback.py` | §12 | Markdown sheet, JSON, class CSV |
| `tests/` | — | `unittest` suite (deduction math, stacking, scaling, pipeline, flags) |

## Run it

No dependencies (Python ≥ 3.10, stdlib only).

```bash
# demo (end-to-end, no install)
python examples/demo.py
# or
PYTHONPATH=src python -m grader

# tests
python -m unittest discover -s tests

# optional editable install
pip install -e .          # then: grader-demo
```

## Using the engine

```python
from grader import grade
from grader.inputs.text import TextInput
from grader.annotation.heuristic import HeuristicAnnotator
from grader.rubrics.presets import qassim_deduction_preset
from grader.models import CEFRLevel
from grader.output.feedback import feedback_markdown

rubric = qassim_deduction_preset(level=CEFRLevel.A1)        # ships as a preset
rubric = rubric.clone(name="My A1 rubric")                   # clone-and-edit
rubric.deduction.base_score = 10                             # everything is a parameter

confirmed = TextInput().read("He book is good. I am student.")
report = grade(confirmed, rubric, annotator=HeuristicAnnotator())
print(feedback_markdown(report))
```

## Open items from the brief (§13)

The brief leaves two defaults open. The scaffold picks the values the brief
leans toward and keeps both **configurable per rubric** (see
`rubrics/template.py`):

- **Scaling mode** → `proportional` (brief marks it "recommended"). When the
  base changes (e.g. 5 → 10), proportional rescales deductions to preserve
  relative weight; `absolute` keeps raw values.
- **Stacking mode** → `stack` (the table's listed default). `max`/`replace`
  apply only to *overlapping* annotation spans.

## What is stubbed (needs an LLM / vision model)

These ship as clean interfaces, not fake calls:

- `annotation/llm.py` — `LLMAnnotator`: prompt contract + JSON parser; inject an
  Anthropic client to activate (`pip install ai-writing-grader[llm]`).
- `inputs/transcription.py` — inject a vision callable returning
  `(text, confidence)`; the instructor **confirm step** is enforced.
- Judgment-heavy flags (level-atypical, AI/copied text) are deliberately left to
  human review — we flag, we do not determine (brief §8).

Not yet built (later phases per the brief): roles/access (§9), student-data
controls (§10), standards mapping (§11), multi-sheet workbook + dashboard (§12),
shareable template library (§3).
