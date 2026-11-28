import json
import zipfile
import re
from pathlib import Path
from collections import defaultdict

BASE_DIR = Path(r"C:\Users\ABHISHEK\OneDrive\Documents\AI-Career-Councelor\AI-Personal-Career-Counselor\backend")
DATA_DIR = BASE_DIR / "data"
CAREERS_JSON = DATA_DIR / "onet_careers.json"
RAW_ZIP = DATA_DIR / "onet_raw.zip"

with open(CAREERS_JSON, "r", encoding="utf-8") as f:
    careers = json.load(f)

# Load Alternate Titles from onet_raw.zip
alt_titles_by_soc = defaultdict(list)
with zipfile.ZipFile(RAW_ZIP, "r") as zf:
    for name in zf.namelist():
        if name.endswith("Sample of Reported Titles.txt"):
            with zf.open(name) as af:
                lines = af.read().decode("utf-8", errors="replace").splitlines()
                header = lines[0].split("\t")
                # find col indices
                soc_idx = header.index("O*NET-SOC Code") if "O*NET-SOC Code" in header else 0
                title_idx = header.index("Reported Job Title") if "Reported Job Title" in header else 1
                for line in lines[1:]:
                    parts = line.split("\t")
                    if len(parts) > max(soc_idx, title_idx):
                        soc = parts[soc_idx].strip()
                        rep_t = parts[title_idx].strip()
                        if soc and rep_t:
                            alt_titles_by_soc[soc].append(rep_t)
            break

print(f"Loaded alternate titles for {len(alt_titles_by_soc)} SOC codes.")

# 31 requested career titles to check
TARGET_CAREERS = [
    "Architect",
    "Interior Designer",
    "Landscape Architect",
    "Urban Planner",
    "Actor",
    "Singer",
    "Film Director",
    "Screenwriter",
    "Lawyer",
    "Legal Researcher",
    "Accountant",
    "Auditor",
    "Financial Analyst",
    "Doctor",
    "Nurse",
    "Pharmacist",
    "Physiotherapist",
    "Biologist",
    "Chemist",
    "Teacher",
    "Lecturer",
    "Psychologist",
    "Journalist",
    "Graphic Designer",
    "Civil Engineer",
    "Mechanical Engineer",
    "Java Developer",
    "Frontend Developer",
    "Backend Developer",
    "Agricultural Scientist",
    "Environmental Scientist",
]

print("\n--- Auditing 31 Target Careers ---")
target_results = {}
for target in TARGET_CAREERS:
    t_lower = target.lower()
    
    # 1. Exact match in canonical titles
    exact_matches = [c for c in careers if c["title"].lower() == t_lower or c["title"].lower() == t_lower + "s"]
    
    # 2. Substring / partial match in canonical titles
    partial_matches = [c for c in careers if t_lower in c["title"].lower() or any(w in c["title"].lower() for w in t_lower.split())]
    # Filter partial matches for relevance
    relevant_partials = []
    for c in partial_matches:
        ct_lower = c["title"].lower()
        if t_lower in ct_lower:
            relevant_partials.append(c)
        elif all(w in ct_lower for w in t_lower.split()):
            relevant_partials.append(c)

    # 3. Match in Alternate Titles (from Sample of Reported Titles.txt)
    alt_matches = []
    for soc, alts in alt_titles_by_soc.items():
        matching_alts = [a for a in alts if t_lower in a.lower()]
        if matching_alts:
            c_record = next((c for c in careers if c["soc_code"] == soc), None)
            if c_record:
                alt_matches.append((c_record["title"], matching_alts[:3]))

    target_results[target] = {
        "exact": [c["title"] for c in exact_matches],
        "relevant_canonical": [c["title"] for c in relevant_partials[:4]],
        "in_alt_titles": alt_matches[:3],
    }

for target, res in target_results.items():
    print(f"\nTarget: '{target}'")
    if res["exact"]:
        print(f"  EXACT MATCH: {res['exact']}")
    elif res["relevant_canonical"]:
        print(f"  EQUIVALENT CANONICAL TITLE: {res['relevant_canonical']}")
    else:
        print(f"  CANONICAL: Not found as canonical title")
    if res["in_alt_titles"]:
        print(f"  IN O*NET ALTERNATE TITLES: {res['in_alt_titles']}")
