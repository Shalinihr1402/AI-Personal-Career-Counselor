import os
import sys
import json
import time
from pathlib import Path
import numpy as np

BACKEND_DIR = Path(r"C:\Users\ABHISHEK\OneDrive\Documents\AI-Career-Councelor\AI-Personal-Career-Counselor\backend")
sys.path.insert(0, str(BACKEND_DIR))
os.chdir(BACKEND_DIR)

import matcher
matcher._load_engine()

from matcher import (
    hybrid_career_match,
    build_semantic_query,
    compute_goal_alignment,
    compute_interest_alignment,
    compute_skill_project_evidence,
    compute_smooth_riasec,
    _CAREERS,
    _EMBEDDINGS,
    _MODEL,
)
from career_knowledge_base import check_career_eligibility

profiles = [
    {
        "name": "Profile A: MCA Student (Backend Developer)",
        "education": "Master of Computer Applications (MCA)",
        "skills": ["Java", "Python", "SQL", "Spring Boot", "Git"],
        "interests": ["Backend Development", "Software Engineering", "Database Systems"],
        "career_goals": "Backend Developer",
        "riasec_scores": {"I": 28.0, "R": 24.0, "C": 22.0, "E": 14.0, "A": 8.0, "S": 6.0},
        "strengths_note": "Passionate about backend architectures, APIs, and scalable software systems.",
        "know_me": {
            "core_values": ["Continuous Learning", "Technical Excellence"],
            "energy_flow": "Designing APIs and backend architectures",
            "deal_breakers": []
        },
        "projects": [
            {"name": "E-Commerce Microservices", "technologies": ["Java", "Spring Boot", "SQL"]}
        ]
    },
    {
        "name": "Profile B: BSc Biology Student (Biological Research)",
        "education": "Bachelor of Science in Biology (BSc Biology)",
        "skills": ["Microscopy", "Cell Culture", "PCR", "Data Analysis", "Laboratory Techniques"],
        "interests": ["Biological Research", "Laboratory Work", "Molecular Biology"],
        "career_goals": "Biological Researcher",
        "riasec_scores": {"I": 32.0, "R": 22.0, "C": 18.0, "S": 12.0, "A": 10.0, "E": 6.0},
        "strengths_note": "Passionate about biological research, cellular mechanisms, and laboratory experiments.",
        "know_me": {
            "core_values": ["Scientific Discovery", "Accuracy"],
            "energy_flow": "Conducting lab experiments and analyzing biological samples",
            "deal_breakers": []
        },
        "projects": [
            {"name": "Gene Expression Analysis", "technologies": ["PCR", "Data Analysis"]}
        ]
    },
    {
        "name": "Profile C: BCom Student (Accounting & Finance)",
        "education": "Bachelor of Commerce (BCom)",
        "skills": ["Financial Accounting", "Financial Analysis", "Taxation", "Auditing", "Microsoft Excel"],
        "interests": ["Accounting", "Finance", "Business Analysis"],
        "career_goals": "Accountant",
        "riasec_scores": {"C": 30.0, "E": 26.0, "I": 20.0, "S": 12.0, "A": 8.0, "R": 6.0},
        "strengths_note": "Passionate about financial reporting, auditing, ledger analysis, and corporate finance.",
        "know_me": {
            "core_values": ["Integrity", "Financial Accuracy"],
            "energy_flow": "Analyzing financial statements and finding cost optimizations",
            "deal_breakers": []
        },
        "projects": [
            {"name": "Corporate Financial Audit", "technologies": ["Auditing", "Financial Accounting", "Microsoft Excel"]}
        ]
    }
]

print("=" * 95)
print("COMPREHENSIVE DIAGNOSTIC TEST: AI CAREER RECOMMENDATION ENGINE")
print("=" * 95)

results_data = []

