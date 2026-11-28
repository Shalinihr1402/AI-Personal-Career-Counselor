import json

with open(r'C:\Users\ABHISHEK\OneDrive\Documents\AI-Career-Councelor\AI-Personal-Career-Counselor\backend\scratch\phase6_audit_full_results.json', 'r', encoding='utf-8') as f:
    d = json.load(f)

print("=" * 80)
print("AUDIT A: EXACT CAREER GOAL VALIDATION SUMMARY")
print("=" * 80)
for item in d['audit_a']:
    print(f"\nProfile: {item['profile_name']}")
    print(f"  Declared Goals: {item['declared_goals']}")
    t1 = item['top3'][0]
    print(f"  Top #1 Recommendation: {t1['title']} | Score: {t1['score']} | Rel: {t1['relation']} ({t1['relation_label']}) | Status: {t1['eligibility_status']}")
    for t in item['target_findings']:
        print(f"    Target: '{t['target_title']}' -> Rank: {t['rank']} | Score: {t['score']} | Rel: {t['relation']} ({t['relation_label']})")
        if t['breakdown']:
            b = t['breakdown']
            print(f"      Breakdown: sem={b.get('semantic')}, goal={b.get('goal')}, int={b.get('interest')}, skills={b.get('skills')}, riasec={b.get('riasec')}")

print("\n" + "=" * 80)
print("AUDIT C: SKILL RELEVANCE EDGE CASES (DENOMINATOR SCOPING & PROJECTS)")
print("=" * 80)
for c in d['audit_c']:
    print(f"\nCase: {c['case_id']}")
    print(f"  Input Skills: {c['student_skills']} | Has Projects: {c['has_projects']}")
    tw = c['target_web_eval']
    te = c['engineering_eval']
    print(f"  -> Target (Web Developers): Score={tw['score']} | Matched={tw['matched_skills']} | Projs={tw['matched_projects']}")
    print(f"     Reason: {tw['reason']}")
    print(f"  -> Legacy (Mechanical Engineers): Score={te['score']} | Matched={te['matched_skills']} | Projs={te['matched_projects']}")
    print(f"     Reason: {te['reason']}")

print("\n" + "=" * 80)
print("AUDIT B: CONTROLLED EXPERIMENT RANKING AND SENSITIVITY")
print("=" * 80)
for p_name, exps in d['audit_b'].items():
    print(f"\nProfile: {p_name}")
    for exp_id, exp_data in exps.items():
        t1 = exp_data['top3'][0]
        print(f"  {exp_id} ({exp_data['description']}):")
        print(f"    #1: {t1['title']} (Score: {t1['score']}, Status: {t1['status']})")

print("\n" + "=" * 80)
print("AUDIT F: CROSS-DOMAIN DATASET COVERAGE (14 DOMAINS)")
print("=" * 80)
for dom, stats in d['audit_f'].items():
    print(f"Domain: {dom:35} | Total: {stats['count']:3} | Has Tools: {stats['careers_with_software_tools']:3} | Has Domain Comps: {stats['careers_with_domain_competencies']:3}")
    print(f"   Sample: {', '.join(stats['sample_careers'])}")
