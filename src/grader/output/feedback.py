"""Output formats (brief §12).

Zero-dependency renderers: a JSON-serialisable dict, a printable per-student
Markdown feedback sheet, and a CSV class summary. The multi-sheet workbook and
interactive dashboard from the brief build on these and are a later phase.
"""
from __future__ import annotations

import csv
import io
from dataclasses import asdict
from typing import Iterable

from grader.models import CriterionScore, DeductionLine, GradeReport


def report_to_dict(report: GradeReport) -> dict:
    return {
        "student_id": report.student_id,
        "rubric": report.rubric_name,
        "input_path": report.confirmed_text.path,
        "score": report.score.score,
        "max_score": report.score.max_score,
        "level_judgment": report.score.level_judgment,
        "rationale": report.score.rationale,
        "word_count": report.annotated.word_count,
        "sentence_count": report.annotated.sentence_count,
        "annotations": [asdict(a) for a in report.annotated.annotations],
        "breakdown": [asdict(b) for b in report.score.breakdown],
        "flags": [asdict(f) for f in report.flags],
    }


def feedback_markdown(report: GradeReport) -> str:
    s = report.score
    lines = [f"# Feedback — {report.student_id or 'student'}"]
    lines.append(f"**Rubric:** {report.rubric_name}  ")
    if s.score is not None and s.max_score is not None:
        lines.append(f"**Score:** {s.score} / {s.max_score}  ")
    elif s.score is not None:
        lines.append(f"**Score:** {s.score}  ")
    if s.level_judgment:
        lines.append(f"**Level:** {s.level_judgment}  ")
    if s.rationale:
        lines.append(f"**Rationale:** {s.rationale}  ")
    lines.append(
        f"**Length:** {report.annotated.word_count} words, "
        f"{report.annotated.sentence_count} sentences\n"
    )

    if report.annotated.annotations:
        lines.append("## Annotations")
        for a in report.annotated.annotations:
            loc = f"[{a.start}:{a.end}]" if a.has_span else "[doc]"
            excerpt = a.excerpt(report.annotated.text)
            ex = f" — {excerpt!r}" if excerpt else ""
            msg = f" — {a.message}" if a.message else ""
            lines.append(f"- `{a.code}` {loc}{ex}{msg}")
        lines.append("")

    if s.breakdown:
        lines.append("## Score breakdown")
        for row in s.breakdown:
            lines.append(f"- {_breakdown_row(row)}")
        lines.append("")

    if report.flags:
        lines.append("## Review flags")
        for f in report.flags:
            lines.append(f"- **{f.kind}**: {f.message}")
        lines.append("")

    return "\n".join(lines)


def _breakdown_row(row) -> str:
    if isinstance(row, DeductionLine):
        applied = f"-{row.applied_deduction:g}" if row.applied_deduction else "0"
        note = f" ({row.note})" if row.note else ""
        return f"`{row.code}` {row.status}: {applied}{note}"
    if isinstance(row, CriterionScore):
        desc = f" — {row.descriptor}" if row.descriptor else ""
        return f"{row.name}: {row.awarded:g}/{row.band_scale:g} (w={row.weight:g}){desc}"
    return str(row)


def class_summary_csv(reports: Iterable[GradeReport]) -> str:
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(
        ["student_id", "rubric", "score", "max_score", "level", "words", "flags"]
    )
    for r in reports:
        writer.writerow(
            [
                r.student_id or "",
                r.rubric_name,
                r.score.score if r.score.score is not None else "",
                r.score.max_score if r.score.max_score is not None else "",
                r.score.level_judgment or "",
                r.annotated.word_count,
                ";".join(f.kind for f in r.flags),
            ]
        )
    return buf.getvalue()
