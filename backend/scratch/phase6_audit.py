"""
Phase 6: Independent Validation Audit Suite for AI Personal Career Counselor
Comprehensive Audits A, B, C, D, E, F, G execution and empirical evidence gathering.
"""

import sys
import os
import json
import re
from pathlib import Path

backend_dir = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(backend_dir))

import numpy as np
import main
main._AI_ENABLED = False

import matcher
matcher._load_engine()
from education_classifier import classify_education, AcademicDomain, EducationLevel
from career_knowledge_base import check_career_eligibility, CareerKnowledgeBase
from main import enrich_matches_with_eligibility
from scratch.cross_domain_audit import PROFILES

print("=" * 80)
print("PHASE 6: INDEPENDENT VALIDATION AUDIT SUITE")
print("=" * 80)

# ============================================================================
# AUDIT A: EXACT CAREER GOAL VALIDATION (8 PROFILES)
# ============================================================================
print("\n[AUDIT A] Running Exact Career Goal Validation...")

AUDIT_A_TARGETS = [
    {
        "profile_idx": 0,
        "name": "MCA -> Psychology",
        "declared_goals": ["Psychologist", "Mental Health Counselor"],
        "expected_onet_titles": ["Clinical and Counseling Psychologists", "School Psychologists", "Mental Health Counselors"]
    },
    {
        "profile_idx": 1,
        "name": "B.Com -> Software Development",
        "declared_goals": ["Software Developer", "Web Developer"],
        "expected_onet_titles": ["Software Developers", "Web Developers", "Computer Programmers"]
    },
    {
        "profile_idx": 2,
        "name": "B.Sc Biology -> Data Science",
        "declared_goals": ["Data Scientist", "Data Analyst"],
        "expected_onet_titles": ["Data Scientists", "Biostatisticians", "Bioinformatics Scientists"]
    },
    {
        "profile_idx": 3,
        "name": "B.A. English -> Digital Marketing",
        "declared_goals": ["Digital Marketing Specialist", "Content Strategist"],
        "expected_onet_titles": ["Search Marketing Strategists", "Market Research Analysts and Marketing Specialists"]
    },
    {
        "profile_idx": 4,
        "name": "Mechanical Diploma -> Web Development",
        "declared_goals": ["Web Developer", "Frontend Developer"],
        "expected_onet_titles": ["Web Developers", "Web and Digital Interface Designers", "Software Developers"]
    },
    {
        "profile_idx": 5,
        "name": "B.Sc Physics -> AI/ML",
        "declared_goals": ["Machine Learning Engineer", "AI Researcher"],
        "expected_onet_titles": ["Data Scientists", "Computer and Information Research Scientists", "Software Developers"]
    },
    {
        "profile_idx": 6,
        "name": "BCA -> Graphic Design",
        "declared_goals": ["Graphic Designer", "UI/UX Designer"],
        "expected_onet_titles": ["Graphic Designers", "Web and Digital Interface Designers"]
    },
    {
        "profile_idx": 7,
        "name": "B.Sc Nursing -> Healthcare Management",
        "declared_goals": ["Healthcare Manager", "Hospital Administrator", "Medical and Health Services Manager"],
        "expected_onet_titles": ["Medical and Health Services Managers", "Health Informatics Specialists"]
    }
]

audit_a_report = []

for item in AUDIT_A_TARGETS:
    p = PROFILES[item["profile_idx"]]
    res = matcher.hybrid_career_match(
        riasec_scores=p["riasec_scores"],
        interests=p["interests"],
        resume_skills=p["skills"],
        career_goals=item["declared_goals"],
        projects=p["projects"],
        education_level=p["education_details"],
        limit=50
    )
    enriched = enrich_matches_with_eligibility(res, p["education_details"])

    target_findings = []
    for exp_title in item["expected_onet_titles"]:
        found_idx = None
        found_rec = None
        for idx, r in enumerate(enriched):
            if r["title"].lower().strip() == exp_title.lower().strip():
                found_idx = idx + 1
                found_rec = r
                break
        target_findings.append({
            "target_title": exp_title,
            "rank": found_idx,
            "score": found_rec["score"] if found_rec else None,
            "relation": found_rec.get("career_relation") if found_rec else None,
            "relation_label": found_rec.get("career_relation_label") if found_rec else None,
            "breakdown": found_rec.get("score_breakdown") if found_rec else None,
            "why_it_fits": found_rec.get("why_it_fits") if found_rec else None,
        })

    audit_a_report.append({
        "profile_name": item["name"],
        "declared_goals": item["declared_goals"],
        "top3": [{
            "rank": idx + 1,
            "title": r["title"],
            "score": r["score"],
            "relation": r.get("career_relation"),
            "relation_label": r.get("career_relation_label"),
            "eligibility_status": r.get("eligibility_status"),
            "eligible_now": r.get("eligible_now"),
        } for idx, r in enumerate(enriched[:5])],
        "target_findings": target_findings
    })

