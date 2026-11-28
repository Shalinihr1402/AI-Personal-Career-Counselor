import sys
from pathlib import Path
backend_dir = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(backend_dir))

import matcher
matcher._load_engine()
from scratch.cross_domain_audit import PROFILES

for pid in [4, 7]:  # Profile 5 (index 4) and Profile 8 (index 7)
    p = PROFILES[pid]
    print("=" * 60)
    print("PROFILE:", p["name"])
    print("Education:", p["education_str"])
    print("Goals:", p["target_goals"])
    print("Skills:", p["skills"])
    print("Projects:", p["projects"])

    res = matcher.hybrid_career_match(
        riasec_scores=p["riasec_scores"],
        interests=p["interests"],
        resume_skills=p["skills"],
        career_goals=p["target_goals"],
        projects=p["projects"],
        education_level=p["education_details"]
    )

    print("\nTop 10 Recommendations:")
    for i, r in enumerate(res[:10]):
        title = r["title"]
        score = r["score"]
        ml = r["match_level"]
        matched_s = r.get("matched_skills", [])
        matched_p = r.get("matched_projects", [])
        print(f"{i+1}. {title} | Score: {score} | Match Level: {ml}")
        print(f"   Matched Skills: {matched_s} | Matched Projs: {matched_p}")
        print(f"   Why it fits: {r.get('why_it_fits')}")
