import json
from pathlib import Path
from collections import Counter

CAT_PATH = Path(r"C:\Users\ABHISHEK\OneDrive\Documents\AI-Career-Councelor\AI-Personal-Career-Counselor\backend\data\karnataka_after_10th_pathways.json")
ONET_PATH = Path(r"C:\Users\ABHISHEK\OneDrive\Documents\AI-Career-Councelor\AI-Personal-Career-Counselor\backend\data\onet_careers.json")

with open(CAT_PATH, "r", encoding="utf-8") as f:
    cat = json.load(f)

with open(ONET_PATH, "r", encoding="utf-8") as f:
    onet = json.load(f)

onet_fields = {c.get("field") for c in onet if c.get("field")}

pathway_ids = {p["pathway_id"] for p in cat["pathways"]}
comb_ids = {c["pathway_id"] for c in cat["combinations_and_courses"]}
deg_ids = {d["id"] for d in cat["degree_programs"]}
qual_ids = {q["id"] for q in cat["professional_qualifications"]}
all_target_ids = comb_ids | deg_ids | qual_ids

print("=== KARNATAKA CATALOGUE VALIDATION REPORT ===")
print(f"Top-level pathways: {len(pathway_ids)}")
print(f"Combinations & Courses: {len(comb_ids)}")
print(f"Degree programs: {len(deg_ids)}")
print(f"Professional qualifications: {len(qual_ids)}")
print(f"Education transitions: {len(cat['education_transitions'])}")

# Check duplicates
assert len(pathway_ids) == len(cat["pathways"]), "Duplicate pathway_ids!"
assert len(comb_ids) == len(cat["combinations_and_courses"]), "Duplicate combination ids!"
assert len(deg_ids) == len(cat["degree_programs"]), "Duplicate degree ids!"
assert len(qual_ids) == len(cat["professional_qualifications"]), "Duplicate qual ids!"

# Check parent_pathway_id and required fields
required_comb_fields = [
    "pathway_id", "parent_pathway_id", "course_or_stream_name", "entry_qualification",
    "subjects_or_specialization", "duration", "eligibility_requirements",
    "possible_next_qualifications", "related_future_career_families",
    "official_source_url", "verification_date", "applicable_academic_year", "verification_status"
]

missing_field_issues = []
dangling_next_refs = []
dangling_career_families = []
unverified_summary = []

for c in cat["combinations_and_courses"]:
    pid = c["pathway_id"]
    for rf in required_comb_fields:
        if rf not in c or c[rf] in (None, ""):
            missing_field_issues.append((pid, rf))
    if c["parent_pathway_id"] not in pathway_ids:
        missing_field_issues.append((pid, f"invalid parent_pathway_id: {c['parent_pathway_id']}"))
    for nq in c["possible_next_qualifications"]:
        if nq not in all_target_ids:
            dangling_next_refs.append((pid, nq))
    for cf in c["related_future_career_families"]:
        if cf not in onet_fields:
            dangling_career_families.append((pid, cf))
    unv = c["eligibility_requirements"].get("unverified_items", [])
    if unv or c["verification_status"] != "verified_official":
        unverified_summary.append((pid, c["verification_status"], unv))

dangling_trans = []
for t in cat["education_transitions"]:
    if t["from_entity_id"] != "sslc_10th" and t["from_entity_id"] not in all_target_ids:
        dangling_trans.append((t["id"], "from", t["from_entity_id"]))
    if t["to_entity_id"] not in all_target_ids:
        dangling_trans.append((t["id"], "to", t["to_entity_id"]))

print("Missing required fields:", len(missing_field_issues), missing_field_issues)
print("Dangling possible_next_qualifications:", len(dangling_next_refs), sorted(set(x[1] for x in dangling_next_refs)))
print("Dangling career families (not in O*NET fields):", len(dangling_career_families), dangling_career_families)
print("Dangling transition refs:", len(dangling_trans), dangling_trans)
print("Category breakdown:", dict(Counter(c["category"] for c in cat["combinations_and_courses"])))
print("Verification status breakdown:", dict(Counter(c["verification_status"] for c in cat["combinations_and_courses"])))
print("Records with institutional availability / unverified notes:", len(unverified_summary))
print("All combination IDs:", [c["pathway_id"] for c in cat["combinations_and_courses"]])
print("Dangling refs detailed:", dangling_next_refs)
