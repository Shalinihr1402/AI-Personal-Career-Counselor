import json
from pathlib import Path
from collections import defaultdict

with open(r"C:\Users\ABHISHEK\OneDrive\Documents\AI-Career-Councelor\AI-Personal-Career-Counselor\backend\data\onet_careers.json", encoding="utf-8") as f:
    careers = json.load(f)

by_field = defaultdict(list)
for c in careers:
    by_field[c.get("field", "General")].append((c["title"], c["slug"], c.get("soc_code"), c.get("job_zone"), c.get("education")))

for field in sorted(by_field):
    print(f"{field} ({len(by_field[field])}): {[x[0] for x in by_field[field][:5]]}")
