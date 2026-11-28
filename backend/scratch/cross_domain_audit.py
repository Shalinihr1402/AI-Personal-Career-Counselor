"""
Phase 4: Cross-Domain Career Recommendation Quality Audit
Executes 24 Experiments (8 Profiles x 3 Experiments: A, B, C)
Captures:
- Top 10 recommendations
- Full component score breakdowns (Semantic, Goal, Interest, Skills, RIASEC, Penalties)
- Final match score & match level
- Match explanations (why_it_fits)
- Eligibility status & is_eligible consistency
- Education pathway explanations & bridge steps
"""

import sys
import os
import json
from pathlib import Path

# Setup paths
backend_dir = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(backend_dir))

import numpy as np
import main
main._AI_ENABLED = False  # Deterministic hybrid vector + psychological matcher

from main import enrich_matches_with_eligibility
import matcher

# Initialize matcher engine
matcher._load_engine()
_CAREERS = matcher._CAREERS
_EMBEDDINGS = matcher._EMBEDDINGS
_MODEL = matcher._MODEL

from matcher import (
    hybrid_career_match,
    build_semantic_query,
    compute_goal_alignment,
    compute_interest_alignment,
    compute_skill_project_evidence,
    compute_smooth_riasec,
    extract_goals_and_projects
)

# Map slug/title to career index in _CAREERS for fast lookup
CAREER_INDEX_MAP = {}
for idx, c in enumerate(_CAREERS):
    if c.get("slug"):
        CAREER_INDEX_MAP[c["slug"]] = idx
    CAREER_INDEX_MAP[c["title"].lower().strip()] = idx

