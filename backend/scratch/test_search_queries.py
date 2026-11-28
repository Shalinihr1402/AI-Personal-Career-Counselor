import json
from pathlib import Path

BASE_DIR = Path(r"C:\Users\ABHISHEK\OneDrive\Documents\AI-Career-Councelor\AI-Personal-Career-Counselor\backend")
DATA_DIR = BASE_DIR / "data"

import sys
sys.path.insert(0, str(BASE_DIR))

from main import list_careers
from matcher import semantic_search

TEST_QUERIES = [
    "Java",
    "JavaScript",
    "Frontend Developer",
    "Architecture",
    "Accounting",
    "Acting",
    "Biology",
    "Psychology"
]

print("=== AUDIT OF CAREER EXPLORER SEARCH (GET /api/careers) ===")

for q in TEST_QUERIES:
    res = list_careers(q=q, limit=10, sort="popular")
    total = res["total"]
    careers = res["careers"]
    print(f"\n==================================================")
    print(f"QUERY: '{q}' -> Total Found in /api/careers: {total}")
    print("--------------------------------------------------")
    if total == 0:
        print("  [ZERO RESULTS]")
    else:
        for idx, c in enumerate(careers[:5], start=1):
            is_curated = "Curated Legacy" if c.get("is_curated") else "O*NET 31.0"
            skills_str = ", ".join(c.get("skills", [])[:3])
            print(f"  {idx}. {c['title']} ({c.get('field')}) [{is_curated}]")
            print(f"     Skills: {skills_str}")
            print(f"     Summary: {c.get('summary')[:80]}...")

    # Also test semantic search to see the difference!
    sem_res = semantic_search(query_text=q, top_k=5)
    print(f"\n  [Comparison: Pure Semantic Search (all-MiniLM-L6-v2) for '{q}']:")
    for s_idx, sc in enumerate(sem_res[:3], start=1):
        print(f"    * {sc['title']} ({sc['field']}) — Similarity: {sc['similarity']}")
