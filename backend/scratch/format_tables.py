import json

with open('C:/Users/ABHISHEK/OneDrive/Documents/AI-Career-Councelor/AI-Personal-Career-Counselor/backend/scratch/phase6_audit_full_results.json', encoding='utf-8') as f:
    d = json.load(f)

print("### AUDIT A COMPARISON TABLE")
print("| Profile | Declared Goals | Top 1 Recommendation | Score | Relation Label | Eligible Now | Target Career Findings |")
print("|---|---|---|---|---|---|---|")
for p in d['audit_a']:
    top1 = p['top3'][0]
    tfs = []
    for tf in p['target_findings']:
        sc = f"{tf['score']:.4f}" if tf['score'] is not None else "N/A"
        tfs.append(f"{tf['target_title']} (#{tf['rank']}, {sc}, {tf['relation_label']})")
    tf_str = "; ".join(tfs)
    print(f"| **{p['profile_name']}** | {', '.join(p['declared_goals'])} | {top1['title']} | {top1['score']:.4f} | `{top1['relation']}` ({top1['relation_label']}) | `{top1['eligible_now']}` | {tf_str} |")

print("\n### AUDIT F DOMAIN COVERAGE")
print("| Academic & Industry Domain | Career Count | With Software Tools | Domain Competencies | Sample Careers |")
print("|---|---|---|---|---|")
for dom, stats in d['audit_f'].items():
    samples = ", ".join(stats['sample_careers'][:2])
    print(f"| {dom} | {stats['count']} | {stats['careers_with_software_tools']} | {stats['careers_with_domain_competencies']} | {samples} |")