print("  Audit A completed.")

# ============================================================================
# AUDIT B: CONTROLLED EXPERIMENTS (A, B, C, D, E)
# ============================================================================
print("\n[AUDIT B] Running Controlled Experiments A, B, C, D, E...")

AUDIT_B_PROFILES = [
    (0, "MCA -> Psychology", "Chartered Accountant"),
    (1, "B.Com -> Software Development", "Mechanical Engineer"),
    (4, "Mechanical Diploma -> Web Development", "Clinical and Counseling Psychologists"),
    (7, "B.Sc Nursing -> Healthcare Management", "Software Developer")
]

audit_b_report = {}

for p_idx, p_name, switched_goal in AUDIT_B_PROFILES:
    p = PROFILES[p_idx]
    audit_b_report[p_name] = {}

    experiments = {
        "Exp_A_Full": {
            "edu": p["education_details"],
            "interests": p["interests"],
            "goals": p["target_goals"],
            "desc": "Full Profile"
        },
        "Exp_B_NoEducation": {
            "edu": None,
            "interests": p["interests"],
            "goals": p["target_goals"],
            "desc": "NO Education"
        },
        "Exp_C_NoInterests": {
            "edu": p["education_details"],
            "interests": [],
            "goals": p["target_goals"],
            "desc": "NO Interests"
        },
        "Exp_D_NoGoals": {
            "edu": p["education_details"],
            "interests": p["interests"],
            "goals": [],
            "desc": "NO Career Goals"
        },
        "Exp_E_SwitchedGoal": {
            "edu": p["education_details"],
            "interests": p["interests"],
            "goals": [switched_goal],
            "desc": f"Switched Goal to '{switched_goal}'"
        }
    }

    for exp_id, exp_cfg in experiments.items():
        res = matcher.hybrid_career_match(
            riasec_scores=p["riasec_scores"],
            interests=exp_cfg["interests"],
            resume_skills=p["skills"],
            career_goals=exp_cfg["goals"],
            projects=p["projects"],
            education_level=exp_cfg["edu"],
            limit=10
        )
        enriched = enrich_matches_with_eligibility(res, exp_cfg["edu"])
        audit_b_report[p_name][exp_id] = {
            "description": exp_cfg["desc"],
            "top3": [{
                "rank": idx + 1,
                "title": r["title"],
                "score": r["score"],
                "relation": r.get("career_relation"),
                "status": r.get("eligibility_status"),
                "breakdown": r.get("score_breakdown"),
            } for idx, r in enumerate(enriched[:3])]
        }

print("  Audit B completed.")

# ============================================================================
# AUDIT C: SKILL RELEVANCE AND PROJECT EVIDENCE EDGE CASES
# ============================================================================
print("\n[AUDIT C] Testing Skill Relevance Edge Cases & Denominator Scoping...")

p_base = PROFILES[4]  # Mechanical Diploma seeking Web Development
career_target = next(c for c in matcher._CAREERS if c["title"] == "Web Developers")
career_engineering = next(c for c in matcher._CAREERS if c["title"] == "Mechanical Engineers")

test_cases_c = [
    {
        "id": "C1_full_web_stack_with_projects",
        "skills": ["HTML", "CSS", "JavaScript", "React"],
        "projects": [{"name": "Equipment Inventory Dashboard", "technologies": ["React", "JavaScript"]}],
        "goals": ["Web Developer"]
    },
    {
        "id": "C2_unrelated_legacy_skills_only",
        "skills": ["AutoCAD", "SolidWorks", "CATIA"],
        "projects": [],
        "goals": ["Web Developer"]
    },
    {
        "id": "C3_zero_skills_and_zero_projects",
        "skills": [],
        "projects": [],
        "goals": ["Web Developer"]
    },
    {
        "id": "C4_exactly_one_relevant_skill",
        "skills": ["HTML"],
        "projects": [],
        "goals": ["Web Developer"]
    },
    {
        "id": "C5_relevant_skills_no_projects",
        "skills": ["HTML", "CSS", "JavaScript", "React"],
        "projects": [],
        "goals": ["Web Developer"]
    },
    {
        "id": "C6_one_relevant_skill_plus_legacy_skills",
        "skills": ["HTML", "AutoCAD", "CAD"],
        "projects": [],
        "goals": ["Web Developer"]
    }
]

audit_c_report = []

