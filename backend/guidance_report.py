"""
guidance_report.py
Module 5: Integrated After-10th Stream & Career Guidance Report Generator.

Combines:
- Module 1: student_assessment.py (Normalized profile & evidence tracking)
- Module 2: education_pathway_engine.py (Verified Karnataka catalogue & eligibility)
- Module 3: stream_matcher.py (Engine 3 stream suitability, readiness, eligibility)
- Module 4: pathway_mapper.py (Engine 4 multi-route 10th -> further study -> career mapper)
- Engine 1: matcher.py (Untouched O*NET hybrid career recommendation engine)

Produces Sections A through J strictly preserving the separation between
stream suitability and career compatibility, and never presenting partially
verified pathways as guaranteed.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from education_pathway_engine import EducationPathwayEngine, default_pathway_engine
from matcher import hybrid_career_match, is_semantic_engine_ready
from pathway_mapper import PathwayMapper, default_pathway_mapper
from stream_matcher import StreamMatcher, default_stream_matcher
from student_assessment import (
    After10thAssessmentProfile,
    parse_after10th_assessment,
    to_career_matcher_payload,
)


class GuidanceReportGenerator:
    """Orchestrates all 4 interconnected engines into one structured Sections A-J report."""

    def __init__(
        self,
        pathway_engine: Optional[EducationPathwayEngine] = None,
        stream_matcher: Optional[StreamMatcher] = None,
        pathway_mapper: Optional[PathwayMapper] = None,
    ):
        self.engine = pathway_engine or default_pathway_engine
        self.stream_matcher = stream_matcher or default_stream_matcher
        self.pathway_mapper = pathway_mapper or default_pathway_mapper

    def generate(
        self,
        assessment_input: Dict[str, Any] | After10thAssessmentProfile,
        stream_limit: int = 6,
        career_limit: int = 6,
        include_career_engine: bool = True,
    ) -> Dict[str, Any]:
        profile = (
            assessment_input
            if isinstance(assessment_input, After10thAssessmentProfile)
            else parse_after10th_assessment(assessment_input)
        )

        # 1. Engine 2 + Engine 3: Stream Recommendations
        stream_res = self.stream_matcher.recommend_streams(profile, limit=stream_limit)
        stream_recs = stream_res.get("recommendations", [])

        # 2. Engine 1 (Untouched O*NET Career Matcher): Future Career Directions
        raw_careers: List[Dict[str, Any]] = []
        career_engine_source = "hybrid_vector"
        if include_career_engine and profile.evidence_status.completeness_ratio > 0.0 and is_semantic_engine_ready():
            payload = to_career_matcher_payload(profile)
            raw_careers = hybrid_career_match(
                riasec_scores=payload["riasec_scores"],
                interests=payload["interests"],
                resume_skills=payload["resume_skills"],
                know_me=payload["know_me"],
                free_text=payload["free_text"],
                career_goals=payload["career_goals"],
                education_level=payload["education_level"],
                limit=career_limit,
            )
        elif profile.evidence_status.completeness_ratio == 0.0:
            career_engine_source = "insufficient_evidence"
        else:
            career_engine_source = "unavailable"

        # 3. Engine 4: Map multi-step education routes for each recommended career
        future_careers_out: List[Dict[str, Any]] = []
        education_required_map: List[Dict[str, Any]] = []

        for rank_idx, c in enumerate(raw_careers, start=1):
            c_slug = c.get("slug") or ""
            route_info = self.pathway_mapper.get_routes_for_career(
                c_slug or c.get("title", ""),
                state_code=profile.state_code,
                max_routes=5,
            )
            routes = route_info.get("routes", [])
            # Note clearly for 10th students that these are future directions requiring post-10th study
            career_entry = {
                "rank": rank_idx,
                "title": c.get("title"),
                "slug": c_slug,
                "field": c.get("field"),
                "riasec_code": c.get("riasec_code"),
                "career_compatibility_score": c.get("score"),  # Preserved untouched Engine 1 score
                "why_it_matches": c.get("why_it_fits"),
                "required_skills": c.get("key_skills", []),
                "software_tools": c.get("software_tools", []),
                "salary_india": c.get("salary_india"),
                "stage_note": "Future career direction after completing post-10th education & qualifications.",
                "possible_routes_count": len(routes),
            }
            future_careers_out.append(career_entry)

            education_required_map.append({
                "career_title": c.get("title"),
                "career_slug": c_slug,
                "onet_typical_education": route_info.get("onet_typical_education"),
                "is_mandatory_statutory": route_info.get("is_mandatory_statutory", False),
                "statutory_note": route_info.get("statutory_note", ""),
                "required_10th_12th_constraint": route_info.get("required_10th_12th_constraint", ""),
                "routes_from_10th": routes,
            })

        # Section A: Student Profile Summary
        sorted_riasec = sorted(profile.riasec_scores.items(), key=lambda x: x[1], reverse=True)
        riasec_code = "".join(k for k, _ in sorted_riasec[:3])
        section_a = {
            "state_code": profile.state_code,
            "board": profile.board,
            "medium_of_instruction": profile.medium_of_instruction,
            "medium_supported_currently": profile.medium_supported_currently,
            "medium_note": (
                None if profile.medium_supported_currently
                else f"{profile.medium_of_instruction}-medium catalogue expansion is planned; showing verified English-medium Karnataka pathways."
            ),
            "aggregate_percentage": profile.aggregate_percentage,
            "subject_marks": profile.subject_marks,
            "favourite_subjects": profile.favourite_subjects,
            "challenging_subjects": profile.challenging_subjects,
            "interests": {
                "activities_enjoyed": profile.activities_enjoyed,
                "topics_to_explore": profile.topics_to_explore,
                "problems_enjoyed": profile.problems_enjoyed,
                "hobbies": profile.hobbies,
            },
            "skills_and_strengths": {
                "ratings": profile.skill_ratings,
                "strength_tags": profile.strength_tags,
            },
            "learning_preferences": profile.learning_preferences,
            "preferred_work_orientations": profile.preferred_work_orientations,
            "curious_careers": profile.curious_careers,
            "unsure_about_career": profile.unsure_about_career,
            "riasec_code": riasec_code,
            "riasec_scores": profile.riasec_scores,
            "riasec_source": profile.riasec_source,
            "completeness_ratio": profile.evidence_status.completeness_ratio,
            "missing_sections": profile.evidence_status.missing_sections,
        }

        # Section C: Chart-ready Stream Suitability Scores
        section_c = [
            {
                "rank": idx + 1,
                "pathway_id": r["pathway_id"],
                "code": r["code"],
                "pathway_name": r["pathway_name"],
                "category": r["category"],
                "suitability_score": r["suitability_score"],
                "match_category": r["match_category"],
            }
            for idx, r in enumerate(stream_recs)
        ]

        # Section D: Academic Readiness
        section_d = [
            {
                "pathway_id": r["pathway_id"],
                "pathway_name": r["pathway_name"],
                "academic_readiness": r["academic_readiness"],
            }
            for r in stream_recs
        ]

        # Section E: Formal Admission Eligibility
        section_e = [
            {
                "pathway_id": r["pathway_id"],
                "pathway_name": r["pathway_name"],
                "formal_eligibility": r["formal_eligibility"],
            }
            for r in stream_recs
        ]

        # Section F: Future Education Options aggregated from top pathways
        seen_deg = set()
        section_f: List[Dict[str, Any]] = []
        for r in stream_recs[:3]:
            for opt in r.get("future_education_options", []):
                oid = opt.get("id")
                if oid and oid not in seen_deg:
                    seen_deg.add(oid)
                    section_f.append({
                        "via_pathway_id": r["pathway_id"],
                        "via_pathway_name": r["pathway_name"],
                        **opt,
                    })

        # Section I: Alternative Routes (Good Alternative pathways + secondary careers from top pathway)
        alt_streams = [
            {
                "pathway_id": r["pathway_id"],
                "pathway_name": r["pathway_name"],
                "suitability_score": r["suitability_score"],
                "match_category": r["match_category"],
                "why_it_matches": r["why_it_matches"],
                "institutional_availability": r["institutional_availability"],
                "verification_status": r["verification_status"],
            }
            for r in stream_recs[1:]
        ]
        related_from_top = []
        if stream_recs:
            top_pid = stream_recs[0]["pathway_id"]
            rev = self.pathway_mapper.get_careers_for_pathway(top_pid, limit=6)
            related_from_top = rev.get("careers", [])

        section_i = {
            "alternative_streams": alt_streams,
            "additional_careers_from_top_pathway": related_from_top,
        }

        # Section J: Suggested Next Steps (grounded in actual profile & verified sources)
        section_j = self._build_next_steps(profile, stream_recs, education_required_map)

        return {
            "report_version": "1.0",
            "catalogue_metadata": self.engine.metadata,
            "has_sufficient_evidence": stream_res.get("has_sufficient_evidence", False),
            "no_suitable_pathway_found": stream_res.get("no_suitable_pathway_found", False),
            "is_provisional": stream_res.get("is_provisional", False),
            "reliability_level": stream_res.get("reliability_level", "provisional"),
            "completeness_ratio": stream_res.get("completeness_ratio", profile.evidence_status.completeness_ratio),
            "missing_suitability_weight_pct": stream_res.get("missing_suitability_weight_pct", 0),
            "provisional_reason": stream_res.get("provisional_reason"),
            "missing_evidence_warnings": stream_res.get("missing_evidence_warnings", []),
            "career_engine_source": career_engine_source,
            "section_a_student_profile_summary": section_a,
            "section_b_ranked_educational_pathways": stream_recs,
            "section_c_stream_suitability_scores": section_c,
            "section_d_academic_readiness": section_d,
            "section_e_formal_admission_eligibility": section_e,
            "section_f_future_education_options": section_f,
            "section_g_future_career_recommendations": future_careers_out,
            "section_h_education_required_for_careers": education_required_map,
            "section_i_alternative_routes": section_i,
            "section_j_suggested_next_steps": section_j,
        }

    def _build_next_steps(
        self,
        profile: After10thAssessmentProfile,
        stream_recs: List[Dict[str, Any]],
        edu_req_map: List[Dict[str, Any]],
    ) -> Dict[str, Any]:
        if not stream_recs:
            return {
                "recommended_next_education_step": "Complete the interests, skills, and subject preferences sections to unlock tailored after-10th recommendations.",
                "subjects_to_focus_on": [],
                "skills_to_develop": [],
                "activities_to_explore": [],
                "admission_requirements_to_verify": [
                    "Verify SSLC marks and preferred PU college / Polytechnic / ITI schedules on official Karnataka portals."
                ],
            }

        top = stream_recs[0]
        alt = stream_recs[1] if len(stream_recs) > 1 else None

        next_step = f"Shortlist {top['pathway_name']} ({top['suitability_score']}% suitability)"
        if alt:
            next_step += f" along with {alt['pathway_name']} ({alt['suitability_score']}%) as an alternative."

        focus_subjects = [s for s in top.get("subjects_to_study", [])[:4] if "Language" not in s]
        for attn in top.get("academic_readiness", {}).get("attention_subjects", []):
            if attn not in focus_subjects:
                focus_subjects.append(f"Strengthen foundation: {attn}")

        skills_to_develop = list(dict.fromkeys(
            top.get("supporting_skills", [])[:3]
            + [sk for c in edu_req_map[:2] for r in c.get("routes_from_10th", [])[:1] for sk in r.get("entrances_and_exams", [])]
        ))

        verify_list = [
            f"Confirm whether {top['pathway_name']} is offered at your target college ({top.get('availability_note')})."
        ]
        for u in top.get("formal_eligibility", {}).get("unverified_items", []):
            verify_list.append(u)
        if top.get("official_source_url"):
            verify_list.append(f"Check current-year circulars and admission schedule at {top['official_source_url']}.")

        return {
            "recommended_next_education_step": next_step,
            "subjects_to_focus_on": focus_subjects,
            "skills_to_develop": skills_to_develop,
            "activities_to_explore": profile.activities_enjoyed[:3] or profile.topics_to_explore[:3],
            "admission_requirements_to_verify": list(dict.fromkeys(verify_list)),
        }


default_guidance_report_generator = GuidanceReportGenerator()
