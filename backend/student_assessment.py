"""
student_assessment.py
Structured After-10th Student Assessment Intake, Validation & Normalization Engine.

Supports English-medium students who have completed Class 10 / SSLC (with Karnataka
board/medium defaults and multi-state expandability). Captures academic marks,
subject preferences, exploratory interests, 7 skill/strength areas, learning
preferences, and optional/unsure career aspirations.

CRITICAL DESIGN RULE:
- Never forces students to choose a career goal upfront.
- Strictly distinguishes explicit "unsure about career" (unknown aspiration) from
  missing/unanswered assessment sections. Missing evidence is tracked as missing
  and never treated as confirmed neutral evidence.
"""

from __future__ import annotations

from dataclasses import dataclass, field, asdict
from typing import Any, Dict, List, Optional, Literal


SUPPORTED_MEDIUMS_INITIAL = {"english"}
PLANNED_MEDIUMS = {"kannada"}

CANONICAL_10TH_SUBJECTS = [
    "mathematics",
    "science",
    "social studies",
    "english",
    "second language",
    "computer applications",
    "art",
    "physical education",
]

SUBJECT_ALIASES: Dict[str, str] = {
    "math": "mathematics",
    "maths": "mathematics",
    "mathematics": "mathematics",
    "general science": "science",
    "science": "science",
    "physics": "science",
    "chemistry": "science",
    "biology": "biology",
    "social": "social studies",
    "social science": "social studies",
    "social studies": "social studies",
    "history": "social studies",
    "geography": "social studies",
    "civics": "social studies",
    "economics": "economics",
    "english": "english",
    "kannada": "second language",
    "hindi": "second language",
    "sanskrit": "second language",
    "second language": "second language",
    "computer": "computer applications",
    "computer science": "computer applications",
    "computer applications": "computer applications",
    "coding": "coding",
    "it": "computer applications",
    "drawing": "art",
    "art": "art",
    "visual arts": "art",
    "sports": "physical education",
    "physical education": "physical education",
    "pe": "physical education",
}

CANONICAL_SKILL_DIMENSIONS = [
    "logical_thinking",
    "creativity",
    "communication",
    "problem_solving",
    "practical_ability",
    "leadership_teamwork",
    "technical_artistic",
]

WORK_ORIENTATION_VALUES = {
    "practical",
    "academic",
    "creative",
    "technical",
    "social",
    "business",
}


def _norm_str_list(items: Any) -> List[str]:
    if not items:
        return []
    if isinstance(items, str):
        items = [x.strip() for x in items.split(",") if x.strip()]
    out: List[str] = []
    seen = set()
    for x in items:
        s = str(x).strip()
        if s and s.lower() not in seen:
            seen.add(s.lower())
            out.append(s)
    return out


def normalize_subject_name(name: str) -> str:
    cleaned = str(name).strip().lower()
    return SUBJECT_ALIASES.get(cleaned, cleaned)


def normalize_subject_marks(raw_marks: Dict[str, Any] | None) -> Dict[str, float]:
    """Normalizes subject names and validates percentage marks into [0.0, 100.0]."""
    if not raw_marks or not isinstance(raw_marks, dict):
        return {}
    normalized: Dict[str, float] = {}
    for subj, val in raw_marks.items():
        if val is None or str(val).strip() == "":
            continue
        try:
            score = float(val)
        except (TypeError, ValueError):
            continue
        score = max(0.0, min(100.0, score))
        norm_subj = normalize_subject_name(subj)
        # Keep the highest if an alias collides or average? Preserve explicit specific key too
        if norm_subj in normalized:
            normalized[norm_subj] = round((normalized[norm_subj] + score) / 2.0, 2)
        else:
            normalized[norm_subj] = round(score, 2)
    return normalized


def _normalize_skill_ratings(raw_skills: Any) -> Dict[str, float]:
    """
    Normalizes skill ratings across canonical skill dimensions to [0.0, 1.0].
    Accepts floats in 0..1, 1..5 Likert scale, or 0..100 percentages, or list of strong skill names.
    """
    out: Dict[str, float] = {}
    if not raw_skills:
        return out

    if isinstance(raw_skills, list):
        for s in raw_skills:
            k = str(s).strip().lower().replace(" ", "_").replace("-", "_")
            if k:
                out[k] = 0.85
        return out

    if isinstance(raw_skills, dict):
        for k, v in raw_skills.items():
            key = str(k).strip().lower().replace(" ", "_").replace("-", "_")
            if v is None:
                continue
            if isinstance(v, str):
                v_l = v.strip().lower()
                level_map = {
                    "high": 0.90, "strong": 0.90, "advanced": 0.95,
                    "medium": 0.65, "moderate": 0.65, "good": 0.75,
                    "low": 0.30, "beginner": 0.40, "basic": 0.45,
                }
                if v_l in level_map:
                    out[key] = level_map[v_l]
                    continue
            try:
                num = float(v)
            except (TypeError, ValueError):
                continue
            if num <= 1.0:
                out[key] = round(max(0.0, num), 3)
            elif num <= 5.0:
                out[key] = round(max(0.0, min(1.0, num / 5.0)), 3)
            elif num <= 10.0:
                out[key] = round(max(0.0, min(1.0, num / 10.0)), 3)
            else:
                out[key] = round(max(0.0, min(1.0, num / 100.0)), 3)
    return out


