import sys, os, json
sys.path.insert(0, r"C:\Users\ABHISHEK\OneDrive\Documents\AI-Career-Councelor\AI-Personal-Career-Counselor\backend")
from matcher import hybrid_career_match, compute_goal_alignment, compute_interest_alignment, compute_smooth_riasec, compute_skill_project_evidence, build_semantic_query
from education_classifier import classify_education
from career_knowledge_base import check_career_eligibility

student = {
    "education": "MCA",
    "interests": ["Artificial Intelligence", "problem-solving", "programming"],
    "resume_skills": ["Python", "SQL", "machine learning"],
    "projects": [
        {"name": "AI-based Application", "technologies": ["Python", "machine learning"]},
        {"name": "Web Development Project", "technologies": ["Python", "SQL"]}
    ],
    "career_goals": "AI/ML Software Engineer",
    "riasec_scores": {"R": 60, "I": 85, "A": 40, "S": 35, "E": 30, "C": 70},
    "know_me": {"career_goals": "AI/ML Software Engineer", "core_values": "Innovation, Problem Solving"}
}

# 1. Classify education
classified_edu = classify_education("MCA")
print(f"Classified Education: Level={classified_edu.level}, Domain={classified_edu.domain}, Name={classified_edu.qualification_name}")

# 2. Run hybrid career match
matches = hybrid_career_match(
    riasec_scores=student["riasec_scores"],
    interests=student["interests"],
    resume_skills=student["resume_skills"],
    know_me=student["know_me"],
    free_text="Student with MCA degree focusing on AI/ML Software Engineering",
    career_goals=student["career_goals"],
    projects=student["projects"],
    education_level=student["education"],
    limit=5
)

print("\nTop 5 Hybrid Matches:")
for idx, m in enumerate(matches, 1):
    elig = check_career_eligibility(m["slug"], classified_edu)
    print(f"\n{idx}. {m['title']} (SOC: {m['soc_code']}, Slug: {m['slug']})")
    print(f"   Score: {m['score']} | Match Level: {m['match_level']}")
    print(f"   Why: {m['why_it_fits']}")
    print(f"   Matched Skills: {m['matched_skills']}")
    print(f"   Matched Projects: {m['matched_projects']}")
    print(f"   Eligibility: {elig.eligibility_type} (Eligible: {elig.is_eligible}) - Reason: {elig.reason}")
