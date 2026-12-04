import os
import sys
import unittest

backend_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if backend_dir not in sys.path:
    sys.path.insert(0, backend_dir)

from student_assessment import parse_after10th_assessment
from stream_matcher import StreamMatcher


class TestStreamMatcher(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.matcher = StreamMatcher()

    def test_01_formula_weights_and_unsure_neutral_vs_missing_zero(self):
        # Explicit unsure -> m_aspirations == 0.50
        unsure_p = parse_after10th_assessment({
            "favourite_subjects": ["Mathematics", "Computer Applications"],
            "activities": ["Coding puzzles"],
            "skills_and_strengths": {"logical_thinking": 5, "problem_solving": 5, "technical_ability": 5},
            "preferred_work_orientations": ["Technical"],
            "unsure_about_career": True,
        })
        res_u = self.matcher.recommend_streams(unsure_p, limit=5)
        pcmc = next(r for r in res_u["recommendations"] if r["pathway_id"] == "ka_puc_sci_pcmc")
        self.assertEqual(pcmc["breakdown"]["m_aspirations"], 0.50)
        self.assertEqual(pcmc["breakdown"]["aspirations_mode"], "neutral_unsure")

        # Missing aspiration AND missing unsure flag -> m_aspirations == 0.0 (NOT 0.50!)
        missing_asp = parse_after10th_assessment({
            "favourite_subjects": ["Mathematics", "Computer Applications"],
            "activities": ["Coding puzzles"],
            "skills_and_strengths": {"logical_thinking": 5, "problem_solving": 5, "technical_ability": 5},
            "preferred_work_orientations": ["Technical"],
        })
        res_m = self.matcher.recommend_streams(missing_asp, limit=5)
        pcmc_m = next(r for r in res_m["recommendations"] if r["pathway_id"] == "ka_puc_sci_pcmc")
        self.assertEqual(pcmc_m["breakdown"]["m_aspirations"], 0.0)
        self.assertEqual(pcmc_m["breakdown"]["aspirations_mode"], "missing_zero")
        self.assertGreater(pcmc["suitability_score"], pcmc_m["suitability_score"])

    def test_02_low_marks_do_not_reduce_personal_suitability(self):
        base_inputs = {
            "favourite_subjects": ["Mathematics", "Computer Applications"],
            "activities": ["Coding apps", "Logic puzzles"],
            "topics_to_explore": ["Software", "Technology"],
            "skills_and_strengths": {"logical_thinking": 5, "problem_solving": 4.5, "technical_ability": 4.5},
            "preferred_work_orientations": ["Technical", "Practical"],
            "unsure_about_career": True,
        }
        high_marks_p = parse_after10th_assessment({**base_inputs, "subject_marks": {"Mathematics": 92, "Science": 90}})
        low_marks_p = parse_after10th_assessment({**base_inputs, "subject_marks": {"Mathematics": 44, "Science": 42}})

        res_high = self.matcher.recommend_streams(high_marks_p, limit=5)
        res_low = self.matcher.recommend_streams(low_marks_p, limit=5)

        suit_high = next(r["suitability_score"] for r in res_high["recommendations"] if r["pathway_id"] == "ka_dip_cse")
        suit_low = next(r["suitability_score"] for r in res_low["recommendations"] if r["pathway_id"] == "ka_dip_cse")
        self.assertEqual(suit_high, suit_low)

        readiness_low = next(r["academic_readiness"] for r in res_low["recommendations"] if r["pathway_id"] == "ka_dip_cse")
        self.assertIn("Developing Readiness", readiness_low["band"])

    def test_03_empty_assessment_and_no_suitable_pathway_handling(self):
        empty = parse_after10th_assessment({})
        res_empty = self.matcher.recommend_streams(empty)
        self.assertFalse(res_empty["has_sufficient_evidence"])
        self.assertTrue(res_empty["no_suitable_pathway_found"])
        self.assertEqual(res_empty["recommendations"], [])

        # Threshold filter returning empty list
        p = parse_after10th_assessment({"interests": {"activities": ["Drawing"]}, "unsure_about_career": True})
        res_none = self.matcher.recommend_streams(p, min_suitability_threshold=99.9)
        self.assertTrue(res_none["no_suitable_pathway_found"])
        self.assertEqual(res_none["recommendations"], [])

    def test_04_domain_discrimination_sports_arts_commerce_bio(self):
        sports_p = parse_after10th_assessment({
            "favourite_subjects": ["Physical Education"],
            "activities": ["Competitive athletics", "Team tournaments"],
            "topics_to_explore": ["Sports training", "Fitness coaching"],
            "skills_and_strengths": {"practical_ability": 5, "leadership_teamwork": 5},
            "preferred_work_orientations": ["Practical", "Social"],
            "unsure_about_career": True,
        })
        res_s = self.matcher.recommend_streams(sports_p, limit=3)
        self.assertEqual(res_s["recommendations"][0]["pathway_id"], "ka_sports_dyes_puc")
        # Subject marks missing -> 83% completeness -> must stay provisional
        self.assertTrue(res_s["is_provisional"])
        self.assertEqual(res_s["reliability_level"], "provisional")

    def test_05_incomplete_83pct_missing_skills_flagged_provisional(self):
        # 5 of 6 sections supplied (83% completeness), skills_and_strengths missing (25% suitability weight -> 0)
        partial_p = parse_after10th_assessment({
            "subject_marks": {"Mathematics": 88, "Science": 84},
            "favourite_subjects": ["Mathematics"],
            "interests": ["programming", "mathematics"],
            "learning_preferences": ["analytical"],
            "unsure_about_career": True,
        })
        self.assertEqual(partial_p.evidence_status.completeness_ratio, 0.83)
        self.assertIn("skills_and_strengths", partial_p.evidence_status.missing_sections)

        res = self.matcher.recommend_streams(partial_p, limit=3)
        self.assertTrue(res["is_provisional"])
        self.assertEqual(res["reliability_level"], "provisional")
        self.assertEqual(res["missing_suitability_weight_pct"], 25)
        self.assertIn("skills_and_strengths", res["provisional_reason"])
        self.assertEqual(res["recommendations"][0]["breakdown"]["m_skills"], 0.0)


if __name__ == "__main__":
    unittest.main()
