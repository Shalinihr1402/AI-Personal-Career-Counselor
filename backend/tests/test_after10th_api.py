"""
Stage 5 FastAPI Endpoint & Regression Integration Tests.
Covers all /api/after10th/* endpoints, safeguards, edge cases, invalid payloads,
and existing API regression checks via FastAPI TestClient.
"""

import os
import sys
import unittest
from fastapi.testclient import TestClient

backend_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if backend_dir not in sys.path:
    sys.path.insert(0, backend_dir)

import main
main._AI_ENABLED = False  # Deterministic local matching without external Groq calls

client = TestClient(main.app)


class TestAfter10thAPI(unittest.TestCase):
    def test_01_valid_assessment_submission_and_normalization(self):
        resp = client.post(
            "/api/after10th/assessment",
            json={
                "board": "Karnataka SSLC (KSEAB)",
                "medium_of_instruction": "English",
                "subject_marks": {"Maths": 86, "Science": 82, "English": 80, "Social": 78},
                "favourite_subjects": ["Mathematics", "Computer Applications"],
                "challenging_subjects": ["Kannada"],
                "activities": ["Coding puzzles", "Building web pages"],
                "topics_to_explore": ["Software", "Technology"],
                "skills_and_strengths": {"logical_thinking": 5, "problem_solving": 4.5, "technical_ability": 4.5},
                "learning_preferences": ["Hands-on labs"],
                "preferred_work_orientations": ["Technical", "Academic"],
                "unsure_about_career": True,
            },
        )
        self.assertEqual(resp.status_code, 200)
        data = resp.json()
        self.assertEqual(data["status"], "validated")
        self.assertEqual(data["persistence_mode"], "stateless")
        self.assertEqual(data["evidence_coverage"]["aspirations_state"], "explicitly_unsure")
        self.assertFalse(data["evidence_coverage"]["is_provisional"])
        self.assertIn("mathematics", data["normalized_profile"]["subject_marks"])
        self.assertIn("admission_disclaimer", data)

    def test_02_invalid_and_missing_assessment_fields(self):
        # Invalid subject mark (> 100) -> 422
        bad_mark = client.post("/api/after10th/assessment", json={"subject_marks": {"Math": 120}})
        self.assertEqual(bad_mark.status_code, 422)

        # Invalid RIASEC key -> 422
        bad_riasec = client.post("/api/after10th/assessment", json={"riasec_scores": {"Z": 50}})
        self.assertEqual(bad_riasec.status_code, 422)

        # Missing evidence -> 200 with provisional flag and missing_sections tracked
        missing = client.post("/api/after10th/assessment", json={})
        self.assertEqual(missing.status_code, 200)
        m_data = missing.json()
        self.assertTrue(m_data["evidence_coverage"]["is_provisional"])
        self.assertEqual(m_data["evidence_coverage"]["aspirations_state"], "missing")
        self.assertEqual(len(m_data["evidence_coverage"]["missing_sections"]), 6)

    def test_03_pathway_retrieval_and_details(self):
        # All Karnataka pathways
        resp = client.get("/api/after10th/pathways?state_code=KA")
        self.assertEqual(resp.status_code, 200)
        data = resp.json()
        self.assertEqual(data["pathway_count"], 7)
        self.assertEqual(data["combination_count"], 24)

        # Filter by category
        resp_dip = client.get("/api/after10th/pathways?state_code=KA&category=polytechnic_diploma")
        self.assertEqual(resp_dip.status_code, 200)
        self.assertEqual(resp_dip.json()["combination_count"], 7)

        # Invalid category -> 422
        bad_cat = client.get("/api/after10th/pathways?category=invalid_cat")
        self.assertEqual(bad_cat.status_code, 422)

        # Single pathway detail + compatible careers
        detail = client.get("/api/after10th/pathways/ka_puc_sci_pcmc")
        self.assertEqual(detail.status_code, 200)
        d_json = detail.json()
        self.assertEqual(d_json["pathway"]["code"], "PCMC")
        self.assertGreater(len(d_json["further_education_options"]), 0)
        self.assertGreater(len(d_json["compatible_future_careers"]), 0)

        # Unknown pathway -> 404
        not_found = client.get("/api/after10th/pathways/unknown_pathway_123")
        self.assertEqual(not_found.status_code, 404)

    def test_04_stream_recommendations_multiple_pathways_and_unsure_goal(self):
        resp = client.post(
            "/api/after10th/stream-recommendations",
            json={
                "subject_marks": {"Mathematics": 84, "Social Studies": 85, "Computer Applications": 86},
                "favourite_subjects": ["Mathematics", "Social Studies", "Computer Applications"],
                "activities": ["Coding mini websites", "Organizing business fairs"],
                "topics_to_explore": ["Business", "Coding", "Finance", "Analytics"],
                "skills_and_strengths": {"logical_thinking": 4.5, "communication": 4, "leadership_teamwork": 4},
                "preferred_work_orientations": ["Business", "Technical"],
                "unsure_about_career": True,
                "limit": 6,
            },
        )
        self.assertEqual(resp.status_code, 200)
        data = resp.json()
        self.assertFalse(data["is_provisional"])
        self.assertFalse(data["no_suitable_pathway_found"])
        recs = data["recommendations"]
        self.assertEqual(len(recs), 6)
        # Verify separate fields preserved
        first = recs[0]
        self.assertIn("suitability_score", first)
        self.assertIn("academic_readiness", first)
        self.assertIn("formal_eligibility", first)
        self.assertEqual(first["breakdown"]["m_aspirations"], 0.5)

    def test_05_insufficient_evidence_and_partially_verified_and_eligibility(self):
        # Empty payload -> provisional + no_suitable_pathway_found=True
        empty_resp = client.post("/api/after10th/stream-recommendations", json={})
        self.assertEqual(empty_resp.status_code, 200)
        e_data = empty_resp.json()
        self.assertTrue(e_data["is_provisional"])
        self.assertTrue(e_data["no_suitable_pathway_found"])
        self.assertEqual(e_data["recommendations"], [])

        # Low marks (<35%) -> not_eligible for Polytechnic Diploma, but suitability stays intact!
        low_resp = client.post(
            "/api/after10th/stream-recommendations",
            json={
                "subject_marks": {"Mathematics": 32, "Science": 33, "English": 35},
                "favourite_subjects": ["Computer Applications", "Mathematics"],
                "activities": ["Coding apps", "Fixing computers"],
                "topics_to_explore": ["Software", "Coding"],
                "skills_and_strengths": {"logical_thinking": 4.5, "technical_ability": 4.5},
                "preferred_work_orientations": ["Technical", "Practical"],
                "unsure_about_career": True,
                "limit": 24,
            },
        )
        self.assertEqual(low_resp.status_code, 200)
        recs = low_resp.json()["recommendations"]
        dip_cse = next(r for r in recs if r["pathway_id"] == "ka_dip_cse")
        self.assertGreaterEqual(dip_cse["suitability_score"], 72.0)
        self.assertEqual(dip_cse["formal_eligibility"]["formal_eligibility_status"], "not_eligible")

        # Partially verified pathway preserves status & unverified_items
        voc = next(r for r in recs if r["pathway_id"] == "ka_voc_dvoc_nsqf")
        self.assertEqual(voc["verification_status"], "partially_verified_institution_varies")
        self.assertEqual(voc["formal_eligibility"]["formal_eligibility_status"], "requirements_to_verify")
        self.assertGreater(len(voc["formal_eligibility"]["unverified_items"]), 0)

    def test_06_integrated_guidance_report_and_career_routes(self):
        rep_resp = client.post(
            "/api/after10th/guidance-report",
            json={
                "board": "Karnataka SSLC (KSEAB)",
                "subject_marks": {"Mathematics": 90, "Science": 86, "Computer Applications": 92},
                "favourite_subjects": ["Mathematics", "Computer Applications"],
                "activities": ["Coding apps", "Solving logic puzzles"],
                "topics_to_explore": ["Software", "AI"],
                "skills_and_strengths": {"logical_thinking": 5, "problem_solving": 5, "technical_ability": 5},
                "preferred_work_orientations": ["Technical"],
                "curious_careers": ["Software Developer"],
            },
        )
        self.assertEqual(rep_resp.status_code, 200)
        rep = rep_resp.json()
        self.assertFalse(rep["is_provisional"])
        for key in [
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
        ]:
            self.assertIn(key, rep)
        self.assertGreater(len(rep["section_g_future_career_recommendations"]), 0)

        # Multiple routes to Software Developers
        routes_resp = client.get("/api/after10th/career-routes/software-developers")
        self.assertEqual(routes_resp.status_code, 200)
        routes_data = routes_resp.json()
        self.assertGreaterEqual(routes_data["total_routes_found"], 3)
        starts = {r["starting_pathway_id"] for r in routes_data["routes"]}
        self.assertIn("ka_puc_sci_pcmc", starts)
        self.assertIn("ka_dip_cse", starts)
        self.assertIn("ka_puc_com_ceba", starts)

        # Unsupported state -> 404
        bad_state = client.get("/api/after10th/career-routes/software-developers?state_code=XX")
        self.assertEqual(bad_state.status_code, 404)

    def test_07_existing_api_regression_intact(self):
        # Root health
        r_root = client.get("/")
        self.assertEqual(r_root.status_code, 200)
        self.assertIn("Welcome to AI Personal Career Counselor API", r_root.json()["message"])

        # Existing careers endpoint
        r_careers = client.get("/api/careers?q=software")
        self.assertEqual(r_careers.status_code, 200)

        # Existing career-match endpoint (graduate profile)
        r_match = client.post(
            "/api/career-match",
            json={
                "riasec_scores": {"R": 40, "I": 75, "A": 50, "S": 35, "E": 45, "C": 70},
                "code": "ICR",
                "interests": ["Software Development", "Web Development"],
                "education": "Master of Computer Applications (MCA)",
                "resume_skills": ["Python", "Java", "SQL", "Git"],
                "career_goals": ["Software Developer"],
            },
        )
        self.assertEqual(r_match.status_code, 200)
        m_data = r_match.json()
        self.assertGreater(len(m_data["matches"]), 0)
        self.assertEqual(m_data["matches"][0]["title"], "Software Developers")

    def test_08_partial_83pct_missing_skills_must_be_provisional(self):
        # Audit regression case: 83% completeness (skills_and_strengths omitted -> 25% weight forced to 0)
        partial_payload = {
            "state_code": "KA",
            "board": "Karnataka SSLC (KSEAB)",
            "medium_of_instruction": "English",
            "subject_marks": {"Mathematics": 88, "Science": 84},
            "favourite_subjects": ["Mathematics"],
            "interests": ["programming", "mathematics"],
            "learning_preferences": ["analytical"],
            "unsure_about_career": True,
        }

        assess = client.post("/api/after10th/assessment", json=partial_payload)
        self.assertEqual(assess.status_code, 200)
        a_json = assess.json()["evidence_coverage"]
        self.assertEqual(a_json["completeness_ratio"], 0.83)
        self.assertIn("skills_and_strengths", a_json["missing_sections"])
        self.assertEqual(a_json["missing_suitability_weight_pct"], 25)
        self.assertTrue(a_json["is_provisional"])
        self.assertEqual(a_json["reliability_level"], "provisional")

        streams = client.post("/api/after10th/stream-recommendations", json={**partial_payload, "limit": 3})
        self.assertEqual(streams.status_code, 200)
        s_json = streams.json()
        self.assertTrue(s_json["is_provisional"])
        self.assertEqual(s_json["reliability_level"], "provisional")
        self.assertEqual(s_json["evidence_coverage"]["missing_suitability_weight_pct"], 25)
        self.assertEqual(s_json["recommendations"][0]["breakdown"]["m_skills"], 0.0)

        rep = client.post("/api/after10th/guidance-report", json={**partial_payload, "include_career_engine": False})
        self.assertEqual(rep.status_code, 200)
        r_json = rep.json()
        self.assertTrue(r_json["is_provisional"])
        self.assertEqual(r_json["reliability_level"], "provisional")


if __name__ == "__main__":
    unittest.main()
