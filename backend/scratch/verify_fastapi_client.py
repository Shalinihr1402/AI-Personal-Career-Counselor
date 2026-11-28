import os
import sys
import time
from pathlib import Path
import json

BACKEND_DIR = Path(r"C:\Users\ABHISHEK\OneDrive\Documents\AI-Career-Councelor\AI-Personal-Career-Counselor\backend")
sys.path.insert(0, str(BACKEND_DIR))
os.chdir(BACKEND_DIR)

from main import list_careers

test_queries = [
    "Java",
    "JavaScript",
    "Frontend Developer",
    "Backend Developer",
    "Architecture",
    "Accounting",
    "Acting",
    "Biology",
    "Psychology",
    "Doctor",
    "Physiotherapist",
    "Film Director",
    "Legal Researcher",
]

print("=" * 90)
print("FASTAPI ROUTE HANDLER BENCHMARK: list_careers(q=...) [13 QUERIES]")
print("=" * 90)

all_passed = True
results_summary = []

for q in test_queries:
    t0 = time.time()
    data = list_careers(q=q, limit=5)
    elapsed = time.time() - t0
    total = data.get("total", 0)
    careers = data.get("careers", [])
    print(f"\n[QUERY] '{q}' -> Total Found: {total} (in {elapsed:.2f}s)")
    if not careers:
        print("  [FAIL] No careers returned!")
        all_passed = False
        continue

    top_titles = []
    for idx, c in enumerate(careers, 1):
        alias = f" (Alias: '{c.get('matched_alias')}')" if c.get('matched_alias') else ""
        score = f" [Score: {c.get('search_score', 'N/A')}]"
        print(f"  {idx}. {c['title']} | {c['field']}{alias}{score}")
        top_titles.append(c['title'])

    results_summary.append({
        "query": q,
        "total": total,
        "top_1": careers[0]["title"],
        "top_1_field": careers[0]["field"],
        "matched_alias": careers[0].get("matched_alias", "N/A"),
        "top_5": top_titles
    })

print("\n" + "=" * 90)
if all_passed:
    print("ALL 13 TEST QUERIES PASSED VERIFICATION AGAINST FASTAPI list_careers!")
else:
    print("SOME QUERIES FAILED VERIFICATION.")
print("=" * 90)

with open(r"C:\Users\ABHISHEK\OneDrive\Documents\AI-Career-Councelor\AI-Personal-Career-Counselor\backend\scratch\live_test_results.json", "w", encoding="utf-8") as f:
    json.dump(results_summary, f, indent=2)
