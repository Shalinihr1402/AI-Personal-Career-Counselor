import urllib.request
import urllib.parse
import json
import sys

BASE_URL = "http://127.0.0.1:8000/api/careers"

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
print("LIVE FASTAPI VERIFICATION TEST: /api/careers (13 TEST QUERIES)")
print("=" * 90)

all_passed = True
results_summary = []

for q in test_queries:
    params = urllib.parse.urlencode({"q": q, "limit": 5})
    url = f"{BASE_URL}?{params}"
    try:
        req = urllib.request.Request(url)
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            total = data.get("total", 0)
            careers = data.get("careers", [])
            print(f"\n[QUERY] '{q}' -> Total Found: {total}")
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
    except Exception as e:
        print(f"\n[ERROR] Query '{q}' failed: {e}")
        all_passed = False

print("\n" + "=" * 90)
if all_passed:
    print("ALL 13 TEST QUERIES PASSED VERIFICATION AGAINST LIVE FASTAPI BACKEND!")
else:
    print("SOME QUERIES FAILED VERIFICATION.")
print("=" * 90)

# Save JSON results for report generation
with open(r"C:\Users\ABHISHEK\OneDrive\Documents\AI-Career-Councelor\AI-Personal-Career-Counselor\backend\scratch\live_test_results.json", "w", encoding="utf-8") as f:
    json.dump(results_summary, f, indent=2)
