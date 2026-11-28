import json
import numpy as np
from pathlib import Path

DATA_DIR = Path(r"C:\Users\ABHISHEK\OneDrive\Documents\AI-Career-Councelor\AI-Personal-Career-Counselor\backend\data")

careers_path = DATA_DIR / "onet_careers.json"
index_path = DATA_DIR / "career_index.json"
embeddings_path = DATA_DIR / "career_embeddings.npy"

with open(careers_path, "r", encoding="utf-8") as f:
    careers = json.load(f)

with open(index_path, "r", encoding="utf-8") as f:
    index = json.load(f)

embeddings = np.load(embeddings_path)

print("=" * 70)
print("AUDIT: DATA CONSISTENCY & ALIGNMENT")
print("=" * 70)
print(f"Total Career Records in JSON: {len(careers)}")
print(f"Total Records in Index JSON: {len(index)}")
print(f"Embedding Matrix Shape: {embeddings.shape} (dtype: {embeddings.dtype})")

# Check 1-to-1 alignment
mismatches = []
for i in range(len(careers)):
    c = careers[i]
    idx_item = index[i]
    if c["soc_code"] != idx_item["soc_code"]:
        mismatches.append((i, "soc_code", c["soc_code"], idx_item["soc_code"]))
    if c["slug"] != idx_item["slug"]:
        mismatches.append((i, "slug", c["slug"], idx_item["slug"]))
    if c["title"] != idx_item["title"]:
        mismatches.append((i, "title", c["title"], idx_item["title"]))

print(f"Total Index Mismatches: {len(mismatches)}")
if mismatches:
    print("First 3 mismatches:", mismatches[:3])

# Check duplicates and missing fields
seen_socs = set()
dup_socs = set()
seen_slugs = set()
dup_slugs = set()

for c in careers:
    soc = c.get("soc_code")
    slug = c.get("slug")
    if soc in seen_socs:
        dup_socs.add(soc)
    seen_socs.add(soc)
    if slug in seen_slugs:
        dup_slugs.add(slug)
    seen_slugs.add(slug)

print(f"Duplicate SOC codes: {len(dup_socs)} ({list(dup_socs)[:5]})")
print(f"Duplicate Slugs: {len(dup_slugs)} ({list(dup_slugs)[:5]})")

# Check vector normalization
norms = np.linalg.norm(embeddings, axis=1)
print(f"Vector norm range: min={np.min(norms):.4f}, max={np.max(norms):.4f}, mean={np.mean(norms):.4f}")
