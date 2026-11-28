import json

with open("C:/Users/ABHISHEK/OneDrive/Documents/AI-Career-Councelor/AI-Personal-Career-Counselor/backend/scratch/cross_domain_audit_results.json", "r", encoding="utf-8") as f:
    d = json.load(f)

for pid, pdata in d.items():
    print(f"\n=======================================================")
    print(f"PROFILE: {pdata['profile_name']}")
    print(f"Education: {pdata['education']}")
    print(f"Target Goals: {pdata['target_goals']}")
    print(f"Interests: {pdata['interests']}")
    print(f"=======================================================")
    for exp in ["A", "B", "C"]:
        print(f"\n--- Experiment {exp} ---")
        for c in pdata["experiments"][exp]["top_10"][:10]:
            comps = c["components"]
            print(f"#{c['rank']:<2} {c['title']:<38} | Score: {c['final_score']:<6.4f} ({c['match_level']:<14}) | Sem:{comps['s_sem_raw']:<5.3f} Goal:{comps['s_goal_raw']:<5.3f} Int:{comps['s_int_raw']:<5.3f} Skl:{comps['s_skills_raw']:<5.3f} RIA:{comps['s_riasec_raw']:<5.3f} | [{c['eligibility']['status']}]")
            print(f"    Why: {c['why_it_fits']}")
            print(f"    Pathway: {c['eligibility']['explanation'][:120]}")
            if c['eligibility']['bridge_steps']:
                print(f"    Bridge Steps: {c['eligibility']['bridge_steps'][:2]}")
