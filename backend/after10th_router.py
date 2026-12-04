"""
after10th_router.py
FastAPI APIRouter connecting the 5 Stage-4 After-10th Backend Engines:
- student_assessment.py
- education_pathway_engine.py
- stream_matcher.py
- pathway_mapper.py
- guidance_report.py

Preserves the existing O*NET career matcher (matcher.py) and its 35/20/10/25/10
weights completely untouched. Provides stateless REST endpoints with Pydantic v2
validation, transparent evidence tracking, provisional safeguards, and official
verification disclosures.
"""

from __future__ import annotations

from typing import Annotated, Any, Dict, List, Optional
from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel, Field, field_validator

from education_pathway_engine import default_pathway_engine
from guidance_report import default_guidance_report_generator
from pathway_mapper import default_pathway_mapper
from stream_matcher import default_stream_matcher
from student_assessment import (
    After10thAssessmentProfile,
    evaluate_evidence_coverage,
    parse_after10th_assessment,
    to_career_matcher_payload,
)


router = APIRouter(prefix="/api/after10th", tags=["After-10th Guidance"])

VALID_PATHWAY_CATEGORIES = {
    "puc_science",
    "puc_commerce",
    "puc_arts",
    "polytechnic_diploma",
    "iti_vocational",
    "vocational_nsqf",
    "sports_education",
    "other_recognized",
}

ADMISSION_DISCLAIMER = (
    "Recommendations highlight possible verified educational pathways and future career "
    "directions based on your profile; they do not guarantee college admission or employment. "
    "Institutional combination availability and cutoff marks vary and must be confirmed via "
    "official portals (DPUE/KSEAB, DTE Karnataka, DITE/NCVT, DYES, KEA)."
)


# ============================================================================
# PYDANTIC REQUEST & RESPONSE SCHEMAS
# ============================================================================

class After10thAssessmentInput(BaseModel):
    """Structured After-10th student assessment intake schema."""
    state_code: str = Field(default="KA", min_length=2, max_length=5)
    board: str = Field(default="Karnataka SSLC (KSEAB)", max_length=120)
    medium_of_instruction: str = Field(default="English", max_length=60)
    subject_marks: Dict[str, float] = Field(default_factory=dict)
    aggregate_percentage: Optional[float] = Field(default=None, ge=0.0, le=100.0)
    favourite_subjects: List[str] = Field(default_factory=list)
    challenging_subjects: List[str] = Field(default_factory=list)

    # Interests (either nested object or flat arrays)
    interests: Dict[str, List[str]] | List[str] | None = None
    activities: List[str] = Field(default_factory=list)
    topics_to_explore: List[str] = Field(default_factory=list)
    problems_enjoyed: List[str] = Field(default_factory=list)
    hobbies: List[str] = Field(default_factory=list)

    # Skills & strengths
    skills_and_strengths: Dict[str, Any] | List[str] = Field(default_factory=dict)
    strengths: List[str] = Field(default_factory=list)

    # Learning preferences & aspirations
    learning_preferences: List[str] = Field(default_factory=list)
    aspirations: Dict[str, Any] | None = None
    curious_careers: List[str] = Field(default_factory=list)
    work_activities_enjoyed: List[str] = Field(default_factory=list)
    preferred_work_orientations: List[str] = Field(default_factory=list)
    unsure_about_career: bool = False

    # Optional explicit RIASEC
    riasec_scores: Optional[Dict[str, float]] = None

    @field_validator("subject_marks")
    @classmethod
    def validate_subject_marks_range(cls, v: Dict[str, float]) -> Dict[str, float]:
        for subj, mark in v.items():
            if not subj or not str(subj).strip():
                raise ValueError("Subject name in subject_marks cannot be blank.")
            if mark < 0.0 or mark > 100.0:
                raise ValueError(f"Subject mark for '{subj}' must be between 0 and 100 (got {mark}).")
        return v

    @field_validator("riasec_scores")
    @classmethod
    def validate_riasec_range(cls, v: Optional[Dict[str, float]]) -> Optional[Dict[str, float]]:
        if v is None:
            return None
        valid_dims = {"R", "I", "A", "S", "E", "C"}
        for dim, score in v.items():
            if dim not in valid_dims:
                raise ValueError(f"Invalid RIASEC dimension '{dim}'. Expected one of R, I, A, S, E, C.")
            if score < 0.0 or score > 100.0:
                raise ValueError(f"RIASEC score for '{dim}' must be between 0 and 100.")
        return v