for tc in test_cases_c:
    s_web, m_web, p_web, r_web = matcher.compute_skill_project_evidence(
        career=career_target,
        student_skills=tc["skills"],
        projects=tc["projects"],
        target_goals=tc["goals"]
    )
    s_eng, m_eng, p_eng, r_eng = matcher.compute_skill_project_evidence(
        career=career_engineering,
        student_skills=tc["skills"],
        projects=tc["projects"],
        target_goals=tc["goals"]
    )

    audit_c_report.append({
        "case_id": tc["id"],
        "student_skills": tc["skills"],
        "has_projects": len(tc["projects"]) > 0,
        "target_web_eval": {
            "score": s_web,
            "matched_skills": m_web,
            "matched_projects": p_web,
            "reason": r_web
        },
        "engineering_eval": {
            "score": s_eng,
            "matched_skills": m_eng,
            "matched_projects": p_eng,
            "reason": r_eng
        }
    })

print("  Audit C completed.")

# ============================================================================
# AUDIT D & E: TAXONOMY LABELS & ELIGIBILITY CONTRACT
# ============================================================================
print("\n[AUDIT D & E] Validating Taxonomy Badges and Eligibility Contract...")

statutory_check_careers = [
    "Lawyers",
    "General Internal Medicine Physicians",
    "Accountants and Auditors",
    "Registered Nurses",
    "Dentists, General",
    "Software Developers",
    "Data Scientists",
    "Graphic Designers"
]

audit_e_report = []

for title in statutory_check_careers:
    c = next((x for x in matcher._CAREERS if x["title"].lower() == title.lower()), None)
    if not c:
        continue

    # Test with standard graduate degree (B.Com)
    res_bcom = check_career_eligibility(career_identifier=c["title"], edu_input="Bachelor of Commerce (B.Com)")
    # Test with no education
    res_no_edu = check_career_eligibility(career_identifier=c["title"], edu_input="")

    audit_e_report.append({
        "career_title": c["title"],
        "bcom_evaluation": {
            "eligible_now": res_bcom.eligible_now,
            "is_eligible": res_bcom.is_eligible,
            "eligibility_type": res_bcom.eligibility_type,
            "mandatory_licensing": res_bcom.mandatory_licensing_required,
            "reason": res_bcom.reason,
            "bridge_steps": res_bcom.recommended_bridge_steps[:2]
        },
        "no_edu_evaluation": {
            "eligible_now": res_no_edu.eligible_now,
            "eligibility_type": res_no_edu.eligibility_type,
        }
    })

print("  Audit D & E completed.")

# ============================================================================
# AUDIT F: CROSS-DOMAIN DATASET COVERAGE (14 DOMAINS)
# ============================================================================
print("\n[AUDIT F] Auditing Cross-Domain Career Coverage across 14 Domains...")

DOMAINS_14 = [
    "Technology & Computer Science",
    "Data & AI",
    "Healthcare & Medical",
    "Biological & Life Sciences",
    "Finance & Accounting",
    "Arts & Humanities",
    "Education & Teaching",
    "Legal & Public Policy",
    "Agriculture & Environment",
    "Engineering & Architecture",
    "Design & Creative Arts",
    "Marketing & Communications",
    "Hospitality & Tourism",
    "Social & Public Services"
]

domain_stats = {}
for d in DOMAINS_14:
    domain_stats[d] = {
        "count": 0,
        "sample_careers": [],
        "careers_with_software_tools": 0,
        "careers_with_domain_competencies": 0
    }

for c in matcher._CAREERS:
    fld = c.get("field", "General")
    soc = c.get("soc_code", "")
    for d in DOMAINS_14:
        first_word = d.split()[0].lower()
        if first_word in fld.lower() or fld.lower() in d.lower():
            domain_stats[d]["count"] += 1
            if len(domain_stats[d]["sample_careers"]) < 3:
                domain_stats[d]["sample_careers"].append(c["title"])
            if c.get("software_tools"):
                domain_stats[d]["careers_with_software_tools"] += 1
            if soc in matcher.OCCUPATION_DOMAIN_COMPETENCIES or any(soc.startswith(k[:7]) for k in matcher.OCCUPATION_DOMAIN_COMPETENCIES):
                domain_stats[d]["careers_with_domain_competencies"] += 1
            break

audit_f_report = domain_stats
print("  Audit F completed.")

# ============================================================================
# SAVE COMPLETE AUDIT RESULTS
# ============================================================================
full_audit = {
    "audit_a": audit_a_report,
    "audit_b": audit_b_report,
    "audit_c": audit_c_report,
    "audit_e": audit_e_report,
    "audit_f": audit_f_report
}

out_path = backend_dir / "scratch" / "phase6_audit_full_results.json"
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(full_audit, f, indent=2, ensure_ascii=False)

print(f"\nAll Phase 6 Audits finished! Complete report written to: {out_path}")