@dataclass
class AssessmentEvidenceStatus:
    """Tracks which sections were explicitly provided vs missing."""
    has_academic_marks: bool
    has_subject_preferences: bool
    has_interests: bool
    has_skills_strengths: bool
    has_learning_preferences: bool
    aspirations_state: Literal["explicit_goals", "explicitly_unsure", "missing"]
    missing_sections: List[str] = field(default_factory=list)
    completeness_ratio: float = 0.0


@dataclass
class After10thAssessmentProfile:
    """Canonical normalized assessment representation for After-10th guidance."""
    state_code: str = "KA"
    board: str = "Karnataka SSLC (KSEAB)"
    medium_of_instruction: str = "English"
    medium_supported_currently: bool = True

    # Academic
    subject_marks: Dict[str, float] = field(default_factory=dict)
    aggregate_percentage: Optional[float] = None
    favourite_subjects: List[str] = field(default_factory=list)
    challenging_subjects: List[str] = field(default_factory=list)

    # Interests
    activities_enjoyed: List[str] = field(default_factory=list)
    topics_to_explore: List[str] = field(default_factory=list)
    problems_enjoyed: List[str] = field(default_factory=list)
    hobbies: List[str] = field(default_factory=list)

    # Skills & Strengths
    skill_ratings: Dict[str, float] = field(default_factory=dict)
    strength_tags: List[str] = field(default_factory=list)

    # Learning Preferences & Aspirations
    learning_preferences: List[str] = field(default_factory=list)
    curious_careers: List[str] = field(default_factory=list)
    work_activities_enjoyed: List[str] = field(default_factory=list)
    preferred_work_orientations: List[str] = field(default_factory=list)
    unsure_about_career: bool = False

    # Psychometrics
    riasec_scores: Dict[str, float] = field(default_factory=dict)
    riasec_source: str = "synthesized_from_assessment"

    # Evidence audit
    evidence_status: AssessmentEvidenceStatus = field(
        default_factory=lambda: AssessmentEvidenceStatus(
            has_academic_marks=False,
            has_subject_preferences=False,
            has_interests=False,
            has_skills_strengths=False,
            has_learning_preferences=False,
            aspirations_state="missing",
        )
    )

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


def synthesize_riasec_from_after10th(profile: After10thAssessmentProfile) -> Dict[str, float]:
    """
    Deterministically estimates 0-100 RIASEC affinity scores from a 10th grader's
    confirmed interests, skills, favourite subjects, and learning preferences when
    formal RIASEC test scores are not provided.
    """
    scores: Dict[str, float] = {"R": 25.0, "I": 25.0, "A": 25.0, "S": 25.0, "E": 25.0, "C": 25.0}

    text_blob = " ".join([
        " ".join(profile.favourite_subjects),
        " ".join(profile.activities_enjoyed),
        " ".join(profile.topics_to_explore),
        " ".join(profile.problems_enjoyed),
        " ".join(profile.hobbies),
        " ".join(profile.strength_tags),
        " ".join(profile.preferred_work_orientations),
        " ".join(profile.curious_careers),
        " ".join(profile.work_activities_enjoyed),
    ]).lower()

    # Skill rating boosts
    sr = profile.skill_ratings
    scores["I"] += 30.0 * max(sr.get("logical_thinking", 0.0), sr.get("problem_solving", 0.0))
    scores["A"] += 30.0 * max(sr.get("creativity", 0.0), sr.get("artistic_ability", 0.0))
    scores["R"] += 30.0 * max(sr.get("practical_ability", 0.0), sr.get("physical_athleticism", 0.0))
    scores["S"] += 30.0 * max(sr.get("communication", 0.0), sr.get("empathy", 0.0))
    scores["E"] += 30.0 * sr.get("leadership_teamwork", 0.0)
    scores["C"] += 22.0 * sr.get("logical_thinking", 0.0)

    # Keyword evidence boosts
    keyword_map = {
        "R": ["practical", "repair", "machine", "hardware", "robotics", "sports", "athletics", "cricket", "football", "workshop", "building", "electrical", "wiring", "vehicle", "outdoor", "fitness"],
        "I": ["math", "science", "physics", "chemistry", "biology", "coding", "computer", "programming", "experiment", "research", "medical", "puzzle", "algorithm", "data", "analytics"],
        "A": ["draw", "drawing", "sketch", "paint", "design", "art", "creative", "music", "writing", "media", "photography", "visual", "fashion", "ui", "ux", "animation", "story"],
        "S": ["help", "teaching", "psychology", "counsel", "social", "nurse", "nursing", "community", "care", "mentor", "patient", "people", "healthcare"],
        "E": ["business", "commerce", "lead", "leadership", "startup", "entrepreneur", "finance", "marketing", "manage", "debate", "organizing", "sales", "strategy"],
        "C": ["accounting", "accountancy", "economics", "statistics", "excel", "bookkeeping", "record", "numbers", "audit", "banking", "tax", "structured"],
    }

    for dim, kws in keyword_map.items():
        hits = sum(1 for kw in kws if kw in text_blob)
        scores[dim] += min(42.0, hits * 8.5)

    return {k: round(min(100.0, max(10.0, v)), 1) for k, v in scores.items()}


