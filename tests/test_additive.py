import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "src"))

from grader.models import CEFRLevel
from grader.rubrics.presets import band_rubric_preset, cefr_analytic_preset
from grader.rubrics.template import AdditiveConfig, Criterion, RubricTemplate
from grader.models import CountUnit
from grader.scoring.additive import score_additive


class AdditiveTest(unittest.TestCase):
    def test_weighted_sum(self):
        rubric = cefr_analytic_preset(level=CEFRLevel.A2)
        awards = {
            "Task achievement": 4,
            "Grammar": 3,
            "Vocabulary": 5,
            "Coherence": 2,
        }
        result = score_additive(rubric, awards)
        self.assertEqual(result.score, 14)
        self.assertEqual(result.max_score, 20)

    def test_missing_award_counts_as_zero(self):
        rubric = cefr_analytic_preset(level=CEFRLevel.A2)
        result = score_additive(rubric, {"Grammar": 5})
        self.assertEqual(result.score, 5)

    def test_custom_weights(self):
        rubric = RubricTemplate(
            name="weighted",
            scoring_model="additive",
            level=CEFRLevel.B1,
            count_unit=CountUnit.WORDS,
            expected_count=100,
            additive=AdditiveConfig(
                criteria=[
                    Criterion("A", 5, weight=2.0),
                    Criterion("B", 5, weight=1.0),
                ],
                total_mode="weighted",
            ),
        )
        result = score_additive(rubric, {"A": 4, "B": 4})
        self.assertEqual(result.score, 4 * 2 + 4 * 1)
        self.assertEqual(result.max_score, 5 * 2 + 5 * 1)

    def test_sum_mode_ignores_weight(self):
        rubric = band_rubric_preset(level=CEFRLevel.B1)
        rubric.additive.total_mode = "sum"
        for c in rubric.additive.criteria:
            c.weight = 99.0  # should be ignored in sum mode
        result = score_additive(rubric, {c.name: 6 for c in rubric.additive.criteria})
        self.assertEqual(result.score, 6 * 4)
        self.assertEqual(result.max_score, 9 * 4)


if __name__ == "__main__":
    unittest.main()
