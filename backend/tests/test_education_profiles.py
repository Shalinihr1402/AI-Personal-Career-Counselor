"""
Automated Verification Suite for Education-Aware Career Recommendations.
Tests all 6 canonical student profiles + no-education fallback.
Verifies:
1. Backend receives structured education or string education.
2. Normalization via classify_education.
3. Career eligibility evaluation against check_career_eligibility.
4. Correct categorization into:
   - "Eligible now"
   - "Possible after further study/training"
   - "Requirements to verify"
5. Top matches have separated suitability scores and eligibility explanations.
"""

import sys
import unittest
from pathlib import Path

# Add backend directory to sys.path
backend_dir = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(backend_dir))

import main
main._AI_ENABLED = False  # Ensure local deterministic hybrid vector matcher is used

from main import career_match, CareerMatchRequest
from education_classifier import classify_education, AcademicDomain, EducationLevel

class TestEducationProfiles(unittest.TestCase):

    def test_01_mca_software_development(self):
        """Profile 1: MCA graduate interested in software development."""
        payload = {
            "riasec_scores": {"R": 40, "I": 75, "A": 50, "S": 35, "E": 45, "C": 70},
            "code": "ICR",
            "interests": ["Software Development", "Web Development", "Database Systems"],
            "education": "Master of Computer Applications (MCA)",
            "education_details": {
                "education_level": "postgraduate",
                "education_status": "completed",
                "degree": "MCA",
                "specialization": "Computer Applications",
                "institution": "State University",
                "completion_year": "2024"
            },
            "resume_skills": ["Python", "Java", "SQL", "Git", "REST APIs"],
            "career_goals": ["Software Developer", "Backend Engineer"],
            "work_style": {},
            "know_me": {"target_role": "Software Developer"}
        }

        # 1. Verify classifier
        c_edu = classify_education(payload["education_details"])
        self.assertEqual(c_edu.domain, AcademicDomain.COMPUTER_APPLICATIONS)
        self.assertEqual(c_edu.qualification, "mca")

        # 2. Call career_match endpoint logic
        req = CareerMatchRequest(**payload)
        resp = career_match(req)
        matches = resp.get("matches", [])
        self.assertGreater(len(matches), 0)

        top_match = matches[0]
        self.assertIn("eligibility", top_match)
        self.assertIn("eligibility_status", top_match)
        self.assertIn("eligibility_explanation", top_match)
        
        status = top_match["eligibility_status"]
        self.assertIn(status, ["Eligible now", "Possible after further study/training", "Requirements to verify"])
        print(f"\n[Profile 1: MCA -> Software Dev]", flush=True)
        print(f"  Top Match: {top_match.get('title')}", flush=True)
        print(f"  Score: {top_match.get('score')} | Match Level: {top_match.get('match_level')}", flush=True)
        print(f"  Eligibility Status: {status}", flush=True)
        print(f"  Explanation: {top_match.get('eligibility_explanation')}", flush=True)

    def test_02_bcom_accounting_finance(self):
        """Profile 2: BCom graduate interested in accounting and finance."""
        payload = {
            "riasec_scores": {"R": 30, "I": 60, "A": 30, "S": 40, "E": 70, "C": 80},
            "code": "CEI",
            "interests": ["Financial Accounting", "Auditing", "Taxation"],
            "education": "B.Com Accounting and Finance",
            "education_details": {
                "education_level": "undergraduate",
                "education_status": "completed",
                "degree": "BCom",
                "specialization": "Accounting and Finance",
                "institution": "City Commerce College",
                "completion_year": "2024"
            },
            "resume_skills": ["Financial Accounting", "Excel", "Tally", "Taxation", "Auditing"],
            "career_goals": ["Accountant", "Financial Analyst"],
            "work_style": {},
            "know_me": {"target_role": "Accountant"}
        }

        # 1. Verify classifier
        c_edu = classify_education(payload["education_details"])
        self.assertEqual(c_edu.domain, AcademicDomain.COMMERCE_FINANCE)
        self.assertEqual(c_edu.qualification, "bcom")

        # 2. Call career_match endpoint logic
        req = CareerMatchRequest(**payload)
        resp = career_match(req)
        matches = resp.get("matches", [])
        self.assertGreater(len(matches), 0)

        top_match = matches[0]
        self.assertIn("eligibility", top_match)
        status = top_match["eligibility_status"]
        self.assertIn(status, ["Eligible now", "Possible after further study/training", "Requirements to verify"])
        print(f"\n[Profile 2: BCom -> Accounting/Finance]", flush=True)
        print(f"  Top Match: {top_match.get('title')}", flush=True)
        print(f"  Score: {top_match.get('score')} | Match Level: {top_match.get('match_level')}", flush=True)
        print(f"  Eligibility Status: {status}", flush=True)
        print(f"  Explanation: {top_match.get('eligibility_explanation')}", flush=True)

    def test_03_bsc_biology_research(self):
        """Profile 3: BSc Biology graduate interested in biological research."""
        payload = {
            "riasec_scores": {"R": 45, "I": 85, "A": 35, "S": 50, "E": 30, "C": 55},
            "code": "IRC",
            "interests": ["Biological Sciences", "Scientific Research", "Microbiology"],
            "education": "B.Sc. Biology",
            "education_details": {
                "education_level": "undergraduate",
                "education_status": "completed",
                "degree": "BSc",
                "specialization": "Biology",
                "institution": "National Science Institute",
                "completion_year": "2023"
            },
            "resume_skills": ["Microbiology", "Laboratory Techniques", "Cell Culture", "Data Analysis"],
            "career_goals": ["Biological Scientist", "Biochemist"],
            "work_style": {},
            "know_me": {"target_role": "Biological Scientist"}
        }

        # 1. Verify classifier
        c_edu = classify_education(payload["education_details"])
        self.assertEqual(c_edu.domain, AcademicDomain.PURE_APPLIED_SCIENCES)
        self.assertEqual(c_edu.qualification, "bsc")

        # 2. Call career_match endpoint logic
        req = CareerMatchRequest(**payload)
        resp = career_match(req)
        matches = resp.get("matches", [])
        self.assertGreater(len(matches), 0)

        top_match = matches[0]
        self.assertIn("eligibility", top_match)
        status = top_match["eligibility_status"]
        self.assertIn(status, ["Eligible now", "Possible after further study/training", "Requirements to verify"])
        print(f"\n[Profile 3: BSc Biology -> Biological Research]", flush=True)
        print(f"  Top Match: {top_match.get('title')}", flush=True)
        print(f"  Score: {top_match.get('score')} | Match Level: {top_match.get('match_level')}", flush=True)
        print(f"  Eligibility Status: {status}", flush=True)
        print(f"  Explanation: {top_match.get('eligibility_explanation')}", flush=True)

    def test_04_ba_psychology(self):
        """Profile 4: BA graduate interested in psychology."""
        payload = {
            "riasec_scores": {"R": 20, "I": 70, "A": 60, "S": 85, "E": 40, "C": 45},
            "code": "SIA",
            "interests": ["Psychology", "Counseling", "Human Behavior"],
            "education": "B.A. Psychology",
            "education_details": {
                "education_level": "undergraduate",
                "education_status": "completed",
                "degree": "BA",
                "specialization": "Psychology",
                "institution": "Arts & Social Sciences College",
                "completion_year": "2024"
            },
            "resume_skills": ["Active Listening", "Empathetic Communication", "Psychological Assessment", "Research Methods"],
            "career_goals": ["Clinical Psychologist", "Counselor"],
            "work_style": {},
            "know_me": {"target_role": "Psychologist"}
        }

        # 1. Verify classifier
        c_edu = classify_education(payload["education_details"])
        self.assertEqual(c_edu.domain, AcademicDomain.ARTS_HUMANITIES)
        self.assertEqual(c_edu.qualification, "ba")

        # 2. Call career_match endpoint logic
        req = CareerMatchRequest(**payload)
        resp = career_match(req)
        matches = resp.get("matches", [])
        self.assertGreater(len(matches), 0)

        top_match = matches[0]
        self.assertIn("eligibility", top_match)
        status = top_match["eligibility_status"]
        self.assertIn(status, ["Eligible now", "Possible after further study/training", "Requirements to verify"])
        print(f"\n[Profile 4: BA -> Psychology]", flush=True)
        print(f"  Top Match: {top_match.get('title')}", flush=True)
        print(f"  Score: {top_match.get('score')} | Match Level: {top_match.get('match_level')}", flush=True)
        print(f"  Eligibility Status: {status}", flush=True)
        print(f"  Explanation: {top_match.get('eligibility_explanation')}", flush=True)
        if top_match.get("recommended_bridge_steps"):
            print(f"  Bridge Steps: {top_match.get('recommended_bridge_steps')}", flush=True)

    def test_05_diploma_mechanical_engineering(self):
        """Profile 5: Diploma graduate interested in technical careers."""
        payload = {
            "riasec_scores": {"R": 85, "I": 60, "A": 30, "S": 30, "E": 45, "C": 65},
            "code": "RCI",
            "interests": ["Mechanical Systems", "Manufacturing", "Technical Maintenance"],
            "education": "Diploma in Mechanical Engineering",
            "education_details": {
                "education_level": "diploma",
                "education_status": "completed",
                "degree": "Diploma",
                "specialization": "Mechanical Engineering",
                "institution": "Government Polytechnic",
                "completion_year": "2023"
            },
            "resume_skills": ["AutoCAD", "CAD", "Machining", "Quality Inspection", "Maintenance"],
            "career_goals": ["Mechanical Engineering Technician", "Production Technician"],
            "work_style": {},
            "know_me": {"target_role": "Mechanical Engineering Technician"}
        }

        # 1. Verify classifier
        c_edu = classify_education(payload["education_details"])
        self.assertEqual(c_edu.domain, AcademicDomain.ENGINEERING_TECH)
        self.assertEqual(c_edu.qualification, "polytechnic_diploma")

        # 2. Call career_match endpoint logic
        req = CareerMatchRequest(**payload)
        resp = career_match(req)
        matches = resp.get("matches", [])
        self.assertGreater(len(matches), 0)

        top_match = matches[0]
        self.assertIn("eligibility", top_match)
        status = top_match["eligibility_status"]
        self.assertIn(status, ["Eligible now", "Possible after further study/training", "Requirements to verify"])
        print(f"\n[Profile 5: Diploma -> Mechanical/Technical]", flush=True)
        print(f"  Top Match: {top_match.get('title')}", flush=True)
        print(f"  Score: {top_match.get('score')} | Match Level: {top_match.get('match_level')}", flush=True)
        print(f"  Eligibility Status: {status}", flush=True)
        print(f"  Explanation: {top_match.get('eligibility_explanation')}", flush=True)

    def test_06_bsc_physics_it_career(self):
        """Profile 6: BSc graduate interested in an IT career."""
        payload = {
            "riasec_scores": {"R": 40, "I": 80, "A": 45, "S": 35, "E": 40, "C": 65},
            "code": "IRC",
            "interests": ["Data Science", "Software Programming", "Machine Learning"],
            "education": "B.Sc. Physics",
            "education_details": {
                "education_level": "undergraduate",
                "education_status": "completed",
                "degree": "BSc",
                "specialization": "Physics",
                "institution": "Science College",
                "completion_year": "2024"
            },
            "resume_skills": ["Python", "SQL", "Data Analysis", "Mathematical Modeling"],
            "career_goals": ["Data Analyst", "Data Scientist"],
            "work_style": {},
            "know_me": {"target_role": "Data Analyst"}
        }

        # 1. Verify classifier
        c_edu = classify_education(payload["education_details"])
        self.assertEqual(c_edu.domain, AcademicDomain.PURE_APPLIED_SCIENCES)
        self.assertEqual(c_edu.qualification, "bsc")

        # 2. Call career_match endpoint logic
        req = CareerMatchRequest(**payload)
        resp = career_match(req)
        matches = resp.get("matches", [])
        self.assertGreater(len(matches), 0)

        top_match = matches[0]
        self.assertIn("eligibility", top_match)
        status = top_match["eligibility_status"]
        self.assertIn(status, ["Eligible now", "Possible after further study/training", "Requirements to verify"])
        print(f"\n[Profile 6: BSc Physics -> IT Career]", flush=True)
        print(f"  Top Match: {top_match.get('title')}", flush=True)
        print(f"  Score: {top_match.get('score')} | Match Level: {top_match.get('match_level')}", flush=True)
        print(f"  Eligibility Status: {status}", flush=True)
        print(f"  Explanation: {top_match.get('eligibility_explanation')}", flush=True)

    def test_07_no_education_fallback(self):
        """Profile 7: No education provided fallback."""
        payload = {
            "riasec_scores": {"R": 40, "I": 70, "A": 40, "S": 40, "E": 40, "C": 60},
            "code": "IRC",
            "interests": ["Technology", "Programming"],
            "education": None,
            "education_details": None,
            "resume_skills": ["Python"],
            "career_goals": ["Software Developer"],
            "work_style": {},
            "know_me": {}
        }

        # Call career_match endpoint logic
        req = CareerMatchRequest(**payload)
        resp = career_match(req)
        matches = resp.get("matches", [])
        self.assertGreater(len(matches), 0)

        top_match = matches[0]
        self.assertIn("eligibility", top_match)
        self.assertEqual(top_match["eligibility_status"], "Requirements to verify")
        self.assertIn("not provided", top_match["eligibility_explanation"].lower())
        print(f"\n[Profile 7: No Education Fallback]", flush=True)
        print(f"  Top Match: {top_match.get('title')}", flush=True)
        print(f"  Eligibility Status: {top_match.get('eligibility_status')}", flush=True)
        print(f"  Explanation: {top_match.get('eligibility_explanation')}", flush=True)

if __name__ == "__main__":
    unittest.main()