def parse_after10th_assessment(raw: Dict[str, Any]) -> After10thAssessmentProfile:
    """
    Parses raw API/UI assessment input into a validated After10thAssessmentProfile.
    Tracks missing evidence explicitly without synthesizing fake neutral values.
    """
    raw = raw or {}
    state_code = str(raw.get("state_code") or "KA").strip().upper()
    board = str(raw.get("board") or "Karnataka SSLC (KSEAB)").strip()
    medium = str(raw.get("medium_of_instruction") or raw.get("medium") or "English").strip()
    medium_supported = medium.lower() in SUPPORTED_MEDIUMS_INITIAL

    subject_marks = normalize_subject_marks(raw.get("subject_marks"))
    agg_val = raw.get("aggregate_percentage")
    aggregate_pct: Optional[float] = None
    if agg_val is not None and str(agg_val).strip() != "":
        try:
            aggregate_pct = round(max(0.0, min(100.0, float(agg_val))), 2)
        except (TypeError, ValueError):
            aggregate_pct = None
    elif subject_marks:
        aggregate_pct = round(sum(subject_marks.values()) / len(subject_marks), 2)

    fav_subjects = [normalize_subject_name(s) for s in _norm_str_list(raw.get("favourite_subjects"))]
    chall_subjects = [normalize_subject_name(s) for s in _norm_str_list(raw.get("challenging_subjects"))]

    interests_block = raw.get("interests")
    if isinstance(interests_block, dict):
        activities = _norm_str_list(interests_block.get("activities") or raw.get("activities"))
        topics = _norm_str_list(interests_block.get("topics") or raw.get("topics_to_explore"))
        problems = _norm_str_list(interests_block.get("problems") or raw.get("problems_enjoyed"))
        hobbies = _norm_str_list(interests_block.get("hobbies") or raw.get("hobbies"))
    else:
        activities = _norm_str_list(raw.get("activities"))
        topics = _norm_str_list(raw.get("topics_to_explore") or interests_block)
        problems = _norm_str_list(raw.get("problems_enjoyed"))
        hobbies = _norm_str_list(raw.get("hobbies"))

    skills_raw = raw.get("skills_and_strengths") or raw.get("skills") or {}
    skill_ratings = _normalize_skill_ratings(skills_raw)
    strength_tags = _norm_str_list(raw.get("strengths"))
    if isinstance(skills_raw, dict):
        strength_tags.extend(_norm_str_list(skills_raw.get("strengths") or skills_raw.get("tags")))
        # Also pull nested ratings if structured as {"ratings": {...}}
        if isinstance(skills_raw.get("ratings"), dict):
            skill_ratings.update(_normalize_skill_ratings(skills_raw.get("ratings")))
    elif isinstance(skills_raw, list):
        strength_tags.extend(_norm_str_list(skills_raw))
    strength_tags = list(dict.fromkeys(strength_tags))

    learning_prefs = _norm_str_list(raw.get("learning_preferences"))

    asp_block = raw.get("aspirations")
    if isinstance(asp_block, dict):
        curious_careers = _norm_str_list(asp_block.get("curious_careers") or raw.get("curious_careers"))
        work_acts = _norm_str_list(asp_block.get("work_activities") or raw.get("work_activities_enjoyed"))
        work_orients = _norm_str_list(asp_block.get("work_orientations") or raw.get("preferred_work_orientations"))
        unsure_flag = bool(asp_block.get("unsure_about_career") or raw.get("unsure_about_career", False))
    else:
        curious_careers = _norm_str_list(raw.get("curious_careers") or raw.get("career_aspirations"))
        work_acts = _norm_str_list(raw.get("work_activities_enjoyed"))
        work_orients = _norm_str_list(raw.get("preferred_work_orientations"))
        unsure_flag = bool(raw.get("unsure_about_career", False))

    work_orients = [w.lower() for w in work_orients]

    # Determine explicit evidence status (never treat missing sections as confirmed neutral)
    has_marks = bool(subject_marks or aggregate_pct is not None)
    has_subj_prefs = bool(fav_subjects or chall_subjects)
    has_interests = bool(activities or topics or problems or hobbies)
    has_skills = bool(skill_ratings or strength_tags)
    has_learning = bool(learning_prefs or work_orients)

    if curious_careers:
        asp_state: Literal["explicit_goals", "explicitly_unsure", "missing"] = "explicit_goals"
    elif unsure_flag:
        asp_state = "explicitly_unsure"
    else:
        asp_state = "missing"

    missing_sections: List[str] = []
    if not has_marks:
        missing_sections.append("subject_marks")
    if not has_subj_prefs:
        missing_sections.append("subject_preferences")
    if not has_interests:
        missing_sections.append("interests")
    if not has_skills:
        missing_sections.append("skills_and_strengths")
    if not has_learning:
        missing_sections.append("learning_preferences")
    if asp_state == "missing":
        missing_sections.append("career_aspirations_or_unsure_flag")

    present_count = 6 - len(missing_sections)
    completeness_ratio = round(present_count / 6.0, 2)

    profile = After10thAssessmentProfile(
        state_code=state_code,
        board=board,
        medium_of_instruction=medium,
        medium_supported_currently=medium_supported,
        subject_marks=subject_marks,
        aggregate_percentage=aggregate_pct,
        favourite_subjects=fav_subjects,
        challenging_subjects=chall_subjects,
        activities_enjoyed=activities,
        topics_to_explore=topics,
        problems_enjoyed=problems,
        hobbies=hobbies,
        skill_ratings=skill_ratings,
        strength_tags=strength_tags,
        learning_preferences=learning_prefs,
        curious_careers=curious_careers,
        work_activities_enjoyed=work_acts,
        preferred_work_orientations=work_orients,
        unsure_about_career=unsure_flag,
        evidence_status=AssessmentEvidenceStatus(
            has_academic_marks=has_marks,
            has_subject_preferences=has_subj_prefs,
            has_interests=has_interests,
            has_skills_strengths=has_skills,
            has_learning_preferences=has_learning,
            aspirations_state=asp_state,
            missing_sections=missing_sections,
            completeness_ratio=completeness_ratio,
        ),
    )

    explicit_riasec = raw.get("riasec_scores")
    if isinstance(explicit_riasec, dict) and any(k in explicit_riasec for k in ["R", "I", "A", "S", "E", "C"]):
        profile.riasec_scores = {
            d: float(explicit_riasec.get(d, 25.0)) for d in ["R", "I", "A", "S", "E", "C"]
        }
        profile.riasec_source = "explicit"
    else:
        profile.riasec_scores = synthesize_riasec_from_after10th(profile)
        profile.riasec_source = "synthesized_from_assessment"

    return profile


