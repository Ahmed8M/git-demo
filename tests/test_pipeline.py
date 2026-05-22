import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "src"))

from grader.annotation.heuristic import HeuristicAnnotator
from grader.inputs.text import TextInput
from grader.inputs.transcription import TranscriptionDraft, TranscriptionInput
from grader.models import Annotation, CEFRLevel, ConfirmedText
from grader.pipeline import grade
from grader.rubrics.presets import holistic_preset, qassim_deduction_preset


class PipelineTest(unittest.TestCase):
    def test_text_path_deduction_end_to_end(self):
        confirmed = TextInput().read("He book is good. I am student.")
        rubric = qassim_deduction_preset(level=CEFRLevel.A1)
        report = grade(confirmed, rubric, annotator=HeuristicAnnotator(), student_id="S1")
        self.assertEqual(report.student_id, "S1")
        self.assertEqual(report.score.model, "deduction")
        self.assertIsNotNone(report.score.score)

    def test_refuses_unconfirmed_text(self):
        bad = ConfirmedText(text="hi", path="transcription", confirmed=False)
        rubric = qassim_deduction_preset()
        with self.assertRaises(ValueError):
            grade(bad, rubric)

    def test_manual_annotations_drive_score(self):
        # Five sentences = expected count, so no count penalty interferes.
        text = "One here. Two here. Three here. Four here. Five here."
        confirmed = TextInput().read(text)
        rubric = qassim_deduction_preset(level=CEFRLevel.A1)
        report = grade(
            confirmed, rubric,
            manual_annotations=[Annotation("FR", 0, 3)],
            student_id="S2",
        )
        self.assertAlmostEqual(report.score.score, 4.0)

    def test_holistic_passthrough(self):
        confirmed = TextInput().read("Some longer text here for the holistic judge.")
        rubric = holistic_preset(level=CEFRLevel.A2)
        report = grade(
            confirmed, rubric,
            holistic_level="meets A2",
            holistic_rationale="clear and on topic",
        )
        self.assertEqual(report.score.level_judgment, "meets A2")


class TranscriptionPathTest(unittest.TestCase):
    def test_confirm_step_produces_confirmed_text(self):
        ti = TranscriptionInput(transcriber=lambda p: ("draft text", 0.6))
        draft = ti.transcribe("photo.jpg")
        self.assertIsInstance(draft, TranscriptionDraft)
        confirmed = ti.confirm(draft, edited_text="corrected text")
        self.assertTrue(confirmed.confirmed)
        self.assertEqual(confirmed.text, "corrected text")
        self.assertEqual(confirmed.transcription_confidence, 0.6)

    def test_low_confidence_flag(self):
        ti = TranscriptionInput(transcriber=lambda p: ("short", 0.5))
        draft = ti.transcribe("photo.jpg")
        confirmed = ti.confirm(draft)
        rubric = qassim_deduction_preset(level=CEFRLevel.A1)
        report = grade(confirmed, rubric, manual_annotations=[])
        kinds = {f.kind for f in report.flags}
        self.assertIn("low_transcription_confidence", kinds)

    def test_transcriber_required(self):
        with self.assertRaises(NotImplementedError):
            TranscriptionInput().transcribe("photo.jpg")


if __name__ == "__main__":
    unittest.main()
