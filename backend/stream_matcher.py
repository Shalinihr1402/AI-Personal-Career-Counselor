"""
stream_matcher.py
Engine 3: Explainable After-10th Stream Suitability, Academic Readiness & Eligibility Ranker.

Implements the approved suitability formula completely independently of Engine 1
(backend/matcher.py's 35/20/10/25/10 O*NET career score):

    S_suitability = 100 * (
        0.30 * M_interests
      + 0.25 * M_skills
      + 0.20 * M_fav_subjects
      + 0.15 * M_learning_style
      + 0.10 * M_aspirations
    )

Strict Design Rules:
- Uses neutral 0.50 for M_aspirations ONLY when unsure_about_career=True.
- Never treats missing assessment sections as confirmed neutral evidence.
- Separates Personal Suitability, Academic Readiness, and Formal Admission Eligibility.
- Low marks NEVER reduce Personal Suitability.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field, asdict
from typing import Any, Dict, List, Optional, Tuple

from education_pathway_engine import (
    EducationPathwayEngine,
    FormalEligibilityEvaluation,
    default_pathway_engine,
)
from student_assessment import (
    After10thAssessmentProfile,
    evaluate_evidence_coverage,
    normalize_subject_name,
)


# Semantic keyword expansion per canonical tag in karnataka_after_10th_pathways.json
INTEREST_SYNONYMS: Dict[str, List[str]] = {
    "coding_tech": ["coding", "programming", "software", "computer", "computers", "app", "web", "it", "tech", "algorithm", "game dev", "python", "java"],
    "data_numbers": ["data", "numbers", "statistics", "math", "mathematics", "analytics", "charts", "quantitative", "puzzles"],
    "engineering": ["engineering", "engineer", "machines", "build", "structures", "bridge", "circuits", "mechanical", "civil", "electrical"],
    "ai_ml": ["ai", "artificial intelligence", "machine learning", "robotics", "automation"],
    "cybersecurity": ["cyber", "security", "hacking", "network"],
    "hardware_robotics": ["hardware", "robotics", "microcontroller", "arduino", "sensor", "iot", "electronics", "embedded"],
    "electronics": ["electronics", "circuit", "chip", "pcb", "wiring", "electrical"],
    "healthcare": ["health", "healthcare", "medical", "hospital", "clinic", "patient", "nursing", "therapy", "nutrition", "care"],
    "medicine": ["medicine", "doctor", "mbbs", "dentist", "dental", "surgeon", "pharma", "pharmacy", "anatomy"],
    "science_research": ["science", "experiment", "research", "lab", "laboratory", "biology", "physics", "chemistry", "discovery"],
    "biotechnology": ["biotech", "biotechnology", "genetics", "microbiology", "life sciences", "bio"],
    "nutrition": ["nutrition", "diet", "food science", "home science", "wellness"],
    "business_finance": ["business", "commerce", "finance", "accounting", "accountancy", "money", "investing", "economics", "market", "company", "startup"],
    "entrepreneurship": ["entrepreneur", "startup", "founder", "business", "venture", "manage"],
    "analytics": ["analytics", "analysis", "statistics", "forecasting", "spreadsheet"],
    "banking": ["bank", "banking", "tax", "audit", "ca", "chartered accountant", "stock"],
    "administration": ["office", "administration", "management", "secretarial", "operations", "organizing"],
    "law_policy": ["law", "legal", "lawyer", "advocate", "constitution", "policy", "government", "civil services", "upsc", "ias", "politics"],
    "management": ["manage", "management", "leadership", "lead", "team", "project"],
    "social_sciences": ["history", "sociology", "political science", "civics", "society", "geography", "humanities", "culture"],
    "social_helping": ["help", "helping", "people", "community", "counseling", "counselling", "social work", "empathy", "mentor", "support"],
    "writing_media": ["writing", "journalism", "media", "story", "content", "communication", "debate", "speaking", "literature", "reading"],
    "teaching_education": ["teach", "teaching", "tutor", "explain", "education", "mentor"],
    "civil_services": ["upsc", "ias", "ips", "kpsc", "civil service", "public administration"],
    "environment_earth": ["geography", "environment", "climate", "earth", "nature", "urban planning", "gis"],
    "design_creativity": ["draw", "drawing", "sketch", "sketching", "paint", "painting", "art", "design", "creative", "creativity", "visual", "graphic", "ui", "ux", "illustration", "animation"],
    "design_tech": ["ui", "ux", "web design", "3d", "animation", "digital design", "cad"],
    "fashion_apparel": ["fashion", "apparel", "textile", "garment", "clothing", "tailoring", "dress"],
    "architecture_construction": ["architecture", "building", "interior", "drafting", "construction", "civil"],
    "psychology": ["psychology", "mind", "behavior", "behaviour", "human behavior", "counselor"],
    "mental_health": ["mental health", "counseling", "therapist", "wellbeing"],
    "practical_trades": ["practical", "hands-on", "hands on", "repair", "fix", "workshop", "tools", "wiring", "welding", "fitting", "machining", "craft"],
    "manufacturing": ["manufacturing", "factory", "cnc", "lathe", "production", "assembly"],
    "automotive": ["automobile", "automotive", "car", "bike", "vehicle", "engine", "ev", "electric vehicle"],
    "hands_on_repair": ["repair", "fixing", "troubleshooting", "maintenance", "mechanic", "technician"],
    "energy_power": ["power", "solar", "electrical", "grid", "motor"],
    "office_it": ["office", "computer operator", "data entry", "spreadsheet", "typing", "it support"],
    "sports_fitness": ["sport", "sports", "athletic", "athletics", "cricket", "football", "badminton", "hockey", "swimming", "running", "fitness", "gym", "tournament", "athlete"],
    "coaching": ["coach", "coaching", "training", "sports trainer", "physical education", "pe"],
    "team_leadership": ["captain", "team", "teamwork", "leadership", "lead"],
    "health_wellness": ["wellness", "fitness", "yoga", "stamina", "nutrition", "sports"],
}

SKILL_TAG_SYNONYMS: Dict[str, List[str]] = {
    "logical_thinking": ["logical_thinking", "logic", "analytical", "math", "reasoning", "quantitative_reasoning"],
    "problem_solving": ["problem_solving", "debugging", "troubleshooting", "analytical_reasoning", "scientific_inquiry"],
    "creativity": ["creativity", "creative", "design", "artistic", "imagination", "writing_analysis"],
    "communication": ["communication", "speaking", "writing", "presentation", "critical_reading", "empathy"],
    "practical_ability": ["practical_ability", "hands_on", "workshop", "building", "repair", "craft"],
    "leadership_teamwork": ["leadership_teamwork", "leadership", "teamwork", "organizing", "managing"],
    "technical_ability": ["technical_ability", "technical_artistic", "coding", "computer", "electronics", "technical"],
    "artistic_ability": ["technical_artistic", "creativity", "drawing", "sketching", "artistic"],
    "physical_athleticism": ["physical_athleticism", "sports", "athletic", "fitness", "practical_ability"],
    "scientific_inquiry": ["problem_solving", "logical_thinking", "science", "experiment", "research"],
    "quantitative_reasoning": ["logical_thinking", "problem_solving", "math", "statistics"],
    "writing_analysis": ["communication", "creativity", "writing", "reading"],
    "critical_reading": ["communication", "reading", "analysis"],
    "empathy": ["communication", "helping", "listening", "counseling"],
}


def _tokens(text: str) -> set[str]:
    return set(re.findall(r"[a-z0-9]+", text.lower()))


def _classify_match_category(suitability_score: float) -> str:
    if suitability_score >= 72.0:
        return "Strong Fit"
    if suitability_score >= 55.0:
        return "Good Alternative Fit"
    return "Exploratory Fit"


@dataclass
class StreamSuitabilityBreakdown:
    m_interests: float
    m_skills: float
    m_fav_subjects: float
    m_learning_style: float
    m_aspirations: float
    aspirations_mode: str  # 'matched' | 'neutral_unsure' | 'missing_zero'


@dataclass
class AcademicReadinessEvaluation:
    score: Optional[float]          # 0-100 or None if marks were not provided
    band: str                       # 'High Readiness' | 'Moderate Readiness' | 'Developing Readiness (Support Recommended)' | 'Unassessed (Marks Not Provided)'
    supporting_subjects: List[str] = field(default_factory=list)
    attention_subjects: List[str] = field(default_factory=list)
    note: str = ""


@dataclass
class StreamRecommendation:
    pathway_id: str
    parent_pathway_id: str
    pathway_name: str
    category: str
    code: str
    suitability_score: float
    match_category: str
    breakdown: StreamSuitabilityBreakdown
    academic_readiness: AcademicReadinessEvaluation
    formal_eligibility: FormalEligibilityEvaluation
    why_it_matches: str
    matched_interests: List[str] = field(default_factory=list)
    matched_strengths: List[str] = field(default_factory=list)
    matched_favourite_subjects: List[str] = field(default_factory=list)
    supporting_skills: List[str] = field(default_factory=list)
    subjects_to_study: List[str] = field(default_factory=list)
    duration: str = ""
    institutional_availability: str = ""
    availability_note: str = ""
    future_education_options: List[Dict[str, Any]] = field(default_factory=list)
    career_directions: List[str] = field(default_factory=list)
    missing_evidence_warnings: List[str] = field(default_factory=list)
    verification_status: str = ""
    official_source_url: str = ""

    def to_dict(self) -> Dict[str, Any]:
        d = asdict(self)
        return d


class StreamMatcher:
    """
    Evaluates and ranks post-10th educational streams/combinations using the
    approved 5-factor suitability formula while keeping Academic Readiness and
    Formal Admission Eligibility completely separate.
    """

    def __init__(self, pathway_engine: Optional[EducationPathwayEngine] = None):
        self.engine = pathway_engine or default_pathway_engine

    def _score_interests(
        self,
        comb: Dict[str, Any],
        profile: After10thAssessmentProfile,
    ) -> Tuple[float, List[str]]:
        if not profile.evidence_status.has_interests:
            return 0.0, []

        student_items = (
            profile.activities_enjoyed
            + profile.topics_to_explore
            + profile.problems_enjoyed
            + profile.hobbies
        )
        student_blob = " ".join(student_items).lower()
        student_toks = _tokens(student_blob)

        apt = comb.get("learning_and_aptitude_profile", {})
        tags = apt.get("interest_tags", [])
        if not tags:
            return 0.0, []

        matched_labels: List[str] = []
        hit_weight = 0.0

        for idx, tag in enumerate(tags):
            syns = INTEREST_SYNONYMS.get(tag, [tag.replace("_", " ")])
            matched = False
            for syn in syns:
                syn_l = syn.lower()
                if " " in syn_l:
                    if syn_l in student_blob:
                        matched = True
                        break
                elif syn_l in student_toks or any(syn_l in it.lower() for it in student_items):
                    matched = True
                    break
            if matched:
                # Primary tags earlier in the list carry slightly higher signal
                hit_weight += 1.0 if idx < 2 else 0.75
                matched_labels.append(tag.replace("_", " ").title())

        if not matched_labels:
            return 0.10, []

        # Matching 2+ core domain tags yields strong interest alignment
        score = min(1.0, 0.35 + 0.30 * hit_weight)
        return round(score, 4), matched_labels

    def _score_skills(
        self,
        comb: Dict[str, Any],
        profile: After10thAssessmentProfile,
    ) -> Tuple[float, List[str]]:
        if not profile.evidence_status.has_skills_strengths:
            return 0.0, []

        apt = comb.get("learning_and_aptitude_profile", {})
        req_skills = apt.get("skill_tags", [])
        if not req_skills:
            return 0.0, []

        sr = profile.skill_ratings
        strength_blob = " ".join(profile.strength_tags).lower()

        total_match = 0.0
        matched_names: List[str] = []

        for sk in req_skills:
            mapped_keys = SKILL_TAG_SYNONYMS.get(sk, [sk])
            best_val = 0.0
            for mk in mapped_keys:
                if mk in sr:
                    best_val = max(best_val, float(sr[mk]))
                elif mk.replace("_", " ") in strength_blob:
                    best_val = max(best_val, 0.85)
            # Also check if technical_artistic should distinguish technical vs artistic
            if sk == "technical_ability" and "technical_artistic" in sr and "technical" not in strength_blob:
                # Only use technical_artistic generously if technical interests/activities are present
                if any(w in " ".join(profile.activities_enjoyed + profile.topics_to_explore).lower() for w in ["coding", "computer", "machine", "circuit", "repair", "robot", "tech"]):
                    best_val = max(best_val, float(sr["technical_artistic"]))
            elif sk in ("artistic_ability", "creativity") and "technical_artistic" in sr:
                if any(w in " ".join(profile.activities_enjoyed + profile.topics_to_explore).lower() for w in ["draw", "art", "design", "sketch", "paint", "creative", "fashion"]):
                    best_val = max(best_val, float(sr["technical_artistic"]))

            if best_val > 0.0:
                total_match += best_val
                if best_val >= 0.55:
                    matched_names.append(sk.replace("_", " ").title())

        raw = total_match / max(1.0, len(req_skills) * 0.78)
        return round(min(1.0, raw), 4), matched_names

    def _score_favourite_subjects(
        self,
        comb: Dict[str, Any],
        profile: After10thAssessmentProfile,
    ) -> Tuple[float, List[str]]:
        if not profile.evidence_status.has_subject_preferences:
            return 0.0, []

        apt = comb.get("learning_and_aptitude_profile", {})
        target_subjs = [normalize_subject_name(s) for s in apt.get("favourite_subjects_match", [])]
        if not target_subjs:
            return 0.0, []

        favs = set(profile.favourite_subjects)
        challenging = set(profile.challenging_subjects)

        matched_favs: List[str] = []
        score_acc = 0.0

        for ts in target_subjs:
            if ts in favs or any(ts in f or f in ts for f in favs):
                score_acc += 1.0
                matched_favs.append(ts.title())

        # Gentle preference check if core mandatory 10th subject is marked challenging
        req_subjs = [
            normalize_subject_name(s)
            for s in comb.get("eligibility_requirements", {}).get("required_10th_subjects", [])
        ]
        challenge_friction = 0.0
        for rs in req_subjs:
            if rs in challenging:
                challenge_friction += 0.15

        if matched_favs:
            base = min(1.0, 0.35 + (score_acc / max(1.0, len(target_subjs) * 0.55)) * 0.65)
        elif profile.favourite_subjects:
            base = 0.20
        else:
            # Only challenging subjects entered, no favourites
            base = 0.25

        final = max(0.05, min(1.0, base - challenge_friction))
        return round(final, 4), matched_favs

    def _score_learning_style(
        self,
        comb: Dict[str, Any],
        profile: After10thAssessmentProfile,
    ) -> float:
        if not profile.evidence_status.has_learning_preferences:
            return 0.0

        apt = comb.get("learning_and_aptitude_profile", {})
        comb_orients = {w.lower() for w in apt.get("work_orientations", [])}
        student_orients = {w.lower() for w in profile.preferred_work_orientations}
        pref_blob = " ".join(profile.learning_preferences).lower()

        # Infer orientation keywords from learning_preferences strings too
        if any(w in pref_blob for w in ["hands-on", "practical", "workshop", "lab", "building", "field"]):
            student_orients.add("practical")
        if any(w in pref_blob for w in ["theory", "book", "academic", "exam", "research", "reading"]):
            student_orients.add("academic")
        if any(w in pref_blob for w in ["creative", "visual", "sketch", "studio", "design"]):
            student_orients.add("creative")
        if any(w in pref_blob for w in ["tech", "computer", "coding", "digital"]):
            student_orients.add("technical")
        if any(w in pref_blob for w in ["group", "people", "team", "discussion", "helping"]):
            student_orients.add("social")
        if any(w in pref_blob for w in ["business", "finance", "commerce", "case study"]):
            student_orients.add("business")

        if not student_orients or not comb_orients:
            return 0.25

        overlap = len(student_orients.intersection(comb_orients))
        if overlap >= 2:
            return 1.0
        if overlap == 1:
            return 0.72
        return 0.20

    def _score_aspirations(
        self,
        comb: Dict[str, Any],
        profile: After10thAssessmentProfile,
    ) -> Tuple[float, str]:
        asp_state = profile.evidence_status.aspirations_state
        if asp_state == "explicitly_unsure":
            # Explicit rule: neutral 0.50 ONLY when student explicitly indicates unsure
            return 0.50, "neutral_unsure"
        if asp_state == "missing":
            # Never treat missing evidence as confirmed neutral
            return 0.0, "missing_zero"

        # Explicit career aspirations exist
        asp_blob = " ".join(profile.curious_careers + profile.work_activities_enjoyed).lower()
        asp_toks = _tokens(asp_blob)

        apt = comb.get("learning_and_aptitude_profile", {})
        tags = apt.get("interest_tags", [])
        families = " ".join(comb.get("related_future_career_families", [])).lower()
        name_desc = f"{comb.get('course_or_stream_name', '')} {' '.join(comb.get('subjects_or_specialization', []))}".lower()

        hits = 0
        for tag in tags:
            for syn in INTEREST_SYNONYMS.get(tag, [tag.replace("_", " ")]):
                if syn.lower() in asp_blob:
                    hits += 1
                    break

        fam_toks = _tokens(families) - {"and", "all", "services", "general"}
        if asp_toks.intersection(fam_toks) or asp_toks.intersection(_tokens(name_desc)):
            hits += 1

        if hits >= 2:
            return 1.0, "matched"
        if hits == 1:
            return 0.75, "matched"
        return 0.20, "matched"

    def evaluate_academic_readiness(
        self,
        comb: Dict[str, Any],
        profile: After10thAssessmentProfile,
    ) -> AcademicReadinessEvaluation:
        """
        Evaluates academic readiness purely from 10th marks and subject comfort.
        Completely isolated from Personal Suitability.
        """
        if not profile.subject_marks and profile.aggregate_percentage is None:
            return AcademicReadinessEvaluation(
                score=None,
                band="Unassessed (Marks Not Provided)",
                note="Provide subject-wise 10th marks to evaluate academic readiness for this pathway.",
            )

        req_subjs = [
            normalize_subject_name(s)
            for s in comb.get("eligibility_requirements", {}).get("required_10th_subjects", [])
        ]
        fav_match_subjs = [
            normalize_subject_name(s)
            for s in comb.get("learning_and_aptitude_profile", {}).get("favourite_subjects_match", [])
        ]
        relevant = list(dict.fromkeys(req_subjs + fav_match_subjs))

        marks_used: List[float] = []
        supporting: List[str] = []
        attention: List[str] = []

        for subj in relevant:
            if subj in profile.subject_marks:
                m = profile.subject_marks[subj]
                marks_used.append(m)
                if m >= 65.0:
                    supporting.append(f"{subj.title()} ({m}%)")
                elif m < 50.0:
                    attention.append(f"{subj.title()} ({m}%)")

        if marks_used:
            avg_rel = sum(marks_used) / len(marks_used)
        elif profile.aggregate_percentage is not None:
            avg_rel = profile.aggregate_percentage
        else:
            avg_rel = 50.0

        for cs in profile.challenging_subjects:
            if cs in relevant and not any(cs.title() in a for a in attention):
                attention.append(f"{cs.title()} (marked challenging)")

        score = round(avg_rel, 2)
        if score >= 75.0:
            band = "High Readiness"
            note = "Strong 10th performance in subjects relevant to this pathway."
        elif score >= 55.0:
            band = "Moderate Readiness"
            note = "Solid foundation; consistent regular study will support the transition."
        else:
            band = "Developing Readiness (Support Recommended)"
            note = (
                "Lower 10th marks do not negate your interest or personal fit. "
                "Consider bridge fundamentals or hands-on Polytechnic/ITI/Vocational alternatives alongside."
            )

        return AcademicReadinessEvaluation(
            score=score,
            band=band,
            supporting_subjects=supporting,
            attention_subjects=attention,
            note=note,
        )

    def recommend_streams(
        self,
        profile: After10thAssessmentProfile,
        limit: int = 8,
        min_suitability_threshold: float = 0.0,
    ) -> Dict[str, Any]:
        """
        Scores and ranks all combinations in the verified state catalogue.
        Returns ranked pathways plus explicit completeness & fallback status when
        assessment evidence is missing or no pathway clears threshold.
        """
        combinations = self.engine.list_combinations(state_code=profile.state_code)
        if not combinations:
            return {
                "state_code": profile.state_code,
                "has_sufficient_evidence": False,
                "no_suitable_pathway_found": True,
                "message": f"No verified educational pathways found for state '{profile.state_code}'.",
                "recommendations": [],
            }

        ev = profile.evidence_status
        evidence_meta = evaluate_evidence_coverage(profile)
        missing_warnings = evidence_meta["warnings"]

        # If virtually zero evidence exists, signal clearly rather than fabricating rankings
        if ev.completeness_ratio == 0.0:
            zero_meta = evaluate_evidence_coverage(profile, no_suitable_pathway_found=True)
            return {
                "state_code": profile.state_code,
                "has_sufficient_evidence": False,
                "no_suitable_pathway_found": True,
                "is_provisional": True,
                "reliability_level": zero_meta["reliability_level"],
                "completeness_ratio": zero_meta["completeness_ratio"],
                "missing_suitability_weight_pct": zero_meta["missing_suitability_weight_pct"],
                "provisional_reason": zero_meta["provisional_reason"],
                "message": "Insufficient assessment data to recommend educational streams. Complete interests, skills, or subject preferences.",
                "missing_evidence_warnings": missing_warnings,
                "recommendations": [],
            }

        scored: List[StreamRecommendation] = []
        for comb in combinations:
            m_int, matched_ints = self._score_interests(comb, profile)
            m_sk, matched_sks = self._score_skills(comb, profile)
            m_fav, matched_favs = self._score_favourite_subjects(comb, profile)
            m_learn = self._score_learning_style(comb, profile)
            m_asp, asp_mode = self._score_aspirations(comb, profile)

            # Approved Formula
            s_suitability = round(
                100.0 * (
                    0.30 * m_int
                    + 0.25 * m_sk
                    + 0.20 * m_fav
                    + 0.15 * m_learn
                    + 0.10 * m_asp
                ),
                2,
            )

            if s_suitability < min_suitability_threshold:
                continue

            match_cat = _classify_match_category(s_suitability)
            readiness = self.evaluate_academic_readiness(comb, profile)
            elig = self.engine.check_formal_eligibility(comb["pathway_id"], profile)
            next_opts = self.engine.get_next_qualifications(comb["pathway_id"])

            # Build grounded human-readable explanation
            reason_parts = []
            if matched_ints:
                reason_parts.append(f"matches your interest in {', '.join(matched_ints[:3])}")
            if matched_sks:
                reason_parts.append(f"aligns with your strengths in {', '.join(matched_sks[:3])}")
            if matched_favs:
                reason_parts.append(f"builds on favourite subjects ({', '.join(matched_favs[:2])})")
            if asp_mode == "neutral_unsure":
                reason_parts.append("keeps diverse post-10th routes open while your career goal is open")

            why_text = (
                f"{comb['course_or_stream_name']} " + "; ".join(reason_parts) + "."
                if reason_parts
                else f"Exploratory option in {comb.get('category', '').replace('_', ' ').title()}."
            )

            req_block = comb.get("eligibility_requirements", {})
            scored.append(
                StreamRecommendation(
                    pathway_id=comb["pathway_id"],
                    parent_pathway_id=comb["parent_pathway_id"],
                    pathway_name=comb["course_or_stream_name"],
                    category=comb["category"],
                    code=comb["code"],
                    suitability_score=s_suitability,
                    match_category=match_cat,
                    breakdown=StreamSuitabilityBreakdown(
                        m_interests=m_int,
                        m_skills=m_sk,
                        m_fav_subjects=m_fav,
                        m_learning_style=m_learn,
                        m_aspirations=m_asp,
                        aspirations_mode=asp_mode,
                    ),
                    academic_readiness=readiness,
                    formal_eligibility=elig,
                    why_it_matches=why_text,
                    matched_interests=matched_ints,
                    matched_strengths=matched_sks,
                    matched_favourite_subjects=matched_favs,
                    supporting_skills=[s.replace("_", " ").title() for s in comb.get("learning_and_aptitude_profile", {}).get("skill_tags", [])],
                    subjects_to_study=comb.get("subjects_or_specialization", []),
                    duration=comb.get("duration", ""),
                    institutional_availability=req_block.get("institutional_availability", "varies_by_institution"),
                    availability_note=req_block.get("availability_note", ""),
                    future_education_options=next_opts,
                    career_directions=comb.get("related_future_career_families", []),
                    missing_evidence_warnings=missing_warnings,
                    verification_status=comb.get("verification_status", ""),
                    official_source_url=comb.get("official_source_url", ""),
                )
            )

        scored.sort(key=lambda r: (r.suitability_score, 1 if r.formal_eligibility.formal_eligibility_status == "eligible_now" else 0), reverse=True)

        top_recs = scored[:limit]
        no_match = len(top_recs) == 0
        final_meta = evaluate_evidence_coverage(profile, no_suitable_pathway_found=no_match)

        return {
            "state_code": profile.state_code,
            "has_sufficient_evidence": not no_match,
            "no_suitable_pathway_found": no_match,
            "is_provisional": final_meta["is_provisional"],
            "reliability_level": final_meta["reliability_level"],
            "completeness_ratio": final_meta["completeness_ratio"],
            "missing_suitability_weight_pct": final_meta["missing_suitability_weight_pct"],
            "provisional_reason": final_meta["provisional_reason"],
            "message": (
                "No pathways exceeded the minimum suitability threshold."
                if no_match
                else f"Ranked {len(top_recs)} suitable educational pathways after 10th."
            ),
            "missing_evidence_warnings": missing_warnings,
            "recommendations": [r.to_dict() for r in top_recs],
        }


default_stream_matcher = StreamMatcher()