def to_career_matcher_payload(profile: After10thAssessmentProfile) -> Dict[str, Any]:
    """
    Converts an After10thAssessmentProfile into clean inputs for the existing
    O*NET hybrid_career_match(...) engine without changing matcher weights or logic.
    """
    combined_interests = list(dict.fromkeys(
        profile.topics_to_explore + profile.activities_enjoyed + profile.hobbies + profile.favourite_subjects
    ))
    combined_skills = list(dict.fromkeys(
        profile.strength_tags
        + [k.replace("_", " ") for k, v in profile.skill_ratings.items() if v >= 0.60]
    ))

    # Build rich free-text context (preserving neutral handling when unsure)
    parts = []
    if profile.favourite_subjects:
        parts.append(f"Favourite 10th subjects: {', '.join(profile.favourite_subjects)}")
    if profile.activities_enjoyed:
        parts.append(f"Enjoys activities: {', '.join(profile.activities_enjoyed)}")
    if profile.problems_enjoyed:
        parts.append(f"Enjoys solving: {', '.join(profile.problems_enjoyed)}")
    if profile.work_activities_enjoyed:
        parts.append(f"Preferred work activities: {', '.join(profile.work_activities_enjoyed)}")
    if profile.preferred_work_orientations:
        parts.append(f"Work orientation: {', '.join(profile.preferred_work_orientations)}")

    # Do NOT invent goals when unsure
    career_goals = profile.curious_careers if (profile.curious_careers and not profile.unsure_about_career) else None

    return {
        "riasec_scores": profile.riasec_scores,
        "interests": combined_interests,
        "resume_skills": combined_skills,
        "free_text": ". ".join(parts),
        "career_goals": career_goals,
        "know_me": {
            "subjects_enjoyed": profile.favourite_subjects,
            "flow": ", ".join(profile.activities_enjoyed[:3]) if profile.activities_enjoyed else "",
            "envy": ", ".join(profile.curious_careers[:2]) if profile.curious_careers else "",
        },
        "education_level": {
            "education_level": "sslc_10th",
            "degree": "10th / SSLC",
            "school_board": profile.board,
            "state_code": profile.state_code,
        },
    }


