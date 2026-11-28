"""
Analyzes cross_domain_audit_results.json to answer all 10 questions
and produce deep quantitative metrics across the 24 experiment runs.
"""

import json
from pathlib import Path

results_file = Path("C:/Users/ABHISHEK/OneDrive/Documents/AI-Career-Councelor/AI-Personal-Career-Counselor/backend/scratch/cross_domain_audit_results.json")
with open(results_file, "r", encoding="utf-8") as f:
    data = json.load(f)

print("=" * 80)
print("CROSS-DOMAIN EXPERIMENTAL AUDIT ANALYSIS")
print("=" * 80)

for p_id, p_data in data.items():
    print(f"\n=======================================================")
    print(f"PROFILE: {p_data['profile_name']}")
    print(f"Education: {p_data['education']}")
    print(f"Target Goals: {p_data['target_goals']}")
    print(f"Interests: {p_data['interests']}")
    print(f"Skills: {p_data['skills'][:4]}...")
    print(f"=======================================================")

    for exp_key in ["A", "B", "C"]:
        exp = p_data["experiments"][exp_key]
        print(f"\n--- Experiment {exp_key}: {exp['description']} ---")
        print(f"{'Rk':<3} {'Career Title':<38} {'Score':<7} {'Lvl':<12} {'Sem':<6} {'Goal':<6} {'Int':<6} {'Skl':<6} {'RIA':<6} {'Pen':<5} {'Eligibility Status'}")
        print("-" * 110)
        for c in exp["top_10"]:
            comps = c["components"]
            print(f"{c['rank']:<3} {c['title'][:37]:<38} {c['final_score']:<7.4f} {c['match_level']:<12} {comps['s_sem_raw']:<6.3f} {comps['s_goal_raw']:<6.3f} {comps['s_int_raw']:<6.3f} {comps['s_skills_raw']:<6.3f} {comps['s_riasec_raw']:<6.3f} {comps['penalty']:<5.2f} {c['eligibility']['status']}")

print("\n" + "=" * 80)
print("DEEP DIVE ON SPECIFIC INVESTIGATION QUESTIONS")
print("=" * 80)

# Question 1 & 2 & 3: Does education dominate semantic retrieval? Do cross-domain careers appear?
print("\n--- Question 1, 2, 3: Domain Alignment of Top Recommendations in Exp A ---")
for p_id, p_data in data.items():
    expA_titles = [c["title"] for c in p_data["experiments"]["A"]["top_10"]]
    expB_titles = [c["title"] for c in p_data["experiments"]["B"]["top_10"]]
    expC_titles = [c["title"] for c in p_data["experiments"]["C"]["top_10"]]
    
    # Check overlap between Exp A and Exp B (how much does removing education change the top 10?)
    overlap_AB = len(set(expA_titles).intersection(set(expB_titles)))
    overlap_AC = len(set(expA_titles).intersection(set(expC_titles)))
    
    print(f"\n{p_data['profile_name']}:")
    print(f"  Exp A Top 3: {expA_titles[:3]}")
    print(f"  Exp B Top 3: {expB_titles[:3]}")
    print(f"  Exp C Top 3: {expC_titles[:3]}")
    print(f"  Exp A vs Exp B Overlap in Top 10: {overlap_AB}/10 careers")
    print(f"  Exp A vs Exp C Overlap in Top 10: {overlap_AC}/10 careers")

# Question 8: Eligibility Status vs is_eligible
print("\n--- Question 8: Logical Consistency of Eligibility Status & is_eligible ---")
inconsistencies = []
for p_id, p_data in data.items():
    for exp_key in ["A", "B", "C"]:
        for c in p_data["experiments"][exp_key]["top_10"]:
            status = c["eligibility"]["status"]
            is_elig = c["eligibility"]["is_eligible"]
            # Check if status contradicts is_eligible
            if status == "Eligible now" and not is_elig:
                inconsistencies.append((p_id, exp_key, c["title"], status, is_elig))
            if status == "Requirements to verify" and not is_elig:
                inconsistencies.append((p_id, exp_key, c["title"], status, is_elig))
print(f"Total logical inconsistencies found: {len(inconsistencies)}")

# Question 10: Explanations check
print("\n--- Question 10: Match Explanations in Exp A ---")
for p_id, p_data in data.items():
    top1 = p_data["experiments"]["A"]["top_10"][0]
    print(f"{p_data['profile_name']} -> #{top1['rank']} {top1['title']}")
    print(f"   Why it fits: {top1['why_it_fits']}")
    print(f"   Eligibility: [{top1['eligibility']['status']}] {top1['eligibility']['explanation'][:90]}...")
