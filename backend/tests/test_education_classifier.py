import unittest
import sys
import os

backend_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if backend_dir not in sys.path:
    sys.path.insert(0, backend_dir)

from education_classifier import (
    classify_education,
    ClassifiedEducation,
    EducationLevel,
    AcademicDomain,
    DEGREE_DEFINITIONS
)


class TestEducationClassifier(unittest.TestCase):
    def test_ba_degree_in_definitions(self):
        self.assertIn("ba", DEGREE_DEFINITIONS)
        self.assertIn("ma", DEGREE_DEFINITIONS)
        self.assertEqual(DEGREE_DEFINITIONS["ba"]["level"], EducationLevel.UNDERGRADUATE)
        self.assertEqual(DEGREE_DEFINITIONS["ma"]["level"], EducationLevel.POSTGRADUATE)
        self.assertEqual(DEGREE_DEFINITIONS["ba"]["domain"], AcademicDomain.ARTS_HUMANITIES)
        self.assertEqual(DEGREE_DEFINITIONS["ma"]["domain"], AcademicDomain.ARTS_HUMANITIES)

    def test_ba_psychology_string(self):
        res = classify_education("B.A. Psychology — Graduated 2024")
        self.assertIsInstance(res, ClassifiedEducation)
        self.assertEqual(res.qualification, "ba")
        self.assertEqual(res.level, "undergraduate")
        self.assertEqual(res.domain, "arts_humanities")
        self.assertIn("Psychology", res.specialization or "")
        self.assertEqual(res.education_status, "completed")
        self.assertIn("2024", res.completion_year or "")

    def test_ba_psychology_dict(self):
        res = classify_education({
            "education_level": "degree_ug",
            "education_status": "completed",
            "degree": "BA",
            "specialization": "Psychology",
            "completion_year": "2024",
            "institution": "Delhi University"
        })
        self.assertEqual(res.qualification, "ba")
        self.assertEqual(res.level, "undergraduate")
        self.assertEqual(res.domain, "arts_humanities")
        self.assertEqual(res.specialization, "Psychology")
        self.assertEqual(res.education_status, "completed")
        self.assertEqual(res.completion_year, "2024")
        self.assertEqual(res.institution, "Delhi University")

    def test_ma_psychology(self):
        res = classify_education("M.A. in Psychology — Pursuing 2025")
        self.assertEqual(res.qualification, "ma")
        self.assertEqual(res.level, "postgraduate")
        self.assertEqual(res.domain, "arts_humanities")
        self.assertIn("Psychology", res.specialization or "")
        self.assertEqual(res.education_status, "pursuing")

    def test_mca(self):
        res = classify_education("MCA — Graduated 2024")
        self.assertEqual(res.qualification, "mca")
        self.assertEqual(res.level, "postgraduate")
        self.assertEqual(res.domain, "computer_applications")
        self.assertEqual(res.education_status, "completed")

    def test_bcom(self):
        res = classify_education("B.Com — Graduated 2024")
        self.assertEqual(res.qualification, "bcom")
        self.assertEqual(res.level, "undergraduate")
        self.assertEqual(res.domain, "commerce_finance")

    def test_bsc_biology(self):
        res = classify_education("B.Sc Biology — Graduated 2024")
        self.assertEqual(res.qualification, "bsc")
        self.assertEqual(res.level, "undergraduate")
        self.assertEqual(res.domain, "pure_applied_sciences")
        self.assertIn("Biology", res.specialization or "")

    def test_polytechnic_diploma(self):
        res = classify_education("Diploma in Mechanical Engineering — Graduated 2023")
        self.assertEqual(res.qualification, "polytechnic_diploma")
        self.assertEqual(res.level, "diploma")
        self.assertEqual(res.domain, "engineering_tech")
        self.assertIn("Mechanical", res.specialization or "")

    def test_unbound_local_fix_arbitrary_string(self):
        # Tests that previously threw UnboundLocalError: 'raw_course'
        res = classify_education("Advanced Cognitive Behavioral Therapy Certification")
        self.assertIsInstance(res, ClassifiedEducation)
        self.assertIsNotNone(res.qualification_name)
        self.assertIsNotNone(res.level)

    def test_degree_abbreviations(self):
        test_cases = [
            ("BA", "ba"),
            ("B.A", "ba"),
            ("B.A.", "ba"),
            ("Bachelor of Arts", "ba"),
            ("BA Hons", "ba"),
            ("MA", "ma"),
            ("M.A.", "ma"),
            ("Master of Arts", "ma"),
            ("B.Tech", "btech_be"),
            ("M.Tech", "mtech_me"),
            ("BCA", "bca"),
            ("MCA", "mca"),
            ("B.Sc", "bsc"),
            ("M.Sc", "msc"),
            ("B.Com", "bcom"),
            ("MBA", "mba"),
            ("Polytechnic Diploma", "polytechnic_diploma"),
        ]
        for text, expected_qual in test_cases:
            res = classify_education(text)
            self.assertEqual(
                res.qualification,
                expected_qual,
                f"Failed for text '{text}': got {res.qualification}, expected {expected_qual}"
            )

    def test_humanities_substring_regression_strings(self):
        """Task 1 Regression: Verify humanities words are never misclassified as ITI Trades."""
        # 1. B.A. English — Faculty of Arts & Humanities
        res1 = classify_education("B.A. English — Faculty of Arts & Humanities")
        self.assertEqual(res1.qualification, "ba")
        self.assertEqual(res1.domain, AcademicDomain.ARTS_HUMANITIES)
        self.assertEqual(res1.level, EducationLevel.UNDERGRADUATE)

        # 2. B.A. Psychology — Humanities
        res2 = classify_education("B.A. Psychology — Humanities")
        self.assertEqual(res2.qualification, "ba")
        self.assertEqual(res2.domain, AcademicDomain.ARTS_HUMANITIES)

        # 3. B.A. History
        res3 = classify_education("B.A. History")
        self.assertEqual(res3.qualification, "ba")
        self.assertEqual(res3.domain, AcademicDomain.ARTS_HUMANITIES)

        # 4. M.A. English
        res4 = classify_education("M.A. English")
        self.assertEqual(res4.qualification, "ma")
        self.assertEqual(res4.domain, AcademicDomain.ARTS_HUMANITIES)
        self.assertEqual(res4.level, EducationLevel.POSTGRADUATE)

        # 5. B.A. — Arts and Social Sciences College
        res5 = classify_education("B.A. — Arts and Social Sciences College")
        self.assertEqual(res5.qualification, "ba")
        self.assertEqual(res5.domain, AcademicDomain.ARTS_HUMANITIES)

    def test_humanities_substring_regression_dicts(self):
        """Task 1 Regression: Verify structured dictionary inputs for Humanities degrees."""
        # 1. B.A. English — Faculty of Arts & Humanities
        res1 = classify_education({
            "education_level": "undergraduate",
            "education_status": "completed",
            "degree": "BA",
            "specialization": "English Literature",
            "institution": "Faculty of Arts & Humanities"
        })
        self.assertEqual(res1.qualification, "ba")
        self.assertEqual(res1.domain, AcademicDomain.ARTS_HUMANITIES)
        self.assertEqual(res1.level, EducationLevel.UNDERGRADUATE)

        # 2. B.A. Psychology — Humanities
        res2 = classify_education({
            "education_level": "undergraduate",
            "education_status": "completed",
            "degree": "BA",
            "specialization": "Psychology",
            "streamOrBranch": "Humanities"
        })
        self.assertEqual(res2.qualification, "ba")
        self.assertEqual(res2.domain, AcademicDomain.ARTS_HUMANITIES)

        # 3. B.A. History
        res3 = classify_education({
            "education_level": "undergraduate",
            "education_status": "completed",
            "degree": "BA",
            "specialization": "History"
        })
        self.assertEqual(res3.qualification, "ba")
        self.assertEqual(res3.domain, AcademicDomain.ARTS_HUMANITIES)

        # 4. M.A. English
        res4 = classify_education({
            "education_level": "postgraduate",
            "education_status": "completed",
            "degree": "MA",
            "specialization": "English"
        })
        self.assertEqual(res4.qualification, "ma")
        self.assertEqual(res4.level, EducationLevel.POSTGRADUATE)

        # 5. B.A. — Arts and Social Sciences College
        res5 = classify_education({
            "education_level": "undergraduate",
            "education_status": "completed",
            "degree": "BA",
            "institution": "Arts and Social Sciences College"
        })
        self.assertEqual(res5.qualification, "ba")
        self.assertEqual(res5.domain, AcademicDomain.ARTS_HUMANITIES)

    def test_legitimate_iti_qualifications(self):
        """Task 1 Verification: Legitimate ITI qualifications must continue to be classified accurately."""
        # 1. ITI Electrician (String and Dict)
        res_e_str = classify_education("ITI Electrician")
        self.assertEqual(res_e_str.qualification, "iti_trade")
        self.assertEqual(res_e_str.level, EducationLevel.ITI_VOCATIONAL)
        self.assertEqual(res_e_str.specialization, "Electrician")

        res_e_dict = classify_education({
            "education_level": "iti_vocational",
            "degree": "ITI",
            "specialization": "Electrician"
        })
        self.assertEqual(res_e_dict.qualification, "iti_trade")
        self.assertEqual(res_e_dict.level, EducationLevel.ITI_VOCATIONAL)
        self.assertEqual(res_e_dict.specialization, "Electrician")

        # 2. Industrial Training Institute — Fitter (String and Dict)
        res_f_str = classify_education("Industrial Training Institute — Fitter")
        self.assertEqual(res_f_str.qualification, "iti_trade")
        self.assertEqual(res_f_str.level, EducationLevel.ITI_VOCATIONAL)
        self.assertEqual(res_f_str.specialization, "Fitter")

        res_f_dict = classify_education({
            "education_level": "iti_vocational",
            "course": "Industrial Training Institute",
            "specialization": "Fitter"
        })
        self.assertEqual(res_f_dict.qualification, "iti_trade")
        self.assertEqual(res_f_dict.specialization, "Fitter")

        # 3. ITI COPA (String and Dict)
        res_c_str = classify_education("ITI COPA")
        self.assertEqual(res_c_str.qualification, "iti_trade")
        self.assertEqual(res_c_str.level, EducationLevel.ITI_VOCATIONAL)
        self.assertEqual(res_c_str.specialization, "Computer Operator & Programming Assistant (COPA)")

        res_c_dict = classify_education({
            "education_level": "iti_vocational",
            "degree": "ITI",
            "specialization": "COPA"
        })
        self.assertEqual(res_c_dict.qualification, "iti_trade")
        self.assertEqual(res_c_dict.specialization, "Computer Operator & Programming Assistant (COPA)")


if __name__ == "__main__":
    unittest.main()
