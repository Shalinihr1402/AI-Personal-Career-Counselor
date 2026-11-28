import json

with open('C:/Users/ABHISHEK/OneDrive/Documents/AI-Career-Councelor/AI-Personal-Career-Counselor/backend/scratch/phase6_audit_full_results.json', encoding='utf-8') as f:
    d = json.load(f)

print("=" * 90)
print("AUDIT A: 8 CANONICAL CROSS-DOMAIN PROFILES")
print("=" * 90)
for p in d['audit_a']:
    print(f"\nProfile: {p['profile_name']}")
    print(f"Declared Goals: {p['declared_goals']}")
    print("Top 5 Recommendations:")
    for r in p['top3']:
        print(f"  #{r['rank']} {r['title']} | Score: {r['score']:.4f} | Relation: {r['relation']} ({r['relation_label']}) | EligibleNow: {r['eligible_now']}")
    print("Target Careers Evaluated:")
    for tf in p['target_findings']:
        bd = tf.get('breakdown') or {}
        print(f"  * {tf['target_title']}: Rank #{tf['rank']} | Score: {tf['score']} | Goal: {bd.get('goal_score')} | Relation: {tf['relation']} ({tf['relation_label']})")

print("\n" + "=" * 90)
print("AUDIT C: SKILL RELEVANCE EDGE CASES (DENOMINATOR SCOPING)")
print("=" * 90)
for c in d['audit_c']:
    tw = c['target_web_eval']
    eng = c['engineering_eval']
    print(f"Case {c['case_id']}: Skills={c['student_skills']} | Projects={c['has_projects']}")
    print(f"  -> Target Web: Score={tw['score']} | Matched={tw['matched_skills']} | Reason: {tw['reason']}")
    print(f"  -> Legacy Eng: Score={eng['score']} | Matched={eng['matched_skills']} | Reason: {eng['reason']}")

print("\n" + "=" * 90)
print("AUDIT B: CONTROLLED EXPERIMENTS (MCA -> Psychology sample)")
print("=" * 90)
mca_b = d['audit_b'].get('MCA -> Psychology', {})
for exp_id, exp_data in mca_b.items():
    print(f"\nExperiment: {exp_id} ({exp_data['description']})")
    for r in exp_data['top3']:
        bd = r.get('breakdown') or {}
        print(f"  #{r['rank']} {r['title']} | Score: {r['score']:.4f} | Rel: {r['relation']} | Status: {r['status']} | Goal: {bd.get('goal_score')}")

print("\n" + "=" * 90)
print("AUDIT E: STATUTORY VS NON-STATUTORY CAREERS (LICENSING ACTS)")
print("=" * 90)
for item in d['audit_e']:
    bcom = item['bcom_evaluation']
    no_edu = item['no_edu_evaluation']
    print(f"Career: {item['career_title']}")
    print(f"  B.Com  -> Regulated: {bcom['is_statutory_regulated']} | Act: {bcom['statutory_act']} | Status: {bcom['eligibility_status']} | EligibleNow: {bcom['eligible_now']}")
    print(f"  No Edu -> Status: {no_edu['eligibility_status']} | EligibleNow: {no_edu['eligible_now']}")
