import os
import sys
from pathlib import Path
import json
import re

BACKEND_DIR = Path(r"C:\Users\ABHISHEK\OneDrive\Documents\AI-Career-Councelor\AI-Personal-Career-Counselor\backend")
sys.path.insert(0, str(BACKEND_DIR))
os.chdir(BACKEND_DIR)

from careers import CAREERS, ONET_CAREERS, CAREER_EXTENDED_INFO
from matcher import semantic_search

# Build unified dataset
unified = []
seen = set()

for c in CAREERS:
    seen.add(c["slug"])
    unified.append({
        "title": c["title"],
        "slug": c["slug"],
        "code": c.get("code", "IRC"),
        "field": c.get("field", "General"),
        "skills": c.get("skills", []),
        "software_tools": [],
        "alternate_titles": [],
        "summary": c.get("summary", ""),
        "description": c.get("summary", ""),
        "is_curated": True,
    })

for oc in ONET_CAREERS:
    if oc["slug"] not in seen:
        seen.add(oc["slug"])
        unified.append({
            "title": oc["title"],
            "slug": oc["slug"],
            "code": oc.get("riasec_code", "IRC"),
            "field": oc.get("field", "General"),
            "skills": oc.get("skills", []),
            "software_tools": oc.get("software_tools", []),
            "alternate_titles": oc.get("alternate_titles", []),
            "summary": oc.get("description", "")[:150] + ("..." if len(oc.get("description", "")) > 150 else ""),
            "description": oc.get("description", ""),
            "is_curated": False,
        })

print(f"Total unified careers: {len(unified)}")

# Stemming & synonym dictionary for common career queries
QUERY_SYNONYMS = {
    "acting": ["actor", "actors", "acting", "actress", "performer"],
    "actor": ["actor", "actors", "acting", "actress"],
    "actors": ["actor", "actors", "acting", "actress"],
    "biology": ["biologist", "biologists", "biological", "biology", "microbiologist"],
    "biologist": ["biologist", "biologists", "biological", "biology"],
    "psychology": ["psychologist", "psychologists", "psychological", "psychology"],
    "psychologist": ["psychologist", "psychologists", "psychological", "psychology"],
    "accounting": ["accountant", "accountants", "accounting", "auditor", "auditors", "auditing"],
    "accountant": ["accountant", "accountants", "accounting", "auditor"],
    "doctor": ["physician", "physicians", "doctor", "doctors", "medical doctor", "surgeon"],
    "physiotherapist": ["physical therapist", "physical therapists", "physiotherapist", "physiotherapists", "physiotherapy"],
    "film director": ["film director", "motion picture director", "director", "producers and directors", "filmmaker"],
    "legal researcher": ["legal researcher", "lawyer", "paralegal", "legal assistant", "judicial law clerk", "law clerk"],
    "frontend developer": ["frontend developer", "front end developer", "web developer", "web and digital interface designers", "ui developer"],
    "backend developer": ["backend developer", "back end developer", "software developer", "computer programmer", "database architect"],
    "architecture": ["architect", "architects", "architectural", "architecture", "landscape architect"],
}

