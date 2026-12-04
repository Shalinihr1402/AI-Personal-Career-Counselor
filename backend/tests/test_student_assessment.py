import os
import sys
import unittest

backend_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if backend_dir not in sys.path:
    sys.path.insert(0, backend_dir)

from student_assessment import (
    parse_after10th_assessment,
    normalize_subject_marks,
    synthesize_riasec_from_after10th,
    to_career_matcher_payload,
)


class TestStudentAssessment(unittest.TestCase):
    def test_01_full_profile_parsing_and_normalization(self):
        raw = {
            "board": "Karnataka SSLC (KSEAB)",
            "medium_of_instruction": "English",
            "subject_marks": {"Maths": 88, "Science": 84, "English": 79, "Social": 72},
            "favourite_subjects": ["Maths", "Computer Science"],
            "challenging_subjects": ["Kannada"],
            "activities": ["Coding puzzles", "Building logic games"],
            "topics_to_explore": ["Software", "Artificial Intelligence"],
            "problems_enjoyed": ["Debugging logical puzzles"],
            "hobbies": ["Chess"],
            "skills_and_strengths": {
                "logical_thinking": 5,
                "problem_solving": 4.5,
                "creativity": 3,
                "communication": 3.5,
                "practical_ability": 4,
                "leadership_teamwork": 3,
                "technical_artistic": 4.5,
            },
            "learning_preferences": ["Hands-on labs", "Problem-based"],
            "preferred_work_orientations": ["Technical", "Academic"],
            "curious_careers": ["Software Developer"],
            "unsure_about_career": False,
        }
        profile = parse_after10th_assessment(raw)
        self.assertEqual(profile.state_code, "KA")
        self.assertTrue(profile.medium_supported_currently)
        self.assertEqual(profile.subject_marks["mathematics"], 88.0)
        self.assertEqual(profile.subject_marks["science"], 84.0)
        self.assertAlmostEqual(profile.aggregate_percentage, 80.75, places=2)
        self.assertIn("mathematics", profile.favourite_subjects)
        self.assertEqual(profile.evidence_status.aspirations_state, "explicit_goals")
        self.assertEqual(profile.evidence_status.completeness_ratio, 1.0)
        self.assertEqual(profile.evidence_status.missing_sections, [])

    def test_02_subject_mark_normalization_edge_cases(self):
        marks = normalize_subject_marks({
            "Math": 105,       # clamp to 100
            "Maths": 95,       # alias collision averages cleanly -> (100+95)/2 = 97.5
            "Science": "82.5",
            "Drawing": -5,     # clamp to 0
            "English": "",     # ignore blank
            "Invalid": "abc",  # ignore non-numeric
        })
        self.assertEqual(marks["mathematics"], 97.5)
        self.assertEqual(marks["science"], 82.5)
        self.assertEqual(marks["art"], 0.0)
        self.assertNotIn("english", marks)

    def test_03_missing_sections_not_treated_as_confirmed_neutral(self):
        missing = parse_after10th_assessment({})
        self.assertEqual(missing.evidence_status.aspirations_state, "missing")
        self.assertFalse(missing.evidence_status.has_academic_marks)
        self.assertFalse(missing.evidence_status.has_interests)
        self.assertFalse(missing.evidence_status.has_skills_strengths)
        self.assertEqual(missing.evidence_status.completeness_ratio, 0.0)
        self.assertEqual(len(missing.evidence_status.missing_sections), 6)

    def test_04_unsure_career_goals_supported(self):
        unsure = parse_after10th_assessment({
            "interests": {"activities": ["Drawing", "Watching science videos"]},
            "unsure_about_career": True,
        })
        self.assertEqual(unsure.evidence_status.aspirations_state, "explicitly_unsure")
        self.assertNotIn("career_aspirations_or_unsure_flag", unsure.evidence_status.missing_sections)
        self.assertTrue(unsure.unsure_about_career)

    def test_05_riasec_synthesis_and_explicit_override(self):
        creative = parse_after10th_assessment({
            "favourite_subjects": ["Art"],
            "activities": ["Drawing", "Sketching", "Creative design"],
            "skills_and_strengths": {"creativity": 5, "technical_artistic": 4.5},
            "preferred_work_orientations": ["Creative"],
            "unsure_about_career": True,
        })
        self.assertEqual(creative.riasec_source, "synthesized_from_assessment")
        self.assertGreater(creative.riasec_scores["A"], creative.riasec_scores["C"])

        explicit = parse_after10th_assessment({
            "riasec_scores": {"R": 80, "I": 60, "A": 20, "S": 30, "E": 40, "C": 50},
            "unsure_about_career": True,
        })
        self.assertEqual(explicit.riasec_source, "explicit")
        self.assertEqual(explicit.riasec_scores["R"], 80.0)

    def test_06_onet_payload_compatibility(self):
        profile = parse_after10th_assessment({
            "favourite_subjects": ["Mathematics", "Computer Applications"],
            "activities": ["Coding puzzles"],
            "skills_and_strengths": {"logical_thinking": 5, "problem_solving": 4},
            "preferred_work_orientations": ["Technical"],
            "unsure_about_career": True,
        })
        payload = to_career_matcher_payload(profile)
        self.assertIsNone(payload["career_goals"])
        self.assertEqual(payload["education_level"]["education_level"], "sslc_10th")
        self.assertIn("riasec_scores", payload)
        self.assertIn("interests", payload)
        self.assertIn("resume_skills", payload)
        # Ensure all keys match CareerMatchRequest / hybrid_career_match expectations
        from main import CareerMatchRequest
        req = CareerMatchRequest(
            riasec_scores=payload["riasec_scores"],
            interests=payload["interests"],
            resume_skills=payload["resume_skills"],
            education=payload["education_level"],
            education_details=payload["education_level"],
            strengths_note=payload["free_text"][:500],
            know_me=payload["know_me"],
            career_goals=payload["career_goals"],
        )
        self.assertEqual(req.education_details["education_level"], "sslc_10th")


if __name__ == "__main__":
    unittest.main()
