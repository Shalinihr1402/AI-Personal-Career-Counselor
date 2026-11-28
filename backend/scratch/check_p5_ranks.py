import sys
from pathlib import Path
backend_dir = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(backend_dir))

import matcher
matcher._load_engine()
from scratch.cross_domain_audit import PROFILES

p5 = PROFILES[4]
res = matcher.hybrid_career_match(
    riasec_scores=p5['riasec_scores'],
    interests=p5['interests'],
    resume_skills=p5['skills'],
    career_goals=p5['target_goals'],
    projects=p5['projects'],
    education_level=p5['education_details'],
    limit=100
)

print("Web / Software / Developer roles found in top 100 for Profile 5:")
found = False
for idx, r in enumerate(res):
    t = r['title'].lower()
    if 'web' in t or 'software' in t or 'frontend' in t or 'developer' in t:
        print(f"Rank {idx+1}: {r['title']} | Score: {r['score']} | Matched Skills: {r.get('matched_skills')}")
        found = True

if not found:
    print("None found!")