for p in profiles:
    print(f"\n{'#'*95}")
    print(f"EVALUATING: {p['name']}")
    print(f"{'#'*95}")

    # 1. Query Construction
    sem_query = build_semantic_query(
        free_text=p["strengths_note"],
        interests=p["interests"],
        resume_skills=p["skills"],
        know_me=p["know_me"]
    )
    print(f"\n[1. SEMANTIC QUERY CONSTRUCTED]")
    print(f"\"{sem_query}\"")

    # 2. Raw Semantic Retrieval (Pure vector cosine similarity)
    q_vec = _MODEL.encode([sem_query], normalize_embeddings=True)
    raw_sims = np.dot(_EMBEDDINGS, q_vec.T).flatten()
    top_sem_indices = np.argsort(raw_sims)[::-1][:10]

    min_s = float(np.min(raw_sims))
    max_s = float(np.max(raw_sims))
    norm_sims = (raw_sims - min_s) / (max_s - min_s + 1e-6)

    print(f"\n[2. RAW SEMANTIC RETRIEVAL (Top 5 Cosine Similarity)]")
    for r_idx, idx in enumerate(top_sem_indices[:5], 1):
        c = _CAREERS[idx]
        print(f"  {r_idx}. {c['title']} ({c['field']}) — Cosine Sim: {raw_sims[idx]:.4f} | Norm Sim: {norm_sims[idx]:.4f}")

    # 3. Hybrid Recommendation Engine Execution
    t0 = time.time()
    matches = hybrid_career_match(
        riasec_scores=p["riasec_scores"],
        interests=p["interests"],
        resume_skills=p["skills"],
        know_me=p["know_me"],
        free_text=p["strengths_note"],
        career_goals=p["career_goals"],
        projects=p["projects"],
        education_level=p["education"],
        limit=10
    )
    dur = time.time() - t0

    print(f"\n[3. FINAL HYBRID RECOMMENDATIONS (Top 10) - Generated in {dur:.3f}s]")
    profile_matches = []

    for rank, m in enumerate(matches, 1):
        # Reconstruct component scores for inspection
        # Find index in _CAREERS
        c_idx = next((i for i, c in enumerate(_CAREERS) if c["slug"] == m["slug"]), None)
        s_sem = float(norm_sims[c_idx]) if c_idx is not None else 0.0
        career_obj = _CAREERS[c_idx] if c_idx is not None else {}
        
        s_goal, _ = compute_goal_alignment(career_obj, p["career_goals"])
        s_int, _ = compute_interest_alignment(career_obj, p["interests"])
        s_skills, m_skills, m_projs, _ = compute_skill_project_evidence(career_obj, p["skills"], p["projects"])
        s_riasec = compute_smooth_riasec(p["riasec_scores"], career_obj.get("riasec_code", ""))

        # Check eligibility
        elig = check_career_eligibility(m["slug"], p["education"])

        print(f"\n  Rank {rank}: {m['title']} (Score: {m['score']:.4f} | {m['match_level']})")
        print(f"    Field: {m['field']} | SOC: {m.get('soc_code')}")
        print(f"    Score Components:")
        print(f"      - Semantic (35%):  norm={s_sem:.3f} -> weighted={0.35*s_sem:.4f} (raw_cos={raw_sims[c_idx]:.4f})")
        print(f"      - Goal (20%):      norm={s_goal:.3f} -> weighted={0.20*s_goal:.4f}")
        print(f"      - Interest (10%):  norm={s_int:.3f} -> weighted={0.10*s_int:.4f}")
        print(f"      - Skills (25%):    norm={s_skills:.3f} -> weighted={0.25*s_skills:.4f}")
        print(f"      - RIASEC (10%):    norm={s_riasec:.3f} -> weighted={0.10*s_riasec:.4f}")
        print(f"    Skills Breakdown:")
        print(f"      - Matched: {m_skills}")
        req_skills = career_obj.get("skills", []) + career_obj.get("software_tools", [])
        unmatched = [s for s in req_skills if not any(matcher.is_skill_match(s, ms) for ms in p["skills"])]
        print(f"      - Missing/Targeted: {unmatched[:4]}")
        print(f"    Eligibility: is_eligible={elig.is_eligible} ({elig.eligibility_type})")
        print(f"    Why it fits: {m['why_it_fits']}")

        profile_matches.append({
            "rank": rank,
            "title": m["title"],
            "slug": m["slug"],
            "field": m["field"],
            "soc_code": m.get("soc_code"),
            "score": m["score"],
            "s_sem": s_sem,
            "s_goal": s_goal,
            "s_int": s_int,
            "s_skills": s_skills,
            "s_riasec": s_riasec,
            "matched_skills": m_skills,
            "missing_skills": unmatched[:4],
            "eligibility": {"is_eligible": elig.is_eligible, "type": elig.eligibility_type, "reason": elig.reason}
        })

    results_data.append({
        "profile": p["name"],
        "semantic_query": sem_query,
        "matches": profile_matches
    })

with open(r"C:\Users\ABHISHEK\OneDrive\Documents\AI-Career-Councelor\AI-Personal-Career-Counselor\backend\scratch\recommendation_audit_results.json", "w", encoding="utf-8") as f:
    json.dump(results_data, f, indent=2)

print("\n" + "=" * 95)
print("AUDIT RUN COMPLETE - RESULTS PERSISTED TO scratch/recommendation_audit_results.json")
print("=" * 95)
