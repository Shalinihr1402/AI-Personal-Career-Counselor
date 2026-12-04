"""
pathway_mapper.py
Engine 4: Multi-Route Education-to-Career Pathway Mapper.

Connects:
    10th Standard
    -> PUC / Polytechnic Diploma / ITI / Vocational / Sports
    -> Further Education (Lateral Entry, Entrances, Equivalency)
    -> Degree / Professional Qualification
    -> Future O*NET Career Role

Strict Design Rules:
- Reads exclusively from verified records in karnataka_after_10th_pathways.json
  and existing O*NET records in backend/data/onet_careers.json.
- Never invents admission routes or duplicates O*NET career descriptions/salaries.
- Supports multiple routes to the same career and multiple careers from one pathway.
- Preserves conditional and partially verified status markers transparently.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field, asdict
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from education_pathway_engine import EducationPathwayEngine, default_pathway_engine


ONET_JSON_PATH = Path(__file__).resolve().parent / "data" / "onet_careers.json"


@dataclass
class RouteStep:
    stage: str
    entity_id: str
    title: str
    details: str = ""
    duration: str = ""
    entrances_or_exams: List[str] = field(default_factory=list)
    verification_status: str = "verified_official"


@dataclass
class CareerPathwayRoute:
    route_id: str
    route_type: str                 # 'puc_degree_route' | 'polytechnic_lateral_route' | 'iti_trade_route' | 'iti_lateral_bridge_route' | 'vocational_route' | 'sports_route'
    starting_pathway_id: str
    starting_pathway_name: str
    target_career_slug: str
    target_career_title: str
    steps: List[RouteStep] = field(default_factory=list)
    entrances_and_exams: List[str] = field(default_factory=list)
    additional_qualifications: List[str] = field(default_factory=list)
    institutional_availability: str = ""
    availability_note: str = ""
    verification_status: str = "verified_official"
    unverified_items: List[str] = field(default_factory=list)
    official_sources: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


class PathwayMapper:
    """Maps multi-step education routes bidirectionally between 10th pathways and O*NET careers."""

    def __init__(
        self,
        pathway_engine: Optional[EducationPathwayEngine] = None,
        onet_path: Path | str | None = None,
    ):
        self.engine = pathway_engine or default_pathway_engine
        self.onet_path = Path(onet_path) if onet_path else ONET_JSON_PATH
        self._onet_careers: List[Dict[str, Any]] = []
        self._onet_by_slug: Dict[str, Dict[str, Any]] = {}
        self._onet_by_title: Dict[str, Dict[str, Any]] = {}
        self._load_onet()

    def _load_onet(self) -> None:
        if not self.onet_path.exists():
            return
        with open(self.onet_path, "r", encoding="utf-8") as f:
            self._onet_careers = json.load(f)
        self._onet_by_slug = {c["slug"]: c for c in self._onet_careers if c.get("slug")}
        self._onet_by_title = {c["title"].lower(): c for c in self._onet_careers if c.get("title")}

    def _find_onet_career(self, identifier: str) -> Optional[Dict[str, Any]]:
        if not identifier:
            return None
        ident = identifier.strip()
        if ident in self._onet_by_slug:
            return self._onet_by_slug[ident]
        return self._onet_by_title.get(ident.lower())

    def _resolve_career_education_rule(self, career: Dict[str, Any]) -> Dict[str, Any]:
        """
        Matches an O*NET career strictly against verified career_education_links
        in karnataka_after_10th_pathways.json.
        """
        links = self.engine._data.get("career_education_links", {})
        title_lower = (career.get("title") or "").lower()
        slug_lower = (career.get("slug") or "").lower()
        field_name = career.get("field") or "General"

        for rule in links.get("role_keyword_rules", []):
            if any(kw in title_lower or kw in slug_lower for kw in rule.get("title_keywords", [])):
                return {
                    "rule_id": rule["id"],
                    "degree_or_qual_ids": list(rule.get("degree_or_qual_ids", [])),
                    "is_mandatory_statutory": bool(rule.get("is_mandatory_statutory", False)),
                    "statutory_note": rule.get("statutory_note", ""),
                    "required_10th_12th_constraint": rule.get("required_10th_12th_constraint", ""),
                }

        field_defaults = links.get("field_default_degrees", {})
        deg_ids = list(field_defaults.get(field_name, field_defaults.get("General", [])))
        return {
            "rule_id": f"field_default_{field_name}",
            "degree_or_qual_ids": deg_ids,
            "is_mandatory_statutory": False,
            "statutory_note": f"Standard academic & skill pathways aligned with {field_name}.",
            "required_10th_12th_constraint": "Verify university subject prerequisites where applicable.",
        }

    def _route_type_for_combination(self, comb: Dict[str, Any], target_id: str) -> str:
        cat = comb.get("category", "")
        if cat.startswith("puc_"):
            return "puc_degree_route"
        if cat == "polytechnic_diploma":
            return "polytechnic_lateral_route" if "lateral" in target_id else "polytechnic_diploma_route"
        if cat == "iti_vocational":
            return "iti_lateral_bridge_route" if "lateral" in target_id or "equiv" in target_id else "iti_trade_route"
        if cat == "sports_education":
            return "sports_route"
        return "vocational_route"

    def get_routes_for_career(
        self,
        career_identifier: str,
        state_code: str = "KA",
        max_routes: int = 8,
    ) -> Dict[str, Any]:
        """
        Computes all verified multi-step routes from 10th standard to the given O*NET career.
        """
        career = self._find_onet_career(career_identifier)
        if not career:
            return {
                "found": False,
                "career_identifier": career_identifier,
                "message": "Career not found in O*NET occupational catalog.",
                "routes": [],
            }

        rule = self._resolve_career_education_rule(career)
        target_deg_qual_ids = rule["degree_or_qual_ids"]
        combinations = self.engine.list_combinations(state_code=state_code)

        career_field = career.get("field") or "General"
        title_lower = (career.get("title") or "").lower()

        routes: List[CareerPathwayRoute] = []
        seen_pairs = set()

        for comb in combinations:
            comb_id = comb["pathway_id"]
            comb_families = set(comb.get("related_future_career_families", []))
            # Only map pathways whose verified career families align with this career's field
            # (Prevents Civil Diploma from appearing as a route to Software Developer, or CSE Diploma to Electrician)
            if career_field not in comb_families:
                continue

            next_ids = comb.get("possible_next_qualifications", [])
            req_block = comb.get("eligibility_requirements", {})

            # Direct verified overlap between combination's next qualifications and career's verified qualifications
            matching_targets = [tid for tid in target_deg_qual_ids if tid in next_ids]

            # Also check 2-hop verified lateral transitions from ITI -> 2nd Year Diploma -> B.E./B.Tech DCET
            iti_lateral_targets = []
            if "diploma_lateral_entry_iti" in next_ids and "deg_be_btech_lateral_dcet" in target_deg_qual_ids:
                iti_lateral_targets.append("diploma_lateral_entry_iti")

            # Also check if combination directly matches the target_deg_qual_ids (e.g. COPA -> Diploma CSE)
            for tid in matching_targets + iti_lateral_targets:
                pair_key = (comb_id, tid)
                if pair_key in seen_pairs:
                    continue
                seen_pairs.add(pair_key)

                deg_obj = self.engine.get_degree_program(tid)
                qual_obj = self.engine.get_professional_qualification(tid)

                steps: List[RouteStep] = [
                    RouteStep(
                        stage="10th Standard",
                        entity_id="sslc_10th",
                        title=comb.get("entry_qualification", "SSLC / Class 10 Pass"),
                        details=f"Required 10th subjects: {', '.join(req_block.get('required_10th_subjects') or ['General SSLC Pass'])}",
                        verification_status="verified_official",
                    ),
                    RouteStep(
                        stage="After-10th Stream / Course",
                        entity_id=comb_id,
                        title=comb["course_or_stream_name"],
                        details=", ".join(comb.get("subjects_or_specialization", [])[:4]),
                        duration=comb.get("duration", ""),
                        verification_status=comb.get("verification_status", "partially_verified_institution_varies"),
                    ),
                ]

                entrances: List[str] = []
                add_quals: List[str] = []
                sources = [comb.get("official_source_url", "")]
                unverified = list(req_block.get("unverified_items", []))

                if tid == "diploma_lateral_entry_iti":
                    qual_lat = self.engine.get_professional_qualification("diploma_lateral_entry_iti")
                    deg_dcet = self.engine.get_degree_program("deg_be_btech_lateral_dcet")
                    steps.append(RouteStep(
                        stage="Lateral Entry Bridge",
                        entity_id="diploma_lateral_entry_iti",
                        title=qual_lat["name"],
                        details=qual_lat["eligibility_summary"],
                        duration="2 Years remaining (2nd & 3rd Year Diploma)",
                        verification_status="verified_official",
                    ))
                    steps.append(RouteStep(
                        stage="Further Engineering Degree",
                        entity_id="deg_be_btech_lateral_dcet",
                        title=deg_dcet["program_name"],
                        details="Requires passing Karnataka DCET after Polytechnic Diploma.",
                        duration=deg_dcet["duration_years"],
                        entrances_or_exams=list(deg_dcet.get("typical_entrances", [])),
                        verification_status="verified_official",
                    ))
                    entrances.extend(deg_dcet.get("typical_entrances", []))
                    add_quals.append("National Trade Certificate (NTC) + Diploma Lateral Entry + DCET")
                    sources.append("https://cetonline.karnataka.gov.in/kea/")
                elif deg_obj:
                    ent = list(deg_obj.get("typical_entrances", []))
                    entrances.extend(ent)
                    steps.append(RouteStep(
                        stage="Higher Education / Degree",
                        entity_id=tid,
                        title=deg_obj["program_name"],
                        details=f"Domain: {deg_obj.get('domain_family', '')}",
                        duration=deg_obj.get("duration_years", ""),
                        entrances_or_exams=ent,
                        verification_status="verified_official" if deg_obj.get("official_source_url") else "partially_verified_institution_varies",
                    ))
                    if deg_obj.get("official_source_url"):
                        sources.append(deg_obj["official_source_url"])
                    else:
                        unverified.append(f"College-specific merit/entrance cutoffs for {deg_obj['program_name']}")
                elif qual_obj:
                    add_quals.append(qual_obj["name"])
                    steps.append(RouteStep(
                        stage="Professional / Trade Qualification",
                        entity_id=tid,
                        title=qual_obj["name"],
                        details=qual_obj.get("eligibility_summary", ""),
                        verification_status="verified_official",
                    ))
                    if qual_obj.get("official_source_url"):
                        sources.append(qual_obj["official_source_url"])

                # Add statutory/licensing final step if applicable
                if rule["is_mandatory_statutory"] or rule["statutory_note"]:
                    add_quals.append(rule["statutory_note"])

                steps.append(RouteStep(
                    stage="Target Career Role",
                    entity_id=career["slug"],
                    title=career["title"],
                    details=f"O*NET Field: {career.get('field')} | Entry Education Benchmark: {career.get('education')}",
                    verification_status="verified_official",
                ))

                # Determine composite verification status (conservative: never upgrade partial to full)
                step_statuses = {s.verification_status for s in steps}
                comb_ver = (
                    "partially_verified_institution_varies"
                    if "partially_verified_institution_varies" in step_statuses
                    or comb.get("verification_status") != "verified_official"
                    else "verified_official"
                )

                routes.append(
                    CareerPathwayRoute(
                        route_id=f"route_{comb_id}_via_{tid}",
                        route_type=self._route_type_for_combination(comb, tid),
                        starting_pathway_id=comb_id,
                        starting_pathway_name=comb["course_or_stream_name"],
                        target_career_slug=career["slug"],
                        target_career_title=career["title"],
                        steps=steps,
                        entrances_and_exams=list(dict.fromkeys(entrances)),
                        additional_qualifications=list(dict.fromkeys(add_quals)),
                        institutional_availability=req_block.get("institutional_availability", "varies_by_institution"),
                        availability_note=req_block.get("availability_note", ""),
                        verification_status=comb_ver,
                        unverified_items=list(dict.fromkeys(unverified)),
                        official_sources=[s for s in dict.fromkeys(sources) if s],
                    )
                )

        # Order routes by verification status, primary relevance (direct trade/CSE/PCMC alignment),
        # institutional availability, and concise step count, keeping diversity across pathway categories.
        avail_rank = {
            "widely_offered": 0,
            "select_institutions": 1,
            "district_centers_merit_trials": 2,
            "specialized_or_womens_polytechnics": 3,
            "varies_by_institution": 4,
        }

        def _route_priority(r: CareerPathwayRoute) -> Tuple[int, int, int, int]:
            ver_r = 0 if r.verification_status == "verified_official" else 1
            # Prefer pathways that have direct domain fit in title/code
            p_name = r.starting_pathway_name.lower()
            direct_bonus = 0
            if any(k in title_lower for k in ["software", "web", "computer"]) and any(k in p_name for k in ["pcmc", "cse", "computer", "ceba"]):
                direct_bonus = -1
            elif "electrician" in title_lower and any(k in p_name for k in ["electrician", "eee"]):
                direct_bonus = -1
            elif any(k in title_lower for k in ["coach", "athlete", "fitness"]) and "sports" in p_name:
                direct_bonus = -1
            return (ver_r, direct_bonus, avail_rank.get(r.institutional_availability, 5), len(r.steps))

        routes.sort(key=_route_priority)

        # Keep diverse starting pathways first (max 1 primary route per starting_pathway_id unless max_routes allows)
        diverse_routes: List[CareerPathwayRoute] = []
        seen_starts = set()
        overflow_routes: List[CareerPathwayRoute] = []
        for r in routes:
            if r.starting_pathway_id not in seen_starts:
                seen_starts.add(r.starting_pathway_id)
                diverse_routes.append(r)
            else:
                overflow_routes.append(r)

        selected_routes = (diverse_routes + overflow_routes)[:max_routes]
        return {
            "found": True,
            "career_title": career["title"],
            "career_slug": career["slug"],
            "soc_code": career.get("soc_code"),
            "career_field": career.get("field"),
            "onet_typical_education": career.get("education"),
            "is_mandatory_statutory": rule["is_mandatory_statutory"],
            "statutory_note": rule["statutory_note"],
            "required_10th_12th_constraint": rule["required_10th_12th_constraint"],
            "total_routes_found": len(selected_routes),
            "routes": [r.to_dict() for r in selected_routes],
        }

    def get_careers_for_pathway(
        self,
        combination_id: str,
        limit: int = 20,
    ) -> Dict[str, Any]:
        """
        Reverse lookup: given a selected post-10th pathway/combination, returns its
        verified onward degrees/qualifications and compatible O*NET future careers.
        Strictly enforces statutory subject rules (e.g. PCMC cannot lead to MBBS/Physician).
        """
        comb = self.engine.get_combination(combination_id)
        if not comb:
            return {
                "found": False,
                "pathway_id": combination_id,
                "message": "Pathway not found in verified catalogue.",
                "careers": [],
            }

        next_quals = self.engine.get_next_qualifications(combination_id)
        next_ids = set(comb.get("possible_next_qualifications", []))
        ordered_families = list(comb.get("related_future_career_families", []))
        target_families = set(ordered_families)

        # Include reachable 2-hop lateral degrees if 2-year ITI -> Diploma Lateral Entry is verified
        reachable_ids = set(next_ids)
        if "diploma_lateral_entry_iti" in next_ids:
            reachable_ids.add("deg_be_btech_lateral_dcet")

        matching_careers: List[Tuple[Tuple[int, int, str], Dict[str, Any]]] = []
        for c in self._onet_careers:
            c_field = c.get("field") or "General"
            if c_field not in target_families:
                continue

            rule = self._resolve_career_education_rule(c)
            rule_deg_ids = set(rule["degree_or_qual_ids"])

            # Verify that at least one required degree/qualification is actually reachable from this pathway!
            intersect = reachable_ids.intersection(rule_deg_ids)
            if not intersect:
                continue

            via_names = []
            for vid in sorted(intersect):
                d_obj = self.engine.get_degree_program(vid)
                q_obj = self.engine.get_professional_qualification(vid)
                if d_obj:
                    via_names.append(d_obj["program_name"])
                elif q_obj:
                    via_names.append(q_obj["name"])

            fam_idx = ordered_families.index(c_field) if c_field in ordered_families else 99
            soc = str(c.get("soc_code") or "")
            # Rank specialist practitioner occupations ahead of senior 11-xxxx executive/managerial titles
            is_exec_mgr = 1 if soc.startswith("11-") else 0

            matching_careers.append((
                (fam_idx, is_exec_mgr, c["title"]),
                {
                    "title": c["title"],
                    "slug": c["slug"],
                    "soc_code": soc,
                    "field": c_field,
                    "typical_education": c.get("education"),
                    "via_qualifications": via_names,
                    "is_mandatory_statutory": rule["is_mandatory_statutory"],
                    "statutory_note": rule["statutory_note"],
                }
            ))

        matching_careers.sort(key=lambda pair: pair[0])
        selected_careers = [item for _, item in matching_careers[:limit]]

        return {
            "found": True,
            "pathway_id": combination_id,
            "pathway_name": comb["course_or_stream_name"],
            "subjects": comb.get("subjects_or_specialization", []),
            "duration": comb.get("duration", ""),
            "institutional_availability": comb.get("eligibility_requirements", {}).get("institutional_availability"),
            "availability_note": comb.get("eligibility_requirements", {}).get("availability_note"),
            "verification_status": comb.get("verification_status"),
            "further_education_options": next_quals,
            "career_families": ordered_families,
            "career_count": len(selected_careers),
            "careers": selected_careers,
        }


default_pathway_mapper = PathwayMapper()