def search_careers(q: str, field_filter: str = None, top_k: int = 10):
    if not q or not q.strip():
        return unified[:top_k]

    raw_q = q.strip()
    q_lower = raw_q.lower()
    clean_q = re.sub(r'[^a-z0-9\s-]', ' ', q_lower).strip()
    q_tokens = [t for t in clean_q.split() if t]

    # Gathering expanded tokens/stems
    synonyms = QUERY_SYNONYMS.get(q_lower, [])
    # Also check single tokens
    for t in q_tokens:
        if t in QUERY_SYNONYMS:
            synonyms.extend(QUERY_SYNONYMS[t])
    synonyms = list(set([s.lower() for s in synonyms]))

    is_explicit_teaching_query = any(w in q_lower for w in ["teacher", "professor", "teaching", "instructor", "faculty", "lecturer"])

    # Exact boundary regex for query
    exact_q_regex = re.compile(r'\b' + re.escape(clean_q) + r'\b', re.IGNORECASE) if clean_q else None
    token_regexes = [re.compile(r'\b' + re.escape(t) + r'\b', re.IGNORECASE) for t in q_tokens]

    scores: dict[str, float] = {}
    matched_aliases: dict[str, str] = {}
    career_by_slug = {c["slug"]: c for c in unified}

    # Keyword / Alias / Skill matching
    for c in unified:
        slug = c["slug"]
        if field_filter and field_filter.lower() != "all":
            if field_filter.lower() not in c.get("field", "").lower():
                continue

        score = 0.0
        title_clean = c["title"].lower()
        alts = c.get("alternate_titles", [])
        skills = [s.lower() for s in c.get("skills", [])]
        tools = [t.lower() for t in c.get("software_tools", [])]
        all_skills = skills + tools
        desc = c.get("description", "").lower()

        # 1. Exact canonical title match
        if title_clean == clean_q or title_clean == q_lower:
            score += 150.0

        # 2. Canonical title contains exact phrase boundary
        elif exact_q_regex and exact_q_regex.search(c["title"]):
            score += 100.0

        # 3. Canonical title contains all query tokens
        elif token_regexes and all(rgx.search(c["title"]) for rgx in token_regexes):
            score += 80.0

        # 4. Synonym match on canonical title
        syn_matched = False
        for syn in synonyms:
            syn_regex = re.compile(r'\b' + re.escape(syn) + r'\b', re.IGNORECASE)
            if syn_regex.search(c["title"]):
                score += 85.0
                syn_matched = True
                break

        # 5. Alternate titles matching
        best_alt_match = None
        best_alt_score = 0.0
        for at in alts:
            at_lower = at.lower()
            if at_lower == clean_q or at_lower == q_lower:
                if 130.0 > best_alt_score:
                    best_alt_score = 130.0
                    best_alt_match = at
            elif exact_q_regex and exact_q_regex.search(at):
                if 95.0 > best_alt_score:
                    best_alt_score = 95.0
                    best_alt_match = at
            elif token_regexes and len(token_regexes) > 1 and all(rgx.search(at) for rgx in token_regexes):
                if 80.0 > best_alt_score:
                    best_alt_score = 80.0
                    best_alt_match = at
            else:
                for syn in synonyms:
                    syn_regex = re.compile(r'\b' + re.escape(syn) + r'\b', re.IGNORECASE)
                    if syn_regex.search(at):
                        if 75.0 > best_alt_score:
                            best_alt_score = 75.0
                            best_alt_match = at

        if best_alt_score > 0:
            score += best_alt_score
            matched_aliases[slug] = best_alt_match

        # 6. Skills & Software tools exact word-boundary match
        for s in all_skills:
            if exact_q_regex and exact_q_regex.search(s):
                score += 35.0
                break
            elif any(rgx.search(s) for rgx in token_regexes):
                score += 20.0
                break

        # 7. Summary / Description match
        if exact_q_regex and exact_q_regex.search(desc):
            score += 15.0

        # Teacher demotion if not explicitly searching for teaching roles
        if not is_explicit_teaching_query and ("teachers, postsecondary" in title_clean or "postsecondary teachers" in title_clean):
            score -= 100.0

        if score > 0:
            scores[slug] = score

    # Semantic search integration
    if len(clean_q) >= 3:
        try:
            sem_results = semantic_search(raw_q, top_k=25, filter_field=field_filter if field_filter and field_filter.lower() != "all" else None)
            for sr in sem_results:
                s_slug = sr.get("slug")
                sim = sr.get("similarity", 0.0)
                if s_slug in career_by_slug:
                    sem_boost = sim * 50.0  # e.g. 0.50 sim adds +25 pts
                    scores[s_slug] = scores.get(s_slug, 0.0) + sem_boost
        except Exception as e:
            print(f"Semantic search error: {e}")

    # Rank results
    sorted_slugs = sorted(scores.keys(), key=lambda s: scores[s], reverse=True)
    results = []
    for s in sorted_slugs[:top_k]:
        item = dict(career_by_slug[s])
        item["search_score"] = round(scores[s], 2)
        if s in matched_aliases:
            item["matched_alias"] = matched_aliases[s]
        results.append(item)

    return results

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

print("\n" + "="*80)
print("BENCHMARK TEST: HYBRID CAREER EXPLORER SEARCH (13 QUERIES)")
print("="*80)

for q in test_queries:
    res = search_careers(q, top_k=5)
    print(f"\nQUERY: '{q}' (Found {len(res)} results)")
    if not res:
        print("  [FAILED] No results found!")
    for idx, r in enumerate(res, start=1):
        alias_str = f" [Matched Alias: {r.get('matched_alias')}]" if 'matched_alias' in r else ""
        print(f"  {idx}. {r['title']} ({r['field']}) — Score: {r['search_score']}{alias_str}")