PROFILES = [
    {
        "id": "profile_1",
        "name": "MCA graduate interested in Psychology",
        "education_str": "Master of Computer Applications (MCA)",
        "education_details": {
            "education_level": "postgraduate",
            "education_status": "completed",
            "degree": "MCA",
            "specialization": "Computer Applications",
            "institution": "State University",
            "completion_year": "2024"
        },
        "target_goals": ["Psychologist", "Mental Health Counselor"],
        "interests": ["Psychology", "Human Behavior", "Mental Health Counseling", "Cognitive Science"],
        "skills": ["Active Listening", "Empathetic Communication", "Python", "Data Analysis", "Research Methods"],
        "projects": [{"name": "Mental Health Sentiment Analysis", "technologies": ["Python", "NLP"]}],
        "riasec_scores": {"R": 25, "I": 75, "A": 50, "S": 85, "E": 40, "C": 55},
        "riasec_code": "SIA"
    },
    {
        "id": "profile_2",
        "name": "BCom graduate interested in Software Development",
        "education_str": "Bachelor of Commerce (B.Com)",
        "education_details": {
            "education_level": "undergraduate",
            "education_status": "completed",
            "degree": "BCom",
            "specialization": "Accounting and Finance",
            "institution": "City Commerce College",
            "completion_year": "2024"
        },
        "target_goals": ["Software Developer", "Web Developer"],
        "interests": ["Software Development", "Web Programming", "Open Source Software"],
        "skills": ["JavaScript", "React", "Python", "Financial Accounting", "Excel", "Git"],
        "projects": [{"name": "E-Commerce Accounting Portal", "technologies": ["React", "Node.js", "PostgreSQL"]}],
        "riasec_scores": {"R": 60, "I": 75, "A": 35, "S": 30, "E": 50, "C": 70},
        "riasec_code": "ICR"
    },
    {
        "id": "profile_3",
        "name": "BSc Biology graduate interested in Data Science",
        "education_str": "Bachelor of Science (B.Sc) in Biology",
        "education_details": {
            "education_level": "undergraduate",
            "education_status": "completed",
            "degree": "BSc",
            "specialization": "Biology",
            "institution": "National Science Institute",
            "completion_year": "2023"
        },
        "target_goals": ["Data Scientist", "Data Analyst"],
        "interests": ["Data Science", "Machine Learning", "Statistical Analysis"],
        "skills": ["Python", "Pandas", "SQL", "Statistics", "Microbiology", "Laboratory Techniques"],
        "projects": [{"name": "Genomic Sequence Clustering", "technologies": ["Python", "Scikit-Learn", "Pandas"]}],
        "riasec_scores": {"R": 40, "I": 85, "A": 35, "S": 35, "E": 40, "C": 70},
        "riasec_code": "IRC"
    },
    {
        "id": "profile_4",
        "name": "BA English graduate interested in Digital Marketing",
        "education_str": "Bachelor of Arts (B.A.) in English Literature",
        "education_details": {
            "education_level": "undergraduate",
            "education_status": "completed",
            "degree": "BA",
            "specialization": "English Literature",
            "institution": "Faculty of Arts & Humanities",
            "completion_year": "2024"
        },
        "target_goals": ["Digital Marketing Specialist", "Content Strategist"],
        "interests": ["Digital Marketing", "Social Media Marketing", "Content Creation", "SEO"],
        "skills": ["Content Writing", "Copywriting", "SEO", "Social Media Strategy", "Google Analytics"],
        "projects": [{"name": "Brand Content Marketing Campaign", "technologies": ["WordPress", "SEO", "Canva"]}],
        "riasec_scores": {"R": 20, "I": 50, "A": 85, "S": 60, "E": 75, "C": 45},
        "riasec_code": "AES"
    },
    {
        "id": "profile_5",
        "name": "Mechanical Diploma graduate interested in Web Development",
        "education_str": "Diploma in Mechanical Engineering",
        "education_details": {
            "education_level": "diploma",
            "education_status": "completed",
            "degree": "Diploma",
            "specialization": "Mechanical Engineering",
            "institution": "Government Polytechnic",
            "completion_year": "2023"
        },
        "target_goals": ["Web Developer", "Frontend Developer"],
        "interests": ["Web Development", "UI Design", "Frontend Engineering"],
        "skills": ["HTML", "CSS", "JavaScript", "React", "AutoCAD", "CAD"],
        "projects": [{"name": "Equipment Inventory Dashboard", "technologies": ["React", "Tailwind CSS", "JavaScript"]}],
        "riasec_scores": {"R": 75, "I": 70, "A": 50, "S": 30, "E": 40, "C": 60},
        "riasec_code": "RIC"
    },
    {
        "id": "profile_6",
        "name": "BSc Physics graduate interested in AI/ML",
        "education_str": "Bachelor of Science (B.Sc) in Physics",
        "education_details": {
            "education_level": "undergraduate",
            "education_status": "completed",
            "degree": "BSc",
            "specialization": "Physics",
            "institution": "Science College",
            "completion_year": "2024"
        },
        "target_goals": ["Machine Learning Engineer", "AI Researcher"],
        "interests": ["Artificial Intelligence", "Machine Learning", "Deep Learning"],
        "skills": ["Python", "PyTorch", "NumPy", "Linear Algebra", "Mathematical Modeling"],
        "projects": [{"name": "Quantum Simulation Neural Network", "technologies": ["Python", "PyTorch", "NumPy"]}],
        "riasec_scores": {"R": 65, "I": 90, "A": 35, "S": 30, "E": 40, "C": 60},
        "riasec_code": "IRC"
    },
    {
        "id": "profile_7",
        "name": "BCA graduate interested in Graphic Design",
        "education_str": "Bachelor of Computer Applications (BCA)",
        "education_details": {
            "education_level": "undergraduate",
            "education_status": "completed",
            "degree": "BCA",
            "specialization": "Computer Applications",
            "institution": "Institute of Technology & Science",
            "completion_year": "2024"
        },
        "target_goals": ["Graphic Designer", "UI/UX Designer"],
        "interests": ["Graphic Design", "Visual Arts", "Typography", "UI/UX Design"],
        "skills": ["Figma", "Adobe Photoshop", "Illustrator", "Visual Design", "HTML", "CSS"],
        "projects": [{"name": "Mobile App UI Design System", "technologies": ["Figma", "Illustrator", "Prototyping"]}],
        "riasec_scores": {"R": 30, "I": 55, "A": 90, "S": 45, "E": 60, "C": 50},
        "riasec_code": "AIE"
    },
    {
        "id": "profile_8",
        "name": "BSc Nursing graduate interested in Healthcare Management",
        "education_str": "Bachelor of Science in Nursing (B.Sc Nursing)",
        "education_details": {
            "education_level": "undergraduate",
            "education_status": "completed",
            "degree": "BSc Nursing",
            "specialization": "Nursing",
            "institution": "College of Nursing",
            "completion_year": "2023"
        },
        "target_goals": ["Healthcare Manager", "Hospital Administrator", "Medical and Health Services Manager"],
        "interests": ["Healthcare Management", "Hospital Administration", "Health Informatics"],
        "skills": ["Clinical Operations", "Patient Advocacy", "Healthcare Administration", "Quality Assurance", "Team Coordination"],
        "projects": [{"name": "Ward Patient Flow Optimization", "technologies": ["Healthcare Metrics", "Quality Assurance"]}],
        "riasec_scores": {"R": 35, "I": 65, "A": 30, "S": 80, "E": 75, "C": 70},
        "riasec_code": "SEC"
    }
]

