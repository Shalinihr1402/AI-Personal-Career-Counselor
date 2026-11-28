import json
from pathlib import Path
from collections import defaultdict

BASE_DIR = Path(r"C:\Users\ABHISHEK\OneDrive\Documents\AI-Career-Councelor\AI-Personal-Career-Counselor\backend")
DATA_DIR = BASE_DIR / "data"
CAREERS_JSON = DATA_DIR / "onet_careers.json"

with open(CAREERS_JSON, "r", encoding="utf-8") as f:
    careers = json.load(f)

# Define precise criteria for the 17 user domains based on SOC prefixes and keywords
DOMAINS_17 = {
    "1. Computer Science and IT": lambda c: c["soc_code"].startswith("15-12") or c.get("field") in ["Technology & Computer Science", "Data & AI"],
    "2. Architecture and Built Environment": lambda c: c["soc_code"].startswith("17-10") or c["soc_code"].startswith("17-3011") or "urban and regional planners" in c["title"].lower(),
    "3. Law and Legal Services": lambda c: c["soc_code"].startswith("23-") or c.get("field") == "Law & Public Policy",
    "4. Arts and Entertainment": lambda c: c["soc_code"].startswith("27-20") or any(w in c["title"].lower() for w in ["actor", "dancer", "musician", "singer", "producer", "director", "entertainer"]),
    "5. Commerce, Finance and Economics": lambda c: c["soc_code"].startswith("13-20") or c["soc_code"].startswith("19-3011") or c["soc_code"].startswith("41-3031") or any(w in c["title"].lower() for w in ["accountant", "auditor", "financial", "economist", "credit", "budget", "tax"]),
    "6. Healthcare and Medicine": lambda c: c["soc_code"].startswith("29-") or c["soc_code"].startswith("31-") or c.get("field") == "Healthcare & Medicine",
    "7. Natural and Physical Sciences": lambda c: (c["soc_code"].startswith("19-10") or c["soc_code"].startswith("19-20") or c["soc_code"].startswith("19-40")) and not c["soc_code"].startswith("19-101"),
    "8. Mathematics and Statistics": lambda c: c["soc_code"].startswith("15-20") or any(w in c["title"].lower() for w in ["mathematician", "statistician", "actuar", "operations research"]),
    "9. Engineering": lambda c: c["soc_code"].startswith("17-2") or c["soc_code"].startswith("17-302") or (c.get("field") == "Engineering & Architecture" and not c["soc_code"].startswith("17-10")),
    "10. Education and Teaching": lambda c: c["soc_code"].startswith("25-") or c.get("field") == "Education & Training",
    "11. Business and Management": lambda c: (c["soc_code"].startswith("11-") or c["soc_code"].startswith("13-1")) and not c["soc_code"].startswith("13-20"),
    "12. Media and Communication": lambda c: c["soc_code"].startswith("27-30") or c["soc_code"].startswith("27-40") or any(w in c["title"].lower() for w in ["journalist", "reporter", "writer", "editor", "public relations", "broadcast"]),
    "13. Psychology and Social Sciences": lambda c: c["soc_code"].startswith("19-30") or c["soc_code"].startswith("21-10") or any(w in c["title"].lower() for w in ["psychologist", "sociologist", "anthropologist", "social worker", "counselor"]),
    "14. Agriculture and Environment": lambda c: c["soc_code"].startswith("45-") or c["soc_code"].startswith("19-101") or c["soc_code"].startswith("19-103") or c["soc_code"].startswith("19-204") or c.get("field") == "Agriculture & Natural Resources",
    "15. Hospitality and Tourism": lambda c: c["soc_code"].startswith("35-") or c["soc_code"].startswith("39-60") or c["soc_code"].startswith("39-70") or c.get("field") == "Hospitality & Food Services",
    "16. Public Service and Government": lambda c: c["soc_code"].startswith("33-") or c["soc_code"].startswith("11-1031") or c["soc_code"].startswith("13-1041") or c.get("field") == "Protective & Security Services" or c.get("field") == "Community & Social Services",
    "17. Design and Creative Industries": lambda c: c["soc_code"].startswith("27-10") or any(w in c["title"].lower() for w in ["fashion designer", "graphic designer", "interior designer", "commercial and industrial designer", "set and exhibit designer", "animator"]),
}

print("=== AUDIT OF 17 CAREER DOMAINS ===")
for d_name, matcher in DOMAINS_17.items():
    matched = [c for c in careers if matcher(c)]
    print(f"\n{d_name}: Total Occupations = {len(matched)}")
    sample_titles = [c["title"] for c in matched[:5]]
    print(f"  Representative records: {sample_titles}")
