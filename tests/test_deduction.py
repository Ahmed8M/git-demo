import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "src"))

from grader.models import AnnotatedSubmission, Annotation, CEFRLevel
from grader.rubrics.presets import qassim_deduction_preset
from grader.scoring.deduction import score_deduction


def _annotated(annotations, sentences=5, words=60, text="x " * 60):
    return AnnotatedSubmission(
        text=text, annotations=annotations, word_count=words, sentence_count=sentences
    )


class DeductionMathTest(unittest.TestCase):
    def setUp(self):
        self.rubric = qassim_deduction_preset(level=CEFRLevel.A1)

    def test_no_annotations_is_full_marks(self):
        result = score_deduction(_annotated([]), self.rubric)
        self.assertEqual(result.score, 5.0)
        self.assertEqual(result.max_score, 5.0)

    def test_single_deductions_sum(self):
        anns = [
            Annotation("FR", 0, 5),   # -1.00
            Annotation("WW", 6, 9),   # -0.25
            Annotation("sp", 10, 14),  # -0.25
        ]
        result = score_deduction(_annotated(anns), self.rubric)
        self.assertAlmostEqual(result.score, 5.0 - 1.5)

    def test_repeat_rule_third_occurrence_not_deducted(self):
        # Three WW (-0.25 each); only the first two deduct, third -> "r".
        anns = [Annotation("WW", i, i + 1) for i in (0, 2, 4)]
        result = score_deduction(_annotated(anns), self.rubric)
        self.assertAlmostEqual(result.score, 5.0 - 0.5)
        statuses = [line.status for line in result.breakdown]
        self.assertIn("repeat", statuses)

    def test_floor_never_below_zero(self):
        anns = [Annotation("FR", i, i + 1) for i in range(20)]  # would be -20
        # repeat rule keeps only first 2 FR, so -2.0; add big count penalty path
        result = score_deduction(
            _annotated(anns, sentences=0, words=2, text=""), self.rubric
        )
        self.assertGreaterEqual(result.score, 0.0)

    def test_count_penalty_cliff_at_zero(self):
        # 0 sentences -> -5.00 -> floor at 0.
        result = score_deduction(_annotated([], sentences=0, words=0, text=""), self.rubric)
        self.assertEqual(result.score, 0.0)

    def test_count_penalty_tier(self):
        # 4 sentences (expected 5) -> -0.75.
        result = score_deduction(_annotated([], sentences=4, words=40), self.rubric)
        self.assertAlmostEqual(result.score, 5.0 - 0.75)

    def test_count_penalty_not_applied_when_at_expected(self):
        result = score_deduction(_annotated([], sentences=5, words=60), self.rubric)
        self.assertEqual(result.score, 5.0)


class ScalingModeTest(unittest.TestCase):
    def test_proportional_doubles_when_base_10(self):
        rubric = qassim_deduction_preset(level=CEFRLevel.A1)
        rubric.deduction.base_score = 10.0  # reference_base stays 5
        rubric.deduction.scaling_mode = "proportional"
        anns = [Annotation("FR", 0, 5)]  # raw -1.00 -> scaled -2.00
        result = score_deduction(_annotated(anns), rubric)
        self.assertAlmostEqual(result.score, 10.0 - 2.0)
        self.assertEqual(result.max_score, 10.0)

    def test_absolute_keeps_raw_when_base_10(self):
        rubric = qassim_deduction_preset(level=CEFRLevel.A1)
        rubric.deduction.base_score = 10.0
        rubric.deduction.scaling_mode = "absolute"
        anns = [Annotation("FR", 0, 5)]  # raw -1.00 stays -1.00
        result = score_deduction(_annotated(anns), rubric)
        self.assertAlmostEqual(result.score, 10.0 - 1.0)


class StackingModeTest(unittest.TestCase):
    def setUp(self):
        self.rubric = qassim_deduction_preset(level=CEFRLevel.A1)
        # Two overlapping spans: FR (-1.00) and WW (-0.25) on the same region.
        self.anns = [Annotation("FR", 0, 10), Annotation("WW", 5, 12)]

    def test_stack_sums_both(self):
        self.rubric.deduction.stacking_mode = "stack"
        result = score_deduction(_annotated(self.anns), self.rubric)
        self.assertAlmostEqual(result.score, 5.0 - 1.25)

    def test_max_keeps_largest(self):
        self.rubric.deduction.stacking_mode = "max"
        result = score_deduction(_annotated(self.anns), self.rubric)
        self.assertAlmostEqual(result.score, 5.0 - 1.00)

    def test_replace_keeps_last(self):
        self.rubric.deduction.stacking_mode = "replace"
        result = score_deduction(_annotated(self.anns), self.rubric)
        self.assertAlmostEqual(result.score, 5.0 - 0.25)

    def test_non_overlapping_always_both(self):
        self.rubric.deduction.stacking_mode = "max"
        anns = [Annotation("FR", 0, 4), Annotation("WW", 10, 14)]
        result = score_deduction(_annotated(anns), self.rubric)
        self.assertAlmostEqual(result.score, 5.0 - 1.25)


if __name__ == "__main__":
    unittest.main()
