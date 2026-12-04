"""
education_pathway_engine.py
Engine 2: State-Expandable After-10th Education Pathway Catalogue & Eligibility Engine.

Loads verified structured education pathways (starting with Karnataka:
PUC Science/Commerce/Arts combinations, Polytechnic Diplomas, ITI trades,
Vocational/NSQF programs, and Sports Education tracks) from JSON without
duplicating O*NET career records or inventing admission requirements.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field, asdict
from pathlib import Path
from typing import Any, Dict, List, Optional

from student_assessment import After10thAssessmentProfile, normalize_subject_name


DEFAULT_CATALOGUE_PATH = Path(__file__).resolve().parent / "data" / "karnataka_after_10th_pathways.json"


@dataclass
class FormalEligibilityEvaluation:
    """
    Strictly represents formal admission eligibility for an after-10th pathway.
    Kept completely separate from personal suitability and academic readiness.
    """
    pathway_id: str
    formal_eligibility_status: str   # 'eligible_now' | 'conditionally_eligible' | 'requirements_to_verify' | 'not_eligible'
    summary_reason: str
    requirements_met: List[str] = field(default_factory=list)
    missing_requirements: List[str] = field(default_factory=list)
    institutional_availability: str = "varies_by_institution"
    availability_note: str = ""
    verification_status: str = "partially_verified_institution_varies"
    unverified_items: List[str] = field(default_factory=list)
    official_source_url: str = ""
    applicable_academic_year: str = ""

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


class EducationPathwayEngine:
    """
    Retrieves verified post-10th educational pathways, combinations, requirements,
    durations, further-study options, and transitions from structured state catalogues.
    """

    def __init__(self, dataset_path: Path | str | None = None):
        self.dataset_path = Path(dataset_path) if dataset_path else DEFAULT_CATALOGUE_PATH
        self._data: Dict[str, Any] = {}
        self._pathways_by_id: Dict[str, Dict[str, Any]] = {}
        self._combinations_by_id: Dict[str, Dict[str, Any]] = {}
        self._degrees_by_id: Dict[str, Dict[str, Any]] = {}
        self._quals_by_id: Dict[str, Dict[str, Any]] = {}
        self._transitions: List[Dict[str, Any]] = []
        self._load()

    def _load(self) -> None:
        if not self.dataset_path.exists():
            raise FileNotFoundError(f"Education pathway dataset not found: {self.dataset_path}")

        with open(self.dataset_path, "r", encoding="utf-8") as f:
            self._data = json.load(f)

        self._pathways_by_id = {
            p["pathway_id"]: p for p in self._data.get("pathways", []) if p.get("pathway_id")
        }
        self._combinations_by_id = {
            c["pathway_id"]: c for c in self._data.get("combinations_and_courses", []) if c.get("pathway_id")
        }
        self._degrees_by_id = {
            d["id"]: d for d in self._data.get("degree_programs", []) if d.get("id")
        }
        self._quals_by_id = {
            q["id"]: q for q in self._data.get("professional_qualifications", []) if q.get("id")
        }
        self._transitions = list(self._data.get("education_transitions", []))

    @property
    def metadata(self) -> Dict[str, Any]:
        return {
            "schema_version": self._data.get("schema_version"),
            "state_code": self._data.get("state_code"),
            "state_name": self._data.get("state_name"),
            "mediums_supported_initially": self._data.get("mediums_supported_initially", []),
            "planned_mediums": self._data.get("planned_mediums", []),
            "last_verified_date": self._data.get("last_verified_date"),
            "applicable_academic_year": self._data.get("applicable_academic_year"),
            "disclaimer": self._data.get("disclaimer"),
            "official_sources": self._data.get("official_sources", []),
        }

    def list_pathways(
        self,
        state_code: Optional[str] = "KA",
        category_code: Optional[str] = None,
    ) -> List[Dict[str, Any]]:
        results = []
        for p in self._data.get("pathways", []):
            if state_code and p.get("state_code", "").upper() != state_code.upper():
                continue
            if category_code and p.get("category_code") != category_code:
                continue
            results.append(p)
        return results

    def list_combinations(
        self,
        state_code: Optional[str] = "KA",
        category: Optional[str] = None,
        parent_pathway_id: Optional[str] = None,
    ) -> List[Dict[str, Any]]:
        results = []
        for c in self._data.get("combinations_and_courses", []):
            if state_code and c.get("state_code", "").upper() != state_code.upper():
                continue
            if category and c.get("category") != category:
                continue
            if parent_pathway_id and c.get("parent_pathway_id") != parent_pathway_id:
                continue
            results.append(c)
        return results

    def get_pathway(self, pathway_id: str) -> Optional[Dict[str, Any]]:
        return self._pathways_by_id.get(pathway_id)

    def get_combination(self, combination_id: str) -> Optional[Dict[str, Any]]:
        return self._combinations_by_id.get(combination_id)

    def get_degree_program(self, degree_id: str) -> Optional[Dict[str, Any]]:
        return self._degrees_by_id.get(degree_id)

    def get_professional_qualification(self, qual_id: str) -> Optional[Dict[str, Any]]:
        return self._quals_by_id.get(qual_id)

    def get_next_qualifications(self, combination_id: str) -> List[Dict[str, Any]]:
        """Resolves verified next degrees, diplomas, or qualifications for a combination."""
        comb = self.get_combination(combination_id)
        if not comb:
            return []
        out: List[Dict[str, Any]] = []
        for target_id in comb.get("possible_next_qualifications", []):
            if target_id in self._degrees_by_id:
                item = dict(self._degrees_by_id[target_id])
                item["entity_kind"] = "degree_program"
                out.append(item)
            elif target_id in self._quals_by_id:
                item = dict(self._quals_by_id[target_id])
                item["entity_kind"] = "professional_qualification"
                out.append(item)
            elif target_id in self._combinations_by_id:
                c_ref = self._combinations_by_id[target_id]
                out.append({
                    "id": c_ref["pathway_id"],
                    "program_name": c_ref["course_or_stream_name"],
                    "duration_years": c_ref["duration"],
                    "entity_kind": "education_pathway",
                    "official_source_url": c_ref.get("official_source_url"),
                })
        return out

    def get_transitions_from(self, entity_id: str) -> List[Dict[str, Any]]:
        return [t for t in self._transitions if t.get("from_entity_id") == entity_id]

    def get_transitions_to(self, entity_id: str) -> List[Dict[str, Any]]:
        return [t for t in self._transitions if t.get("to_entity_id") == entity_id]

    def get_requirements_summary(self, combination_id: str) -> Optional[Dict[str, Any]]:
        comb = self.get_combination(combination_id)
        if not comb:
            return None
        req = comb.get("eligibility_requirements", {})
        return {
            "pathway_id": combination_id,
            "course_or_stream_name": comb.get("course_or_stream_name"),
            "duration": comb.get("duration"),
            "entry_qualification": comb.get("entry_qualification"),
            "minimum_qualification": req.get("minimum_qualification"),
            "required_10th_subjects": req.get("required_10th_subjects", []),
            "minimum_marks_percent": req.get("minimum_marks_percent"),
            "marks_rule_note": req.get("marks_rule_note"),
            "age_requirement": req.get("age_requirement"),
            "selection_mode": req.get("selection_mode"),
            "institutional_availability": req.get("institutional_availability"),
            "availability_note": req.get("availability_note"),
            "unverified_items": req.get("unverified_items", []),
            "verification_status": comb.get("verification_status"),
            "official_source_url": comb.get("official_source_url"),
            "verification_date": comb.get("verification_date"),
            "applicable_academic_year": comb.get("applicable_academic_year"),
        }

    def check_formal_eligibility(
        self,
        combination_id: str,
        profile: After10thAssessmentProfile,
    ) -> FormalEligibilityEvaluation:
        """
        Deterministically evaluates formal admission eligibility strictly from
        verified pathway rules in the catalogue. Never invents cutoffs or rules.
        """
        comb = self.get_combination(combination_id)
        if not comb:
            return FormalEligibilityEvaluation(
                pathway_id=combination_id,
                formal_eligibility_status="requirements_to_verify",
                summary_reason="Pathway record not found in verified catalogue.",
                verification_status="needs_verification",
            )

        req = comb.get("eligibility_requirements", {})
        min_pct = req.get("minimum_marks_percent")
        req_subjects = [normalize_subject_name(s) for s in req.get("required_10th_subjects", [])]
        selection_mode = req.get("selection_mode", "institution_specific")
        availability = req.get("institutional_availability", "varies_by_institution")
        availability_note = req.get("availability_note", "")
        unverified_items = list(req.get("unverified_items", []))
        ver_status = comb.get("verification_status", "partially_verified_institution_varies")
        source_url = comb.get("official_source_url", "")
        app_year = comb.get("applicable_academic_year", "")

        reqs_met: List[str] = []
        missing_reqs: List[str] = []

        # 1. Check aggregate percentage where a formal verified minimum exists (e.g. DTE Diploma 35%)
        agg = profile.aggregate_percentage
        if min_pct is not None:
            if agg is None:
                missing_reqs.append(
                    f"10th aggregate marks needed to verify minimum {min_pct}% requirement"
                )
            elif agg < float(min_pct):
                missing_reqs.append(
                    f"Reported aggregate {agg}% is below verified minimum {min_pct}% ({req.get('minimum_qualification')})"
                )
                return FormalEligibilityEvaluation(
                    pathway_id=combination_id,
                    formal_eligibility_status="not_eligible",
                    summary_reason=(
                        f"Does not meet the verified minimum {min_pct}% SSLC aggregate required by "
                        f"{comb.get('course_or_stream_name')}."
                    ),
                    requirements_met=reqs_met,
                    missing_requirements=missing_reqs,
                    institutional_availability=availability,
                    availability_note=availability_note,
                    verification_status=ver_status,
                    unverified_items=unverified_items,
                    official_source_url=source_url,
                    applicable_academic_year=app_year,
                )
            else:
                reqs_met.append(f"Meets verified minimum {min_pct}% aggregate (Student: {agg}%)")

        # 2. Check required 10th subjects (e.g. Science & Math for Polytechnic / ITI Electrician)
        # Note: if subject_marks is empty, we cannot verify whether those subjects were studied/passed
        if req_subjects:
            if not profile.subject_marks:
                missing_reqs.append(
                    f"Verify 10th pass in required subjects: {', '.join(s.title() for s in req_subjects)}"
                )
            else:
                # Check if student recorded marks for those subjects or passed them (>= 35 generally)
                for r_sub in req_subjects:
                    if r_sub in profile.subject_marks:
                        mark = profile.subject_marks[r_sub]
                        if mark < 35.0:
                            missing_reqs.append(
                                f"Score in {r_sub.title()} ({mark}%) may be below board pass threshold"
                            )
                        else:
                            reqs_met.append(f"Studied & scored {mark}% in {r_sub.title()}")
                    else:
                        # Might simply not have entered every individual subject mark
                        missing_reqs.append(f"Confirm 10th pass in {r_sub.title()}")

        # 3. Medium & verification warnings
        if not profile.medium_supported_currently:
            unverified_items.append(
                f"Medium '{profile.medium_of_instruction}' support not yet fully mapped (English-medium verified initially)."
            )

        # 4. Determine formal eligibility status cleanly without overpromising
        if missing_reqs and any("below board pass threshold" in m for m in missing_reqs):
            status = "not_eligible"
            reason = "One or more mandatory 10th subject scores appear below board passing requirements."
        elif selection_mode == "selection_trials_and_merit":
            status = "conditionally_eligible"
            reason = (
                "Academic SSLC pass makes you eligible to apply, subject to clearing DYES/SAI "
                "physical & sports selection trials and age norms."
            )
        elif selection_mode == "institution_specific" or ver_status != "verified_official":
            status = "requirements_to_verify"
            reason = (
                "SSLC pass provides baseline entry, but institutional availability, specific subject pairings, "
                "or credit-transfer rules must be verified directly with the admitting institution."
            )
        elif missing_reqs:
            status = "requirements_to_verify"
            reason = "Submit/verify missing 10th marks or subject details to confirm formal eligibility."
        elif selection_mode == "board_pass_institutional_merit":
            # PUC allows board-pass students legally, though premier colleges set merit cutoffs
            status = "eligible_now" if (agg is None or agg >= 50.0) else "conditionally_eligible"
            reason = (
                f"Meets DPUE/KSEAB board-pass entry criteria ({req.get('marks_rule_note')})"
            )
            if availability != "widely_offered":
                status = "conditionally_eligible"
                reason += f" Note: {availability_note}"
        elif selection_mode == "state_merit_no_entrance":
            status = "eligible_now"
            reason = (
                f"Meets verified state merit entry requirements ({req.get('marks_rule_note')})"
            )
        else:
            status = "requirements_to_verify"
            reason = req.get("marks_rule_note") or "Verify current admission rules."

        return FormalEligibilityEvaluation(
            pathway_id=combination_id,
            formal_eligibility_status=status,
            summary_reason=reason,
            requirements_met=reqs_met,
            missing_requirements=missing_reqs,
            institutional_availability=availability,
            availability_note=availability_note,
            verification_status=ver_status,
            unverified_items=unverified_items,
            official_source_url=source_url,
            applicable_academic_year=app_year,
        )


# Shared default engine instance
default_pathway_engine = EducationPathwayEngine()
