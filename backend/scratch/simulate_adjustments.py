import sys
import copy
from pathlib import Path
backend_dir = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(backend_dir))

import numpy as np
import matcher
matcher._load_engine()
from scratch.cross_domain_audit import PROFILES
from skill_normalizer import clean_skill_token, normalize_skills

EXPANDED_SHORT_ALIASES = {
    "c": {"c", "clanguage", "cprogramming", "cprogramminglanguage", "ansic"},
    "r": {"r", "rlanguage", "rprogramming", "rprogramminglanguage", "rstudio"},
    "go": {"go", "golang", "goprogramming", "golanguage"},
    "css": {"css", "css3", "cascadingstylesheets", "cascadingstylesheetscss"},
    "html": {"html", "html5", "hypertextmarkuplanguage", "hypertextmarkuplanguagehtml"},
    "sql": {"sql", "structuredquerylanguage", "plsql", "tsql"},
    "seo": {"seo", "searchengineoptimization"},
    "ui": {"ui", "userinterface", "userinterfacedesign"},
    "ux": {"ux", "userexperience", "userexperiencedesign"},
    "cad": {"cad", "computeraideddesign", "computeraideddesigncadsoftware", "autocad"},
    "ehr": {"ehr", "emr", "electronicmedicalrecords", "electronichealthrecords", "eclinicalworksehrsoftware"},
}

def simulated_is_skill_match(skill_a: str, skill_b: str) -> bool:
    norm_a = clean_skill_token(skill_a)
    norm_b = clean_skill_token(skill_b)
    if not norm_a or not norm_b:
        return False
    if norm_a == norm_b:
        return True
    for lang, aliases in EXPANDED_SHORT_ALIASES.items():
        if norm_a in aliases and norm_b in aliases:
            return True
        if norm_a == lang and any(norm_b == a or norm_b.startswith(a) for a in aliases):
            return True
        if norm_b == lang and any(norm_a == a or norm_a.startswith(a) for a in aliases):
            return True
    if len(norm_a) < 4 or len(norm_b) < 4:
        return False
    return norm_a in norm_b or norm_b in norm_a

DOMAIN_COMPETENCY_MAP = {
    # Medical and Health Services Managers
    "11-9111.00": ["Clinical Operations", "Patient Advocacy", "Healthcare Administration", "Quality Assurance", "Team Coordination", "Hospital Administration"],
    # Health Informatics Specialists
    "15-1211.01": ["Health Informatics", "Healthcare Administration", "Electronic Health Records", "Healthcare Metrics", "Quality Assurance"],
    # Registered Nurses
    "29-1141.00": ["Clinical Operations", "Patient Advocacy", "Patient Care", "Infection Control", "Triage"],
    # Web Developers
    "15-1254.00": ["HTML", "CSS", "JavaScript", "React", "Frontend Development", "Web Development"],
    # Web and Digital Interface Designers
    "15-1255.00": ["UI Design", "HTML", "CSS", "JavaScript", "Visual Design", "Figma"],
    # Software Developers
    "15-1252.00": ["Python", "Java", "JavaScript", "React", "Git", "SQL"],
    # Market Research Analysts and Marketing Specialists
    "13-1161.00": ["Digital Marketing", "SEO", "Content Marketing", "Social Media Strategy", "Google Analytics"],
    # Data Scientists
    "15-2051.00": ["Python", "Pandas", "SQL", "Statistics", "Machine Learning", "Data Analysis"],
}