SUITABILITY_WEIGHTS_PCT: Dict[str, int] = {
    "interests": 30,
    "skills_and_strengths": 25,
    "subject_preferences": 20,
    "learning_preferences": 15,
    "career_aspirations_or_unsure_flag": 10,
}


def evaluate_evidence_coverage(
    profile: After10thAssessmentProfile,
    no_suitable_pathway_found: bool = False,
) -> Dict[str, Any]:
    """
    Single source of truth for assessment evidence completeness, missing-weight impact,
    and provisional reliability classification. Any missing assessment section (even at 83%
    completeness) causes recommendations to be flagged as provisional so partial profiles
    cannot be presented as fully reliable.
    """
    ev = profile.evidence_status
    warnings: List[str] = []
    if not ev.has_academic_marks:
        warnings.append("10th subject marks were not provided — academic readiness and mark eligibility cannot be confirmed.")
    if not ev.has_subject_preferences:
        warnings.append("Favourite/challenging subjects missing — subject alignment (20% weight) scored 0.")
    if not ev.has_interests:
        warnings.append("Interests/activities missing — interest alignment (30% weight) scored 0.")
    if not ev.has_skills_strengths:
        warnings.append("Skills & strengths missing — skill alignment (25% weight) scored 0.")
    if not ev.has_learning_preferences:
        warnings.append("Learning preferences missing — learning style alignment (15% weight) scored 0.")
    if ev.aspirations_state == "missing":
        warnings.append(
            "Career aspirations missing and 'unsure_about_career' not marked true — "
            "aspiration factor (10% weight) scored 0 rather than neutral."
        )
    if not profile.medium_supported_currently:
        warnings.append(
            f"Medium '{profile.medium_of_instruction}' is planned for future expansion; "
            "showing English-medium Karnataka pathways."
        )

    missing_suitability_weight_pct = sum(
        SUITABILITY_WEIGHTS_PCT.get(sec, 0) for sec in ev.missing_sections
    )
    has_missing_sections = len(ev.missing_sections) > 0 or ev.completeness_ratio < 1.0
    is_provisional = no_suitable_pathway_found or has_missing_sections

    if no_suitable_pathway_found or ev.completeness_ratio < 0.50:
        reliability_level = "insufficient"
    elif is_provisional:
        reliability_level = "provisional"
    else:
        reliability_level = "complete"

    provisional_reason: Optional[str] = None
    if no_suitable_pathway_found and not has_missing_sections:
        provisional_reason = "No educational pathway cleared the current suitability threshold."
    elif is_provisional:
        pct = int(round(ev.completeness_ratio * 100))
        reason_bits = [
            f"Assessment evidence completeness is {pct}% (missing: {', '.join(ev.missing_sections)})."
        ]
        if missing_suitability_weight_pct > 0:
            reason_bits.append(
                f"{missing_suitability_weight_pct}% of the stream suitability score is currently forced to 0 due to unsubmitted evidence."
            )
        if not ev.has_academic_marks:
            reason_bits.append("Academic readiness and formal cutoffs remain unverified without 10th marks.")
        reason_bits.append("Treat these recommendations as provisional until missing sections are completed.")
        provisional_reason = " ".join(reason_bits)

    return {
        "completeness_ratio": ev.completeness_ratio,
        "aspirations_state": ev.aspirations_state,
        "missing_sections": list(ev.missing_sections),
        "missing_suitability_weight_pct": missing_suitability_weight_pct,
        "warnings": warnings,
        "reliability_level": reliability_level,
        "is_provisional": is_provisional,
        "provisional_reason": provisional_reason,
    }