class StreamRecommendationRequest(After10thAssessmentInput):
    limit: int = Field(default=8, ge=1, le=24)
    min_suitability_threshold: float = Field(default=0.0, ge=0.0, le=100.0)


class GuidanceReportRequest(After10thAssessmentInput):
    stream_limit: int = Field(default=6, ge=1, le=24)
    career_limit: int = Field(default=6, ge=1, le=15)
    include_career_engine: bool = True


def _build_evidence_meta(
    profile: After10thAssessmentProfile,
    no_suitable_pathway_found: bool = False,
) -> Dict[str, Any]:
    return evaluate_evidence_coverage(
        profile,
        no_suitable_pathway_found=no_suitable_pathway_found,
    )


# ============================================================================
# ENDPOINTS
# ============================================================================

@router.post("/assessment")
def submit_after10th_assessment(req: After10thAssessmentInput) -> Dict[str, Any]:
    """
    Validates and normalizes an After-10th student assessment without forcing
    a career goal. Distinguishes explicit 'unsure_about_career' from missing fields.
    """
    profile = parse_after10th_assessment(req.model_dump())
    meta = _build_evidence_meta(profile)
    onet_preview = to_career_matcher_payload(profile)
    return {
        "status": "validated",
        "persistence_mode": "stateless",
        "normalized_profile": profile.to_dict(),
        "evidence_coverage": meta,
        "onet_matcher_payload_preview": onet_preview,
        "admission_disclaimer": ADMISSION_DISCLAIMER,
    }


@router.get("/pathways")
def list_after10th_pathways(
    state_code: Annotated[str, Query(min_length=2, max_length=5)] = "KA",
    category: Annotated[Optional[str], Query()] = None,
) -> Dict[str, Any]:
    """
    Retrieves available post-10th educational pathways and verified combinations
    for a state (Karnataka 'KA' supported initially).
    """
    state_norm = state_code.strip().upper()
    if category and category not in VALID_PATHWAY_CATEGORIES:
        raise HTTPException(
            status_code=422,
            detail=f"Invalid category '{category}'. Allowed: {sorted(VALID_PATHWAY_CATEGORIES)}",
        )

    pathways = default_pathway_engine.list_pathways(state_code=state_norm, category_code=category)
    combinations = default_pathway_engine.list_combinations(state_code=state_norm, category=category)

    if not pathways and not combinations:
        raise HTTPException(
            status_code=404,
            detail=f"No verified education pathways available for state '{state_norm}'"
            + (f" and category '{category}'." if category else "."),
        )

    return {
        "state_code": state_norm,
        "category_filter": category,
        "catalogue_metadata": default_pathway_engine.metadata,
        "pathway_count": len(pathways),
        "combination_count": len(combinations),
        "pathways": pathways,
        "combinations": combinations,
        "admission_disclaimer": ADMISSION_DISCLAIMER,
    }


@router.get("/pathways/{pathway_id}")
def get_after10th_pathway_detail(
    pathway_id: str,
    career_limit: Annotated[int, Query(ge=1, le=50)] = 20,
) -> Dict[str, Any]:
    """
    Retrieves complete details for a single post-10th pathway/combination:
    subjects, duration, requirements, verification status, unverified items,
    future education options, transitions, and linked O*NET future careers.
    """
    comb = default_pathway_engine.get_combination(pathway_id)
    if not comb:
        raise HTTPException(status_code=404, detail=f"Education pathway '{pathway_id}' not found.")

    req_summary = default_pathway_engine.get_requirements_summary(pathway_id)
    next_quals = default_pathway_engine.get_next_qualifications(pathway_id)
    transitions_from = default_pathway_engine.get_transitions_from(pathway_id)
    reverse_careers = default_pathway_mapper.get_careers_for_pathway(pathway_id, limit=career_limit)

    return {
        "pathway_id": pathway_id,
        "pathway": comb,
        "requirements_summary": req_summary,
        "further_education_options": next_quals,
        "verified_transitions": transitions_from,
        "compatible_future_careers": reverse_careers.get("careers", []),
        "career_families": reverse_careers.get("career_families", []),
        "admission_disclaimer": ADMISSION_DISCLAIMER,
    }


