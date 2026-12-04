"""
Comprehensive Stage 4 Validation Suite:
Tests all 10 mandated After-10th student profiles + edge cases + O*NET regression checks.
"""

import os
import sys
import unittest

backend_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if backend_dir not in sys.path:
    sys.path.insert(0, backend_dir)

from guidance_report import GuidanceReportGenerator
from pathway_mapper import PathwayMapper
from stream_matcher import StreamMatcher
from student_assessment import parse_after10th_assessment


class TestAfter10thGuidanceSuite(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.generator = GuidanceReportGenerator()
        cls.stream_matcher = StreamMatcher()
        cls.mapper = PathwayMapper()

    def _assert_report_sections_complete(self, report: dict):
        expected_keys = [
            "section_a_student_profile_summary",
            "section_b_ranked_educational_pathways",
            "section_c_stream_suitability_scores",
            "section_d_academic_readiness",
            "section_e_formal_admission_eligibility",
            "section_f_future_education_options",
            "section_g_future_career_recommendations",
            "section_h_education_required_for_careers",
            "section_i_alternative_routes",
            "section_j_suggested_next_steps",
        ]
        for k in expected_keys:
            self.assertIn(k, report)

    def test_01_profile_math_and_computers(self):
        rep = self.generator.generate({
            "board": "Karnataka SSLC (KSEAB)",
            "medium_of_instruction": "English",
            "subject_marks": {"Mathematics": 91, "Science": 86, "Computer Applications": 94, "English": 82},
            "favourite_subjects": ["Mathematics", "Computer Applications"],
            "challenging_subjects": ["Second Language"],
            "activities": ["Coding games", "Solving logic puzzles"],
            "topics_to_explore": ["Software", "Artificial Intelligence", "Coding"],
            "skills_and_strengths": {"logical_thinking": 5, "problem_solving": 5, "technical_ability": 4.5},
            "preferred_work_orientations": ["Technical", "Academic"],
            "curious_careers": ["Software Developer"],
        })
        self._assert_report_sections_complete(rep)
        top_ids = [r["pathway_id"] for r in rep["section_b_ranked_educational_pathways"][:3]]
        self.assertTrue(any(pid in top_ids for pid in ("ka_puc_sci_pcmc", "ka_dip_cse")))
        career_titles = [c["title"] for c in rep["section_g_future_career_recommendations"]]
        self.assertTrue(any("Software" in t or "Web" in t or "Computer" in t for t in career_titles))

    def test_02_profile_commerce_and_finance(self):
        rep = self.generator.generate({
            "subject_marks": {"Mathematics": 80, "Social Studies": 85, "English": 84},
            "favourite_subjects": ["Social Studies", "Mathematics"],
            "activities": ["Budgeting club events", "Analyzing company stories"],
            "topics_to_explore": ["Business", "Finance", "Banking", "Economics"],
            "skills_and_strengths": {"logical_thinking": 4, "leadership_teamwork": 4.5, "communication": 4},
            "preferred_work_orientations": ["Business", "Analytical"],
            "curious_careers": ["Accountant", "Financial Analyst"],
        })
        top_cats = [r["category"] for r in rep["section_b_ranked_educational_pathways"][:3]]
        self.assertIn("puc_commerce", top_cats)

    def test_03_profile_biology_and_healthcare(self):
        rep = self.generator.generate({
            "subject_marks": {"Science": 92, "Mathematics": 76, "English": 85},
            "favourite_subjects": ["Science", "Biology"],
            "activities": ["Biology lab experiments", "First aid volunteering"],
            "topics_to_explore": ["Medicine", "Healthcare", "Human anatomy"],
            "skills_and_strengths": {"problem_solving": 4.5, "communication": 4, "logical_thinking": 4},
            "preferred_work_orientations": ["Helping_healthcare", "Academic"],
            "curious_careers": ["Physician", "Doctor"],
        })
        top_ids = [r["pathway_id"] for r in rep["section_b_ranked_educational_pathways"][:3]]
        self.assertTrue("ka_puc_sci_pcmb" in top_ids or "ka_puc_sci_pcbh" in top_ids)

    def test_04_profile_drawing_and_creativity(self):
        rep = self.generator.generate({
            "subject_marks": {"Art": 95, "English": 86, "Social Studies": 80, "Mathematics": 55},
            "favourite_subjects": ["Art", "English"],
            "challenging_subjects": ["Mathematics"],
            "activities": ["Drawing", "Sketching characters", "Designing posters"],
            "topics_to_explore": ["Graphic Design", "Visual Arts", "Fashion"],
            "skills_and_strengths": {"creativity": 5, "technical_artistic": 5, "practical_ability": 4},
            "preferred_work_orientations": ["Creative", "Practical"],
            "curious_careers": ["Graphic Designer"],
        })
        top_ids = [r["pathway_id"] for r in rep["section_b_ranked_educational_pathways"][:3]]
        self.assertTrue("ka_dip_adf_arch" in top_ids or "ka_puc_arts_psych_media" in top_ids)

    def test_05_profile_sports_interest(self):
        rep = self.generator.generate({
            "subject_marks": {"Physical Education": 96, "Science": 70, "English": 74},
            "favourite_subjects": ["Physical Education", "Science"],
            "activities": ["Competitive athletics", "District football tournaments", "Fitness training"],
            "topics_to_explore": ["Sports coaching", "Athletics", "Physical education"],
            "skills_and_strengths": {"practical_ability": 5, "leadership_teamwork": 5},
            "preferred_work_orientations": ["Practical", "Social"],
            "curious_careers": ["Sports Coach", "Athlete"],
        })
        self.assertEqual(rep["section_b_ranked_educational_pathways"][0]["pathway_id"], "ka_sports_dyes_puc")
        self.assertEqual(
            rep["section_b_ranked_educational_pathways"][0]["formal_eligibility"]["formal_eligibility_status"],
            "conditionally_eligible",
        )

    def test_06_profile_practical_technical_interest(self):
        rep = self.generator.generate({
            "subject_marks": {"Science": 68, "Mathematics": 64, "English": 62},
            "favourite_subjects": ["Science", "Mathematics"],
            "activities": ["Repairing electrical appliances", "Working with machines and tools"],
            "topics_to_explore": ["Automotive", "Electrical wiring", "Hands-on engineering"],
            "skills_and_strengths": {"practical_ability": 5, "technical_ability": 4.5, "problem_solving": 4},
            "preferred_work_orientations": ["Practical", "Technical"],
            "unsure_about_career": True,
        })
        top_cats = [r["category"] for r in rep["section_b_ranked_educational_pathways"][:4]]
        self.assertTrue("polytechnic_diploma" in top_cats or "iti_vocational" in top_cats)

    def test_07_profile_social_sciences_and_helping_people(self):
        rep = self.generator.generate({
            "subject_marks": {"Social Studies": 90, "English": 88, "Mathematics": 60},
            "favourite_subjects": ["Social Studies", "English"],
            "activities": ["Helping peers resolve conflicts", "Community volunteering", "Debating"],
            "topics_to_explore": ["Psychology", "Law", "Society", "Counseling"],
            "skills_and_strengths": {"communication": 5, "leadership_teamwork": 4.5, "creativity": 4},
            "preferred_work_orientations": ["Social", "Academic"],
            "curious_careers": ["Psychologist", "Counselor"],
        })
        top_cats = [r["category"] for r in rep["section_b_ranked_educational_pathways"][:3]]
        self.assertIn("puc_arts", top_cats)

    def test_08_profile_multiple_interests(self):
        rep = self.generator.generate({
            "subject_marks": {"Mathematics": 84, "Social Studies": 82, "Computer Applications": 85},
            "favourite_subjects": ["Mathematics", "Social Studies", "Computer Applications"],
            "activities": ["Coding mini websites", "Organizing business fairs", "Data analysis"],
            "topics_to_explore": ["Business", "Coding", "Finance", "Analytics"],
            "skills_and_strengths": {"logical_thinking": 4.5, "communication": 4, "leadership_teamwork": 4},
            "preferred_work_orientations": ["Business", "Technical"],
            "unsure_about_career": True,
        })
        # CEBA bridges Commerce + Computer Science, while PCMC/SEBA offer strong alternatives
        top_ids = [r["pathway_id"] for r in rep["section_b_ranked_educational_pathways"][:4]]
        self.assertIn("ka_puc_com_ceba", top_ids)
        self.assertGreaterEqual(len(rep["section_i_alternative_routes"]["alternative_streams"]), 3)

    def test_09_profile_no_specific_career_goal(self):
        rep = self.generator.generate({
            "subject_marks": {"Science": 78, "Mathematics": 75, "English": 79},
            "favourite_subjects": ["Science", "Mathematics"],
            "activities": ["Science club experiments", "Puzzles"],
            "topics_to_explore": ["Science", "Technology"],
            "skills_and_strengths": {"logical_thinking": 4, "problem_solving": 4},
            "preferred_work_orientations": ["Academic"],
            "unsure_about_career": True,
        })
        self.assertTrue(rep["section_a_student_profile_summary"]["unsure_about_career"])
        self.assertGreater(len(rep["section_b_ranked_educational_pathways"]), 0)
        self.assertGreater(len(rep["section_g_future_career_recommendations"]), 0)
        # Ensure aspirational score factor was neutral 0.50
        self.assertEqual(
            rep["section_b_ranked_educational_pathways"][0]["breakdown"]["m_aspirations"],
            0.50,
        )

    def test_10_profile_lower_marks_strong_interests_and_abilities(self):
        rep = self.generator.generate({
            "subject_marks": {"Mathematics": 44, "Science": 46, "Computer Applications": 72, "English": 52},
            "favourite_subjects": ["Computer Applications", "Mathematics"],
            "activities": ["Building websites", "Coding apps", "Fixing computers"],
            "topics_to_explore": ["Software", "Coding", "Web design"],
            "skills_and_strengths": {"logical_thinking": 4.5, "problem_solving": 4.5, "technical_ability": 4.5},
            "preferred_work_orientations": ["Technical", "Practical"],
            "unsure_about_career": True,
        })
        recs = rep["section_b_ranked_educational_pathways"]
        top_tech = next(r for r in recs if r["pathway_id"] in ("ka_puc_sci_pcmc", "ka_dip_cse"))
        # Low marks MUST NOT suppress suitability below Good Alternative / Strong Fit
        self.assertGreaterEqual(top_tech["suitability_score"], 72.0)
        self.assertIn("Developing Readiness", top_tech["academic_readiness"]["band"])
        # For Diploma CSE, 44+46+72+52 avg = 53.5% >= 35% verified minimum -> eligible_now
        dip_cse = next((r for r in recs if r["pathway_id"] == "ka_dip_cse"), None)
        if dip_cse:
            self.assertEqual(dip_cse["formal_eligibility"]["formal_eligibility_status"], "eligible_now")

    def test_11_edge_partially_verified_and_missing_evidence(self):
        rep = self.generator.generate({
            "interests": {"activities": ["Retail management", "Hands-on vocational work"]},
            "skills_and_strengths": {"practical_ability": 4, "communication": 4},
            "unsure_about_career": True,
        })
        self.assertGreater(len(rep["missing_evidence_warnings"]), 0)
        # Ensure partially verified pathways keep transparent verification_status
        voc = next((r for r in rep["section_b_ranked_educational_pathways"] if r["pathway_id"] == "ka_voc_dvoc_nsqf"), None)
        if voc:
            self.assertEqual(voc["formal_eligibility"]["formal_eligibility_status"], "requirements_to_verify")
            self.assertEqual(voc["verification_status"], "partially_verified_institution_varies")

    def test_12_existing_career_matcher_regression_unchanged(self):
        import matcher
        # Confirm O*NET hybrid matcher still produces expected top match for MCA graduate without regression
        res = matcher.hybrid_career_match(
            riasec_scores={"R": 40, "I": 75, "A": 50, "S": 35, "E": 45, "C": 70},
            interests=["Software Development", "Web Development"],
            resume_skills=["Python", "Java", "SQL", "Git"],
            career_goals=["Software Developer"],
            education_level="Master of Computer Applications (MCA)",
            limit=3,
        )
        self.assertGreater(len(res), 0)
        self.assertEqual(res[0]["title"], "Software Developers")


if __name__ == "__main__":
    unittest.main()
