import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "src"))

from grader.flags import compute_flags
from grader.models import (
    AnnotatedSubmission,
    Annotation,
    ConfirmedText,
    ScoreResult,
)


def _text(words=20):
    return ConfirmedText(text="w " * words, path="text", confirmed=True)


class FlagsTest(unittest.TestCase):
    def test_perfect_score_flagged(self):
        confirmed = _text(50)
        annotated = AnnotatedSubmission(confirmed.text, [], 50, 5)
        score = ScoreResult("deduction", 5.0, 5.0)
        kinds = {f.kind for f in compute_flags(confirmed, annotated, score)}
        self.assertIn("perfect_score", kinds)

    def test_near_blank_flagged(self):
        confirmed = ConfirmedText(text="too short", path="text", confirmed=True)
        annotated = AnnotatedSubmission(confirmed.text, [], 2, 1)
        score = ScoreResult("deduction", 0.0, 5.0)
        kinds = {f.kind for f in compute_flags(confirmed, annotated, score)}
        self.assertIn("near_blank", kinds)

    def test_off_topic_from_naq(self):
        confirmed = _text(40)
        annotated = AnnotatedSubmission(
            confirmed.text, [Annotation("NAQ", None, None)], 40, 4
        )
        score = ScoreResult("deduction", 4.0, 5.0)
        kinds = {f.kind for f in compute_flags(confirmed, annotated, score)}
        self.assertIn("off_topic", kinds)

    def test_clean_submission_no_flags(self):
        confirmed = _text(40)
        annotated = AnnotatedSubmission(confirmed.text, [], 40, 4)
        score = ScoreResult("deduction", 4.5, 5.0)
        self.assertEqual(compute_flags(confirmed, annotated, score), [])


if __name__ == "__main__":
    unittest.main()