@router.post("/stream-recommendations")
def generate_after10th_stream_recommendations(req: StreamRecommendationRequest) -> Dict[str, Any]:
    """
    Runs Engine 2 + Engine 3 (stream_matcher.py) using the approved suitability formula,
    strictly separating Personal Suitability, Academic Readiness, and Formal Eligibility.
    """
    profile = parse_after10th_assessment(req.model_dump())
    if profile.state_code != "KA":
        raise HTTPException(
            status_code=404,
            detail=f"State '{profile.state_code}' pathways are not yet populated. Currently supported: 'KA' (Karnataka).",
        )

    result = default_stream_matcher.recommend_streams(
        profile=profile,
        limit=req.limit,
        min_suitability_threshold=req.min_suitability_threshold,
    )
    evidence_meta = _build_evidence_meta(
        profile,
        no_suitable_pathway_found=bool(result.get("no_suitable_pathway_found")),
    )

    return {
        **result,
        "evidence_coverage": evidence_meta,
        "is_provisional": evidence_meta["is_provisional"],
        "reliability_level": evidence_meta["reliability_level"],
        "provisional_reason": evidence_meta["provisional_reason"],
        "admission_disclaimer": ADMISSION_DISCLAIMER,
    }


@router.post("/guidance-report")
def generate_after10th_guidance_report(req: GuidanceReportRequest) -> Dict[str, Any]:
    """
    Generates the integrated After-10th Personalized Guidance Report (Sections A-J),
    combining Stream Suitability (Engine 3), O*NET Career Recommendations (untouched Engine 1),
    and Multi-Route Pathway Mapping (Engine 4).
    """
    profile = parse_after10th_assessment(req.model_dump())
    if profile.state_code != "KA":
        raise HTTPException(
            status_code=404,
            detail=f"State '{profile.state_code}' pathways are not yet populated. Currently supported: 'KA' (Karnataka).",
        )

    report = default_guidance_report_generator.generate(
        assessment_input=profile,
        stream_limit=req.stream_limit,
        career_limit=req.career_limit,
        include_career_engine=req.include_career_engine,
    )
    evidence_meta = _build_evidence_meta(
        profile,
        no_suitable_pathway_found=bool(report.get("no_suitable_pathway_found")),
    )

    return {
        **report,
        "persistence_mode": "stateless",
        "evidence_coverage": evidence_meta,
        "is_provisional": evidence_meta["is_provisional"],
        "reliability_level": evidence_meta["reliability_level"],
        "provisional_reason": evidence_meta["provisional_reason"],
        "admission_disclaimer": ADMISSION_DISCLAIMER,
    }


@router.get("/career-routes/{career_identifier}")
def get_after10th_routes_for_career(
    career_identifier: str,
    state_code: Annotated[str, Query(min_length=2, max_length=5)] = "KA",
    max_routes: Annotated[int, Query(ge=1, le=20)] = 8,
) -> Dict[str, Any]:
    """
    Returns verified multi-step educational routes from 10th standard to a target O*NET career:
    10th -> PUC/Diploma/ITI/Vocational/Sports -> Further Education -> Degree/Qualification -> Career.
    """
    state_norm = state_code.strip().upper()
    if state_norm != "KA":
        raise HTTPException(
            status_code=404,
            detail=f"State '{state_norm}' routes are not yet populated. Currently supported: 'KA' (Karnataka).",
        )

    res = default_pathway_mapper.get_routes_for_career(
        career_identifier=career_identifier,
        state_code=state_norm,
        max_routes=max_routes,
    )
    if not res.get("found"):
        raise HTTPException(status_code=404, detail=res.get("message", "Career not found."))

    return {
        **res,
        "admission_disclaimer": ADMISSION_DISCLAIMER,
    }