def run_experiment(profile: dict, exp_type: str) -> list[dict]:
    """
    Runs a single experiment (A, B, or C) for a given student profile.
    - Exp A: Education + Interests + Skills + Projects + Career Goals + RIASEC
    - Exp B: Interests + Skills + Projects + Career Goals + RIASEC (NO Education)
    - Exp C: Education + Skills + Projects + Career Goals + RIASEC (NO Interests)
    """
    if exp_type == "A":
        edu_input = profile["education_details"]
        interests = profile["interests"]
    elif exp_type == "B":
        edu_input = None
        interests = profile["interests"]
    elif exp_type == "C":
        edu_input = profile["education_details"]
        interests = []
    else:
        raise ValueError(f"Unknown experiment type: {exp_type}")

    # Build semantic query to compute norm_semantic
    edu_context_parts = []
    if edu_input:
        if isinstance(edu_input, dict):
            d_deg = edu_input.get("degree") or edu_input.get("education_level")
            d_spec = edu_input.get("specialization") or edu_input.get("school_stream")
            if d_deg: edu_context_parts.append(str(d_deg))
            if d_spec: edu_context_parts.append(str(d_spec))
        elif isinstance(edu_input, str):
            edu_context_parts.append(edu_input)
    resolved_edu_context = " in ".join(edu_context_parts) if edu_context_parts else None

    semantic_query = build_semantic_query(
        free_text=None,
        interests=interests,
        resume_skills=profile["skills"],
        know_me={"target_role": profile["target_goals"][0]},
        education_context=resolved_edu_context
    )
    query_vec = _MODEL.encode([semantic_query], normalize_embeddings=True)
    sims = np.dot(_EMBEDDINGS, query_vec.T).flatten()
    min_s, max_s = float(np.min(sims)), float(np.max(sims))
    norm_semantic = (sims - min_s) / (max_s - min_s + 1e-6)

    # Run hybrid match
    raw_matches = hybrid_career_match(
        riasec_scores=profile["riasec_scores"],
        interests=interests,
        resume_skills=profile["skills"],
        know_me={"target_role": profile["target_goals"][0]},
        free_text=None,
        limit=10,
        career_goals=profile["target_goals"],
        projects=profile["projects"],
        education_level=edu_input,
    )

    # Enrich with eligibility
    enriched_matches = enrich_matches_with_eligibility(raw_matches, edu_input)

    # Compute individual component scores
    detailed_matches = []
    resolved_goals, resolved_projects = extract_goals_and_projects(
        free_text=None,
        know_me={"target_role": profile["target_goals"][0]},
        explicit_goals=profile["target_goals"],
        explicit_projects=profile["projects"]
    )

    for rank, m in enumerate(enriched_matches, 1):
        slug = m.get("slug")
        title = m.get("title")
        idx = CAREER_INDEX_MAP.get(slug)
        if idx is None:
            idx = CAREER_INDEX_MAP.get(title.lower().strip())
        
        career_obj = _CAREERS[idx] if idx is not None else {}

        # Component 1: Semantic (0.35)
        s_sem = float(norm_semantic[idx]) if idx is not None else 0.0

        # Component 2: Goal Alignment (0.20)
        s_goal, goal_reason = compute_goal_alignment(career_obj, resolved_goals)

        # Component 3: Interest Alignment (0.10)
        s_int, int_reason = compute_interest_alignment(career_obj, interests)

        # Component 4: Skills & Projects (0.25)
        s_skills, matched_s, matched_p, skill_reason = compute_skill_project_evidence(
            career=career_obj,
            student_skills=profile["skills"],
            projects=resolved_projects,
            s_goal=s_goal,
            target_goals=resolved_goals,
        )

        # Component 5: RIASEC (0.10)
        s_riasec = compute_smooth_riasec(profile["riasec_scores"], career_obj.get("riasec_code", ""))

        final_score = m.get("score")
        # Back-calculate penalty
        ideal_score = (0.35 * s_sem) + (0.20 * s_goal) + (0.10 * s_int) + (0.25 * s_skills) + (0.10 * s_riasec)
        penalty = max(0.0, round(ideal_score - final_score, 4)) if final_score is not None else 0.0

        elig = m.get("eligibility", {})
        detailed_matches.append({
            "rank": rank,
            "title": title,
            "slug": slug,
            "field": m.get("field", "General"),
            "final_score": final_score,
            "match_level": m.get("match_level"),
            "career_relation": m.get("career_relation"),
            "career_relation_label": m.get("career_relation_label"),
            "components": {
                "s_sem_raw": round(s_sem, 4),
                "s_sem_weighted": round(0.35 * s_sem, 4),
                "s_goal_raw": round(s_goal, 4),
                "s_goal_weighted": round(0.20 * s_goal, 4),
                "s_int_raw": round(s_int, 4),
                "s_int_weighted": round(0.10 * s_int, 4),
                "s_skills_raw": round(s_skills, 4),
                "s_skills_weighted": round(0.25 * s_skills, 4),
                "s_riasec_raw": round(s_riasec, 4),
                "s_riasec_weighted": round(0.10 * s_riasec, 4),
                "penalty": penalty
            },
            "why_it_fits": m.get("why_it_fits"),
            "eligibility": {
                "status": elig.get("status"),
                "eligible_now": elig.get("eligible_now"),
                "is_eligible": elig.get("is_eligible"),
                "type": elig.get("type"),
                "explanation": elig.get("explanation"),
                "bridge_steps": elig.get("recommended_bridge_steps", []),
                "mandatory_licensing": elig.get("mandatory_licensing", False)
            }
        })

    return detailed_matches