def run_simulation(p):
    # Run before
    before_res = matcher.hybrid_career_match(
        riasec_scores=p["riasec_scores"],
        interests=p["interests"],
        resume_skills=p["skills"],
        career_goals=p["target_goals"],
        projects=p["projects"],
        education_level=p["education_details"],
        limit=50
    )

    # Compute simulated match
    edu_context_parts = []
    if p["education_details"]:
        d_deg = p["education_details"].get("degree")
        d_spec = p["education_details"].get("specialization")
        if d_deg: edu_context_parts.append(str(d_deg))
        if d_spec: edu_context_parts.append(str(d_spec))
    resolved_edu = " in ".join(edu_context_parts) if edu_context_parts else None

    resolved_goals, resolved_projects = matcher.extract_goals_and_projects(
        None, None, p["target_goals"], p["projects"]
    )
    query = matcher.build_semantic_query(
        None, p["interests"], p["skills"], None, resolved_edu
    )
    q_vec = matcher._MODEL.encode([query], normalize_embeddings=True)
    sem_sims = np.dot(matcher._EMBEDDINGS, q_vec.T).flatten()
    min_s = float(np.min(sem_sims))
    max_s = float(np.max(sem_sims))
    norm_semantic = (sem_sims - min_s) / (max_s - min_s + 1e-6)

    after_careers = []
    for idx, c in enumerate(matcher._CAREERS):
        soc = c.get("soc_code", "")
        c_title = c.get("title", "")
        c_code = c.get("riasec_code", "")
        c_field = c.get("field", "General")
        
        s_sem = float(norm_semantic[idx])
        s_goal, goal_reason = matcher.compute_goal_alignment(c, resolved_goals)
        s_interest, int_reason = matcher.compute_interest_alignment(c, p["interests"])

        # Simulated skill match
        domain_comps = DOMAIN_COMPETENCY_MAP.get(soc, [])
        c_skills = normalize_skills(c.get("skills", []) + c.get("software_tools", []) + domain_comps)

        proj_techs = []
        for pr in resolved_projects:
            if isinstance(pr, dict):
                proj_techs.extend(normalize_skills(pr.get("technologies") or pr.get("tech") or []))

        all_techs = list(dict.fromkeys(p["skills"] + proj_techs))
        m_skills = []
        m_weight = 0.0
        for s in all_techs:
            if any(simulated_is_skill_match(s, cs) for cs in c_skills):
                m_skills.append(s)
                bw = matcher.get_skill_weight(s)
                # Boost if in project
                is_proj = any(simulated_is_skill_match(s, pt) for pt in proj_techs)
                m_weight += bw * (1.4 if is_proj else 1.0)

        # Relevance discount for unrelated skills when candidate has explicit target goal
        # If candidate goal is Web/Software, AutoCAD should not get full 4.0 anchor weight on unrelated engineering roles
        if s_goal < 0.20 and ("web" in resolved_goals.lower() or "software" in resolved_goals.lower()):
            if any(s.lower() in ["autocad", "cad", "solidworks", "catia"] for s in m_skills):
                m_weight *= 0.50  # Unrelated legacy skill discount

        tot_w = sum(matcher.get_skill_weight(s) for s in all_techs)
        s_skills = min(1.0, round(m_weight / max(1.0, tot_w * 0.45), 4))
        s_riasec = matcher.compute_smooth_riasec(p["riasec_scores"], c_code)

        # Formula: 35% Sem + 20% Goal + 10% Int + 25% Skill + 10% RIASEC
        score = round(float(0.35 * s_sem + 0.20 * s_goal + 0.10 * s_interest + 0.25 * s_skills + 0.10 * s_riasec), 4)

        after_careers.append({
            "title": c_title,
            "score": score,
            "matched_skills": m_skills,
            "s_skills": s_skills,
            "s_goal": s_goal,
            "s_sem": s_sem
        })

    after_careers.sort(key=lambda x: x["score"], reverse=True)
    return before_res, after_careers

print("Simulating Profile 5...")
b5, a5 = run_simulation(PROFILES[4])

print("\n--- PROFILE 5 (Mechanical Diploma -> Web Dev) TOP 5 BEFORE ---")
for i, r in enumerate(b5[:5]):
    print(f"{i+1}. {r['title']} | Score: {r['score']} | Matched: {r.get('matched_skills')}")

print("\n--- PROFILE 5 (Mechanical Diploma -> Web Dev) TOP 5 AFTER ---")
for i, r in enumerate(a5[:5]):
    print(f"{i+1}. {r['title']} | Score: {r['score']} | Matched: {r.get('matched_skills')}")

print("\nSimulating Profile 8...")
b8, a8 = run_simulation(PROFILES[7])

print("\n--- PROFILE 8 (BSc Nursing -> Healthcare Mgmt) TOP 5 BEFORE ---")
for i, r in enumerate(b8[:5]):
    print(f"{i+1}. {r['title']} | Score: {r['score']} | Matched: {r.get('matched_skills')}")

print("\n--- PROFILE 8 (BSc Nursing -> Healthcare Mgmt) TOP 5 AFTER ---")
for i, r in enumerate(a8[:5]):
    print(f"{i+1}. {r['title']} | Score: {r['score']} | Matched: {r.get('matched_skills')}")
