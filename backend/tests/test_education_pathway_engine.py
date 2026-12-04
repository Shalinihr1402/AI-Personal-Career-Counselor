import os
import sys
import unittest

backend_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if backend_dir not in sys.path:
    sys.path.insert(0, backend_dir)

from education_pathway_engine import EducationPathwayEngine
from student_assessment import parse_after10th_assessment


class TestEducationPathwayEngine(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.engine = EducationPathwayEngine()

    def test_01_loads_all_pathway_categories(self):
        pathways = self.engine.list_pathways(state_code="KA")
        cats = {p["category_code"] for p in pathways}
        self.assertEqual(cats, {
            "puc_science",
            "puc_commerce",
            "puc_arts",
            "polytechnic_diploma",
            "iti_vocational",
            "vocational_nsqf",
            "sports_education",
        })
        combs = self.engine.list_combinations(state_code="KA")
        self.assertEqual(len(combs), 24)

    def test_02_retrieves_specific_combinations_and_preserves_verification(self):
        pcmc = self.engine.get_combination("ka_puc_sci_pcmc")
        self.assertIsNotNone(pcmc)
        self.assertEqual(pcmc["code"], "PCMC")
        self.assertEqual(pcmc["verification_status"], "verified_official")
        self.assertIn("Computer Science", pcmc["subjects_or_specialization"])

        voc = self.engine.get_combination("ka_voc_dvoc_nsqf")
        self.assertEqual(voc["verification_status"], "partially_verified_institution_varies")
        self.assertGreater(len(voc["eligibility_requirements"]["unverified_items"]), 0)

    def test_03_retrieves_requirements_and_next_qualifications(self):
        req = self.engine.get_requirements_summary("ka_dip_cse")
        self.assertEqual(req["minimum_marks_percent"], 35.0)
        self.assertEqual(req["selection_mode"], "state_merit_no_entrance")
        self.assertEqual(req["official_source_url"], "https://dtek.karnataka.gov.in")

        next_quals = self.engine.get_next_qualifications("ka_dip_cse")
        next_ids = {q["id"] for q in next_quals}
        self.assertIn("deg_be_btech_lateral_dcet", next_ids)
        self.assertIn("deg_bca", next_ids)

    def test_04_formal_eligibility_checks_no_invented_rules(self):
        # Student with 32% marks is not_eligible for Polytechnic Diploma (35% verified rule)
        low_marks = parse_after10th_assessment({
            "subject_marks": {"Mathematics": 32, "Science": 32, "English": 32},
            "unsure_about_career": True,
        })
        res_dip = self.engine.check_formal_eligibility("ka_dip_cse", low_marks)
        self.assertEqual(res_dip.formal_eligibility_status, "not_eligible")

        # Student with 40% pass in Math & Science IS eligible for Diploma (verified 35% min)
        pass_marks = parse_after10th_assessment({
            "subject_marks": {"Mathematics": 40, "Science": 42, "English": 45},
            "unsure_about_career": True,
        })
        res_dip_ok = self.engine.check_formal_eligibility("ka_dip_cse", pass_marks)
        self.assertEqual(res_dip_ok.formal_eligibility_status, "eligible_now")

        # Sports pathway requires trials -> conditionally_eligible
        res_sports = self.engine.check_formal_eligibility("ka_sports_dyes_puc", pass_marks)
        self.assertEqual(res_sports.formal_eligibility_status, "conditionally_eligible")

        # Missing marks -> requirements_to_verify
        empty_profile = parse_after10th_assessment({"unsure_about_career": True})
        res_missing = self.engine.check_formal_eligibility("ka_dip_cse", empty_profile)
        self.assertEqual(res_missing.formal_eligibility_status, "requirements_to_verify")


if __name__ == "__main__":
    unittest.main()