def main_audit():
    print("=" * 80, flush=True)
    print("PHASE 4: CROSS-DOMAIN CAREER RECOMMENDATION QUALITY AUDIT", flush=True)
    print("Evaluating 8 Profiles across Experiments A, B, and C (24 Runs)", flush=True)
    print("=" * 80, flush=True)

    all_results = {}

    for p in PROFILES:
        p_id = p["id"]
        p_name = p["name"]
        print(f"\nEvaluating Profile: {p_name} ({p_id})...", flush=True)
        all_results[p_id] = {
            "profile_name": p_name,
            "education": p["education_str"],
            "target_goals": p["target_goals"],
            "interests": p["interests"],
            "skills": p["skills"],
            "riasec_code": p["riasec_code"],
            "experiments": {}
        }

        for exp in ["A", "B", "C"]:
            exp_desc = {
                "A": "Education + Interests + Skills + Projects + Goals + RIASEC",
                "B": "NO Education (Interests + Skills + Projects + Goals + RIASEC)",
                "C": "NO Interests (Education + Skills + Projects + Goals + RIASEC)"
            }[exp]
            print(f"  Running Experiment {exp} ({exp_desc})...", flush=True)
            results = run_experiment(p, exp)
            all_results[p_id]["experiments"][exp] = {
                "description": exp_desc,
                "top_10": results
            }
            # Print brief preview of top 3
            for r in results[:3]:
                print(f"    #{r['rank']} {r['title']} | Score: {r['final_score']} ({r['match_level']}) | Status: {r['eligibility']['status']}", flush=True)

    out_file = backend_dir / "scratch" / "cross_domain_audit_results.json"
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(all_results, f, indent=2, ensure_ascii=False)

    print(f"\nAudit complete! Full results written to: {out_file}", flush=True)

if __name__ == "__main__":
    main_audit()
