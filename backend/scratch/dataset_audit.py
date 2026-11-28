import json
import zipfile
import re
from pathlib import Path
from collections import Counter, defaultdict

BASE_DIR = Path(r"C:\Users\ABHISHEK\OneDrive\Documents\AI-Career-Councelor\AI-Personal-Career-Counselor\backend")
DATA_DIR = BASE_DIR / "data"
CAREERS_JSON = DATA_DIR / "onet_careers.json"
RAW_ZIP = DATA_DIR / "onet_raw.zip"

with open(CAREERS_JSON, "r", encoding="utf-8") as f:
    careers = json.load(f)

print(f"Total records in onet_careers.json: {len(careers)}")

# 1. Unique counts
soc_codes = [c.get("soc_code") for c in careers]
titles = [c.get("title") for c in careers]
slugs = [c.get("slug") for c in careers]
fields = [c.get("field") for c in careers]

print(f"Unique SOC codes: {len(set(soc_codes))}")
print(f"Unique Titles: {len(set(titles))}")
print(f"Unique Slugs: {len(set(slugs))}")
print(f"Unique Fields (Domains in JSON): {len(set(fields))}")

# Domain distribution
domain_counts = Counter(fields)
print("\n--- Domain ('field') Distribution ---")
for d, count in domain_counts.most_common():
    print(f"  {d}: {count}")

# SOC Major Family distribution (first 2 digits)
soc_families = Counter([c["soc_code"][:2] for c in careers if c.get("soc_code")])
print("\n--- SOC 2-Digit Major Family Distribution ---")
SOC_FAMILY_NAMES = {
    "11": "Management",
    "13": "Business & Financial Operations",
    "15": "Computer & Mathematical",
    "17": "Architecture & Engineering",
    "19": "Life, Physical & Social Science",
    "21": "Community & Social Service",
    "23": "Legal",
    "25": "Educational Instruction & Library",
    "27": "Arts, Design, Entertainment, Sports & Media",
    "29": "Healthcare Practitioners & Technical",
    "31": "Healthcare Support",
    "33": "Protective Service",
    "35": "Food Preparation & Serving Related",
    "37": "Building & Grounds Cleaning & Maintenance",
    "39": "Personal Care & Service",
    "41": "Sales & Related",
    "43": "Office & Administrative Support",
    "45": "Farming, Fishing & Forestry",
    "47": "Construction & Extraction",
    "49": "Installation, Maintenance & Repair",
    "51": "Production",
    "53": "Transportation & Material Moving",
}
for prefix, count in sorted(soc_families.items()):
    fname = SOC_FAMILY_NAMES.get(prefix, "Unknown")
    print(f"  SOC {prefix} ({fname}): {count}")

# 2. Missing/Incomplete fields
print("\n--- Incomplete/Missing Record Checks ---")
keys_to_check = ["soc_code", "title", "slug", "field", "education", "job_zone", "description", "riasec_code", "riasec_scores", "skills", "software_tools", "salary_inr", "day_to_day"]
missing_stats = defaultdict(int)
empty_lists = defaultdict(int)
for c in careers:
    for k in keys_to_check:
        val = c.get(k)
        if val is None or val == "":
            missing_stats[k] += 1
        elif isinstance(val, (list, dict)) and len(val) == 0:
            empty_lists[k] += 1

print("Missing/None/Empty string values:")
for k, v in missing_stats.items():
    print(f"  {k}: {v}")
print("Empty lists/dicts:")
for k, v in empty_lists.items():
    print(f"  {k}: {v}")

# 3. Check what's in onet_raw.zip
print("\n--- Raw files in onet_raw.zip ---")
with zipfile.ZipFile(RAW_ZIP, "r") as zf:
    names = zf.namelist()
    print(f"Total entries in ZIP: {len(names)}")
    txt_files = [n.split("/")[-1] for n in names if n.endswith(".txt")]
    print(f"Text files found ({len(txt_files)}):")
    for tf in sorted(txt_files):
        print(f"  - {tf}")
