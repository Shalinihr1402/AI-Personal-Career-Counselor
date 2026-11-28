"""Career taxonomy + a deterministic RIASEC matcher.

This list is the single source of truth for career suggestions: it constrains
what the AI matcher is allowed to return, and it powers the rule-based
fallback when the AI is unavailable.
"""

import os
import json
import re

# code: 2-3 Holland letters, strongest first
CAREERS = [
    {"title": "Software Engineer", "code": "IRC", "field": "Technology",
     "skills": ["Programming", "Problem solving", "System design", "Debugging"],
     "summary": "Design, build and maintain software systems and applications."},
    {"title": "Frontend Developer", "code": "AIC", "field": "Technology",
     "skills": ["JavaScript", "UI implementation", "CSS", "Accessibility"],
     "summary": "Build the parts of web apps that people see and interact with."},
    {"title": "Machine Learning Engineer", "code": "IRC", "field": "Technology",
     "skills": ["Python", "ML frameworks", "Maths", "Data pipelines"],
     "summary": "Build and ship models that learn from data into real products."},
    {"title": "Data Analyst", "code": "CIE", "field": "Data",
     "skills": ["SQL", "Statistics", "Dashboards", "Storytelling"],
     "summary": "Turn raw data into clear answers that guide decisions."},
    {"title": "Data Scientist", "code": "ICA", "field": "Data",
     "skills": ["Python", "Statistics", "Machine learning", "Experiment design"],
     "summary": "Model complex data to predict outcomes and find insight."},
    {"title": "Business Analyst", "code": "CEI", "field": "Business",
     "skills": ["Requirements", "Process mapping", "Stakeholder management", "Documentation"],
     "summary": "Bridge business needs and technical teams with clear specs."},
    {"title": "Product Manager", "code": "ESC", "field": "Business",
     "skills": ["Prioritisation", "Communication", "Roadmapping", "User research"],
     "summary": "Decide what a product should do and why, then coordinate delivery."},
    {"title": "Project Manager", "code": "CES", "field": "Business",
     "skills": ["Planning", "Coordination", "Risk tracking", "Communication"],
     "summary": "Keep teams, timelines and budgets on track to deliver."},
    {"title": "UX Designer", "code": "ASI", "field": "Design",
     "skills": ["User research", "Wireframing", "Prototyping", "Usability testing"],
     "summary": "Shape how a product feels to use so it's clear and useful."},
    {"title": "UI / Visual Designer", "code": "AIC", "field": "Design",
     "skills": ["Visual design", "Typography", "Design tools", "Design systems"],
     "summary": "Craft the look, layout and polish of digital interfaces."},
    {"title": "Product Designer", "code": "ASI", "field": "Design",
     "skills": ["End-to-end design", "Prototyping", "Research", "Collaboration"],
     "summary": "Own a product's design from problem to shipped interface."},
    {"title": "Graphic Designer", "code": "ARC", "field": "Design",
     "skills": ["Layout", "Branding", "Illustration", "Design software"],
     "summary": "Create visuals for brands, print and digital media."},
    {"title": "Video / Motion Editor", "code": "ARI", "field": "Media",
     "skills": ["Editing", "Storytelling", "Motion graphics", "Editing software"],
     "summary": "Cut and craft footage into compelling video content."},
    {"title": "Content Writer", "code": "ASI", "field": "Media",
     "skills": ["Writing", "Research", "Editing", "SEO basics"],
     "summary": "Write clear, engaging articles, guides and web copy."},
    {"title": "Technical Writer", "code": "CIA", "field": "Media",
     "skills": ["Writing", "Information structure", "Technical grasp", "Editing"],
     "summary": "Explain complex products in documentation people can follow."},
    {"title": "Digital Marketer", "code": "EAS", "field": "Marketing",
     "skills": ["Campaigns", "Analytics", "Content", "Ads"],
     "summary": "Plan and run campaigns that bring in and keep customers."},
    {"title": "Social Media Manager", "code": "EAS", "field": "Marketing",
     "skills": ["Content planning", "Community", "Analytics", "Copywriting"],
     "summary": "Grow and engage an audience across social platforms."},
    {"title": "Sales Executive", "code": "ESC", "field": "Business",
     "skills": ["Persuasion", "Relationship building", "Negotiation", "Pipeline management"],
     "summary": "Find prospects, build trust and close deals."},
    {"title": "Customer Success Manager", "code": "SEC", "field": "Business",
     "skills": ["Relationship building", "Problem solving", "Product knowledge", "Communication"],
     "summary": "Help customers get lasting value from a product."},
    {"title": "HR Specialist", "code": "SEC", "field": "People",
     "skills": ["People processes", "Communication", "Empathy", "Policy"],
     "summary": "Support hiring, onboarding and the employee experience."},
    {"title": "Operations Manager", "code": "ECS", "field": "Business",
     "skills": ["Logistics", "Coordination", "Efficiency", "Process design"],
     "summary": "Keep the day-to-day machinery of a business running well."},
    {"title": "Financial Analyst", "code": "CIE", "field": "Finance",
     "skills": ["Financial modelling", "Excel", "Valuation", "Reporting"],
     "summary": "Analyse financial data to guide investment and budgets."},
    {"title": "Accountant", "code": "CIS", "field": "Finance",
     "skills": ["Bookkeeping", "Compliance", "Attention to detail", "Reporting"],
     "summary": "Track, reconcile and report an organisation's finances."},
    {"title": "Teacher / Trainer", "code": "SAE", "field": "Education",
     "skills": ["Explaining", "Curriculum design", "Patience", "Assessment"],
     "summary": "Help others learn skills and understand ideas."},
    {"title": "Research Scientist", "code": "IAR", "field": "Science",
     "skills": ["Experiment design", "Analysis", "Scientific writing", "Domain depth"],
     "summary": "Investigate open questions and publish new findings."},
    {"title": "Cybersecurity Analyst", "code": "ICR", "field": "Technology",
     "skills": ["Threat analysis", "Networking", "Tools", "Vigilance"],
     "summary": "Defend systems and data against attacks and misuse."},
    {"title": "DevOps / Cloud Engineer", "code": "RIC", "field": "Technology",
     "skills": ["Automation", "Cloud platforms", "Scripting", "Monitoring"],
     "summary": "Automate how software is built, deployed and run at scale."},
    {"title": "QA / Test Engineer", "code": "CIR", "field": "Technology",
     "skills": ["Test design", "Attention to detail", "Automation", "Bug reporting"],
     "summary": "Make sure software works before it reaches users."},
    {"title": "Network Engineer", "code": "RCI", "field": "Technology",
     "skills": ["Networking", "Hardware", "Troubleshooting", "Configuration"],
     "summary": "Design and maintain the networks that connect systems."},
    {"title": "Mechanical Engineer", "code": "RIC", "field": "Engineering",
     "skills": ["CAD", "Physics", "Problem solving", "Prototyping"],
     "summary": "Design machines, tools and mechanical systems."},
    {"title": "Civil Engineer", "code": "RIC", "field": "Engineering",
     "skills": ["Structures", "Planning", "Site work", "Standards"],
     "summary": "Design and oversee buildings, roads and infrastructure."},
    {"title": "Electrical Engineer", "code": "RIC", "field": "Engineering",
     "skills": ["Circuits", "Systems", "Maths", "Testing"],
     "summary": "Design electrical and electronic systems and devices."},
    {"title": "Architect", "code": "ARI", "field": "Design",
     "skills": ["Design", "Spatial reasoning", "CAD", "Building codes"],
     "summary": "Design buildings that are functional, safe and appealing."},
    {"title": "Nurse", "code": "SIC", "field": "Healthcare",
     "skills": ["Patient care", "Clinical procedures", "Communication", "Composure"],
     "summary": "Deliver hands-on care and support to patients."},
    {"title": "Pharmacist", "code": "CIS", "field": "Healthcare",
     "skills": ["Pharmacology", "Accuracy", "Counselling", "Compliance"],
     "summary": "Dispense medication safely and advise on its use."},
    {"title": "Lawyer", "code": "EIS", "field": "Legal",
     "skills": ["Argumentation", "Legal research", "Writing", "Negotiation"],
     "summary": "Advise clients and represent them within the law."},
    {"title": "Management Consultant", "code": "EIC", "field": "Business",
     "skills": ["Analysis", "Communication", "Structuring problems", "Presentation"],
     "summary": "Help organisations solve high-stakes business problems."},
    {"title": "Entrepreneur / Founder", "code": "EAI", "field": "Business",
     "skills": ["Vision", "Risk tolerance", "Execution", "Selling"],
     "summary": "Build a product and a business from nothing."},
    {"title": "Sports Coach", "code": "SRE", "field": "Sports",
     "skills": ["Coaching", "Training plans", "Motivation", "Performance analysis"],
     "summary": "Train athletes and teams to improve skills and results."},
    {"title": "Fitness Trainer", "code": "RSE", "field": "Sports",
     "skills": ["Exercise science", "Program design", "Client coaching", "Nutrition basics"],
     "summary": "Design workouts and guide clients toward their fitness goals."},
]


def slugify(title: str) -> str:
    s = title.lower().replace("/", " ").replace("&", "and")
    s = re.sub(r'[^a-z0-9\s-]', '', s)
    return re.sub(r'[\s-]+', '-', s).strip('-')


for c in CAREERS:
    c["slug"] = slugify(c["title"])

CAREER_TITLES = [c["title"] for c in CAREERS]
_TITLE_SET = set(CAREER_TITLES)

# rank weight for the user's 1st / 2nd / 3rd strongest dimension
_RANK_WEIGHT = [3, 2, 1]


def _expand_code(code: str) -> str:
    from riasec import DIM_LABEL

    return ", ".join(DIM_LABEL[c] for c in code if c in DIM_LABEL)


_MAX_RAW_MATCH = 3 + 2 + 1 + 2 + 1 + 1  # membership + positional + interest

_DEAL_BREAKER_CONFLICTS = {
    "Sitting alone debugging code all day": {"Software Engineer", "Machine Learning Engineer"},
    "Cold calling or aggressive selling": {"Digital Marketer", "Social Media Manager"},
    "Heavy abstract math & complex formulas": {"Machine Learning Engineer", "Data Scientist"},
    "Monotonous paperwork & repetitive routine": {"Data Analyst", "Business Analyst"},
}


def fallback_match(scores: dict, interests=None, deal_breakers=None, limit: int = 5) -> list:
    """Rule-based match: overlap between the user's top dimensions and each
    career's Holland code, weighted by position and boosted by declared
    interests, penalized by deal-breakers."""
    dims = sorted(scores, key=lambda d: -scores[d])
    top = dims[:3]
    weight = {d: _RANK_WEIGHT[i] for i, d in enumerate(top)}

    interest_fields = _interest_fields(interests or [])
    avoid_titles = set()
    if deal_breakers and isinstance(deal_breakers, list):
        for db in deal_breakers:
            avoid_titles |= _DEAL_BREAKER_CONFLICTS.get(db, set())

    ranked = []
    for career in CAREERS:
        # If this career clashes with an anti-goal deal breaker, heavily penalize or skip
        if career["title"] in avoid_titles:
            continue
        code = career["code"]
        raw = sum(weight.get(ch, 0) for ch in code)          # membership
        if top and code[:1] == top[0]:
            raw += 2                                          # same 1st letter
        if len(code) > 1 and len(top) > 1 and code[1] == top[1]:
            raw += 1                                          # same 2nd letter
        if career["field"] in interest_fields:
            raw += 1                                          # interest boost
        ranked.append((raw, career))

    ranked.sort(key=lambda pair: -pair[0])
    out = []
    for i, (raw, career) in enumerate(ranked[:limit]):
        score_val = round(float(raw / _MAX_RAW_MATCH), 4)
        match_level = "Strong Match" if score_val >= 0.72 else ("Good Match" if score_val >= 0.58 else "Exploratory Match")
        out.append({
            "title": career["title"],
            "slug": career["slug"],
            "score": score_val,
            "match_level": match_level,
            "why_it_fits": f"Fits your strengths in {_expand_code(''.join(top))}.",
            "day_to_day": career["summary"],
            "key_skills": career["skills"],
            "watch_outs": "Explore a day-in-the-life account before committing.",
        })
    return out


_INTEREST_TO_FIELDS = {
    "Coding & Tech": {"Technology", "Engineering"},
    "Design & Creativity": {"Design", "Media"},
    "Data & Numbers": {"Data", "Finance"},
    "Communication & People": {"People", "Education", "Business"},
    "Business & Management": {"Business", "Finance"},
    "Science & Research": {"Science", "Healthcare", "Engineering"},
    "Healthcare": {"Healthcare"},
    "Sports & Fitness": {"Sports"},
    "Writing & Content": {"Media"},
    "Public Speaking": {"Business", "Education", "Legal"},
}


def _interest_fields(interests: list) -> set:
    fields: set = set()
    for i in interests:
        fields |= _INTEREST_TO_FIELDS.get(i, set())
    return fields


def valid_titles() -> set:
    return set(_TITLE_SET)


CAREER_EXTENDED_INFO = {
    "software-engineer": {
        "salary_india": {"entry": "₹5 - ₹9 LPA", "mid": "₹14 - ₹24 LPA", "senior": "₹28 - ₹55+ LPA"},
        "day_in_the_life": [
            {"time": "9:30 AM", "activity": "Standup sync with product manager and developers on current sprint goals."},
            {"time": "10:15 AM", "activity": "Deep focus coding: building backend endpoints and optimizing database queries."},
            {"time": "2:00 PM", "activity": "Code reviews, reviewing pull requests, and debugging edge cases with the team."},
            {"time": "4:30 PM", "activity": "System design planning for an upcoming high-traffic microservice."},
        ],
        "pros": [
            "High salary potential and fast career progression in India and globally",
            "Strong remote and hybrid work opportunities",
            "Empowering feeling of building products used by millions of users",
        ],
        "cons": [
            "Sitting for long hours staring at computer screens",
            "Fast-changing tech stack requires continuous self-learning",
            "Debugging production issues under tight deadlines can be stressful",
        ],
        "learning_path": [
            "1. Master one programming language (Python, TypeScript, Java, or C++)",
            "2. Learn Data Structures, Algorithms, and clean code principles",
            "3. Build 2-3 full-stack projects connecting a frontend, backend, and database",
            "4. Master Git, Docker, and deployment on cloud platforms",
        ],
        "growth_outlook": "Very High (Expected 22% growth over the next 5 years)",
    },
    "frontend-developer": {
        "salary_india": {"entry": "₹4.5 - ₹8 LPA", "mid": "₹12 - ₹20 LPA", "senior": "₹24 - ₹45+ LPA"},
        "day_in_the_life": [
            {"time": "10:00 AM", "activity": "Review Figma design specs and collaborate with UI/UX designers."},
            {"time": "11:00 AM", "activity": "Build responsive, accessible user interfaces using React/Next.js and Tailwind."},
            {"time": "2:30 PM", "activity": "Integrate REST & GraphQL APIs and manage client-side state."},
            {"time": "4:30 PM", "activity": "Cross-browser testing, accessibility audits, and performance tuning."},
        ],
        "pros": [
            "Immediate visual feedback on everything you build",
            "High demand across tech startups and enterprise firms",
            "Great bridge between visual aesthetics and engineering logic",
        ],
        "cons": [
            "Browser quirks, responsive layout inconsistencies, and CSS debugging",
            "Very frequent framework churn (new tools constantly arriving)",
        ],
        "learning_path": [
            "1. Solid foundation in semantic HTML, modern CSS, and core JavaScript",
            "2. Master React or Next.js, state management, and modern component design",
            "3. Build responsive web apps with Tailwind CSS and API integrations",
        ],
        "growth_outlook": "High (Continued growth across web and mobile web platforms)",
    },
    "data-analyst": {
        "salary_india": {"entry": "₹4 - ₹7.5 LPA", "mid": "₹10 - ₹18 LPA", "senior": "₹20 - ₹35+ LPA"},
        "day_in_the_life": [
            {"time": "9:30 AM", "activity": "Monitor business dashboards and KPI anomaly alerts."},
            {"time": "11:00 AM", "activity": "Write SQL queries to join disparate tables and pull raw operational data."},
            {"time": "2:00 PM", "activity": "Clean data and build visualizations in PowerBI / Tableau / Python."},
            {"time": "4:00 PM", "activity": "Present findings to sales and product leads to guide business strategy."},
        ],
        "pros": [
            "High visibility with senior management and leadership",
            "Combines analytical number-crunching with visual storytelling",
            "Easier mathematical entry barrier compared to pure Machine Learning",
        ],
        "cons": [
            "A lot of time spent cleaning dirty or inconsistent data",
            "Ad-hoc requests from stakeholders demanding urgent reports",
        ],
        "learning_path": [
            "1. Master advanced SQL (joins, window functions, aggregations)",
            "2. Learn Python (Pandas) and Excel for data transformation",
            "3. Master Power BI or Tableau to build business dashboards",
        ],
        "growth_outlook": "High (Data-driven decision making is now mandatory across all industries)",
    },
    "ux-designer": {
        "salary_india": {"entry": "₹4.5 - ₹8 LPA", "mid": "₹12 - ₹20 LPA", "senior": "₹25 - ₹40+ LPA"},
        "day_in_the_life": [
            {"time": "10:00 AM", "activity": "Conduct 1-on-1 user interviews to understand customer pain points."},
            {"time": "11:30 AM", "activity": "Map user journeys, wireframes, and low-fidelity prototypes."},
            {"time": "2:30 PM", "activity": "Design high-fidelity interactive prototypes in Figma with design tokens."},
            {"time": "4:30 PM", "activity": "Design critique session with product managers and engineers."},
        ],
        "pros": [
            "Deeply creative and empathetic problem solving",
            "Does not require writing code (though tech understanding helps)",
            "Direct impact on how humans experience digital technology",
        ],
        "cons": [
            "Subjective feedback: everyone in the company has an opinion on design",
            "Continuous compromises between ideal user experience and technical constraints",
        ],
        "learning_path": [
            "1. Learn user research, information architecture, and usability testing",
            "2. Master Figma (auto-layout, components, prototyping)",
            "3. Create 2-3 end-to-end case studies showing problem-solving process",
        ],
        "growth_outlook": "High (Product differentiation now depends heavily on UX)",
    },
    "product-manager": {
        "salary_india": {"entry": "₹8 - ₹14 LPA", "mid": "₹18 - ₹30 LPA", "senior": "₹35 - ₹65+ LPA"},
        "day_in_the_life": [
            {"time": "9:30 AM", "activity": "Review user metrics, feature adoption, and customer feedback tickets."},
            {"time": "11:00 AM", "activity": "Write Product Requirement Documents (PRDs) for upcoming features."},
            {"time": "2:00 PM", "activity": "Sprint planning and backlog prioritization with engineering leads."},
            {"time": "4:00 PM", "activity": "Strategy sync with marketing and sales on go-to-market plans."},
        ],
        "pros": [
            "Acts as the 'mini-CEO' of the product feature set",
            "Exceptional compensation and leadership trajectory",
            "Broad exposure across business, technology, and design",
        ],
        "cons": [
            "High responsibility without direct authority over engineers",
            "Meeting-heavy schedule with continuous context switching",
        ],
        "learning_path": [
            "1. Understand software development lifecycle (Agile/Scrum)",
            "2. Learn user research, product metrics, and business economics",
            "3. Build tear-downs of popular apps and write sample PRDs",
        ],
        "growth_outlook": "Very High (Strategic tech leadership roles continue to expand)",
    },
    "machine-learning-engineer": {
        "salary_india": {"entry": "₹6 - ₹12 LPA", "mid": "₹18 - ₹32 LPA", "senior": "₹35 - ₹70+ LPA"},
        "day_in_the_life": [
            {"time": "10:00 AM", "activity": "Evaluate model training loss curves and validation metrics."},
            {"time": "11:30 AM", "activity": "Feature engineering and data pipeline preprocessing in Python."},
            {"time": "2:30 PM", "activity": "Fine-tuning models and optimizing inference latency for production."},
            {"time": "4:30 PM", "activity": "Collaborate with backend engineers to deploy models via APIs and Docker."},
        ],
        "pros": [
            "At the cutting edge of AI and technology innovation",
            "Top-tier compensation packages and global demand",
            "Solving problems that cannot be solved with traditional rule-based code",
        ],
        "cons": [
            "High mathematical and theoretical entry barrier (linear algebra, calculus, stats)",
            "Model training can be unpredictable; experiments often fail before succeeding",
        ],
        "learning_path": [
            "1. Strong programming in Python, NumPy, Pandas",
            "2. Math fundamentals (Linear Algebra, Probability, Calculus)",
            "3. Master PyTorch, Hugging Face, Scikit-Learn, and model deployment (FastAPI, Docker)",
        ],
        "growth_outlook": "Extremely High (AI revolution driving unprecedented hiring)",
    },
}


def _generate_default_extended(career: dict) -> dict:
    field = career.get("field", "General")
    if field in ("Technology", "Engineering"):
        salary = {"entry": "₹4.5 - ₹8 LPA", "mid": "₹12 - ₹20 LPA", "senior": "₹22 - ₹42+ LPA"}
    elif field in ("Business", "Finance"):
        salary = {"entry": "₹4.5 - ₹8 LPA", "mid": "₹11 - ₹19 LPA", "senior": "₹22 - ₹45+ LPA"}
    elif field in ("Design", "Media"):
        salary = {"entry": "₹3.5 - ₹6.5 LPA", "mid": "₹9 - ₹16 LPA", "senior": "₹18 - ₹32+ LPA"}
    else:
        salary = {"entry": "₹3.5 - ₹6 LPA", "mid": "₹8 - ₹15 LPA", "senior": "₹16 - ₹28+ LPA"}

    return {
        "salary_india": salary,
        "day_in_the_life": [
            {"time": "9:30 AM", "activity": f"Morning planning and reviewing priorities in {field}."},
            {"time": "11:00 AM", "activity": f"Core project work focusing on {', '.join(career.get('skills', [])[:2])}."},
            {"time": "2:30 PM", "activity": "Collaboration and status alignment with team members and stakeholders."},
            {"time": "4:30 PM", "activity": "Quality checks, documentation, and preparing deliverables."},
        ],
        "pros": [
            f"Strong relevance in the growing {field} sector",
            "Opportunity to master specialized, transferable domain skills",
            "Clear career advancement path from junior to leadership roles",
        ],
        "cons": [
            "Requires continuous commitment to skill upgrades and industry trends",
            "Balancing project deliverables with shifting priorities",
        ],
        "learning_path": [
            f"1. Build fundamental core knowledge in {career.get('skills', ['the domain'])[0]}",
            "2. Work on practical projects, internships, or open portfolio demonstrations",
            "3. Network with industry practitioners and acquire recognized certifications",
        ],
        "growth_outlook": "Healthy & Stable across domestic and multinational employers",
    }


_ONET_FILE = os.path.join(os.path.dirname(__file__), "data", "onet_careers.json")
ONET_CAREERS = []
ONET_BY_SLUG = {}
ONET_BY_TITLE = {}

if os.path.exists(_ONET_FILE):
    try:
        with open(_ONET_FILE, "r", encoding="utf-8") as f:
            ONET_CAREERS = json.load(f)
            for oc in ONET_CAREERS:
                ONET_BY_SLUG[oc["slug"]] = oc
                ONET_BY_TITLE[oc["title"].lower()] = oc
    except Exception as e:
        print(f"Warning: Failed to load onet_careers.json: {e}")


def get_career_by_slug(slug: str) -> dict | None:
    career = next((c for c in CAREERS if c["slug"] == slug), None)
    if career:
        ext = CAREER_EXTENDED_INFO.get(slug) or _generate_default_extended(career)
        return {**career, **ext}

    # Fallback to O*NET dataset (1,016 careers)
    occ = ONET_BY_SLUG.get(slug)
    if occ:
        skills = occ.get("skills", [])
        salary = occ.get("salary_inr", {})
        return {
            "title": occ["title"],
            "slug": occ["slug"],
            "code": occ.get("riasec_code", "IRC"),
            "field": occ.get("field", "General"),
            "job_zone": occ.get("job_zone", 4),
            "summary": occ.get("description", ""),
            "description": occ.get("description", ""),
            "alternate_titles": occ.get("alternate_titles", []),
            "education": occ.get("education", "Bachelor's Degree"),
            "skills": skills,
            "software_tools": occ.get("software_tools", []),
            "salary_india": {
                "entry": salary.get("fresher", "₹4.5 - ₹8 LPA"),
                "mid": salary.get("mid", "₹12 - ₹20 LPA"),
                "senior": salary.get("senior", "₹22 - ₹42+ LPA"),
            },
            "day_in_the_life": [
                {"time": "9:30 AM", "activity": f"Review morning priorities, briefs, and daily goals in {occ.get('field', 'the domain')}."},
                {"time": "11:00 AM", "activity": f"Deep core execution using {', '.join(skills[:2]) if skills else 'core techniques'}."},
                {"time": "2:30 PM", "activity": "Collaborate with cross-functional stakeholders and review project status."},
                {"time": "4:30 PM", "activity": "Validate deliverables, document results, and plan follow-ups for tomorrow."},
            ],
            "pros": occ.get("pros", [
                f"Strong career demand in {occ.get('field', 'this sector')}",
                "Intellectually stimulating problem solving daily",
                "Clear career progression to senior and leadership roles",
            ]),
            "cons": occ.get("cons", [
                "Requires continuous upskilling as industry practices evolve",
                "Demanding project deadlines and stakeholder management",
            ]),
            "learning_path": [
                f"1. Build strong foundational knowledge in {skills[0] if skills else 'core subjects'}",
                f"2. Master industry tools: {', '.join(occ.get('software_tools', skills)[:3])}",
                "3. Work on practical projects, build a public portfolio, and obtain industry-recognized credentials",
            ],
            "growth_outlook": "High & Expanding (Verified O*NET 31.0 Database)",
        }
    return None


def get_career_by_title(title: str) -> dict | None:
    career = next((c for c in CAREERS if c["title"].lower() == title.lower()), None)
    if career:
        return get_career_by_slug(career["slug"])
    occ = ONET_BY_TITLE.get(title.lower())
    if occ:
        return get_career_by_slug(occ["slug"])
    return None


def get_similar_careers(slug: str, limit: int = 4) -> list[dict]:
    """Find related careers sharing similar domain field, RIASEC codes, or skill overlap."""
    target = get_career_by_slug(slug)
    if not target:
        return []

    target_field = (target.get("field") or "").lower()
    target_code = set(target.get("code") or target.get("riasec_code") or "")
    target_skills = set(s.lower() for s in target.get("skills", []))

    candidates = []

    # 1. Search in curated CAREERS
    for c in CAREERS:
        if c["slug"] == slug:
            continue
        c_code = set(c.get("code", ""))
        c_field = (c.get("field") or "").lower()
        score = 0
        if target_field and (target_field in c_field or c_field in target_field):
            score += 4
        score += len(target_code.intersection(c_code)) * 1.5
        c_skills = set(s.lower() for s in c.get("skills", []))
        score += len(target_skills.intersection(c_skills)) * 0.5

        salary = c.get("salary_india")
        if not salary:
            ext = CAREER_EXTENDED_INFO.get(c["slug"])
            salary = ext.get("salary_india") if ext else None
        if not salary:
            salary = {"entry": "₹4.5 - ₹8 LPA", "mid": "₹12 - ₹20 LPA", "senior": "₹22 - ₹42+ LPA"}

        candidates.append({
            "score": score,
            "title": c["title"],
            "slug": c["slug"],
            "code": c.get("code", "IRC"),
            "field": c.get("field", "General"),
            "summary": c.get("summary", ""),
            "skills": c.get("skills", [])[:3],
            "salary_india": salary,
        })

    # 2. Search in ONET_CAREERS
    seen_slugs = {c["slug"] for c in candidates}
    seen_slugs.add(slug)
    for oc in ONET_CAREERS:
        if oc["slug"] in seen_slugs:
            continue
        c_code = set(oc.get("riasec_code", ""))
        c_field = (oc.get("field") or "").lower()
        score = 0
        if target_field and (target_field in c_field or c_field in target_field):
            score += 4
        score += len(target_code.intersection(c_code)) * 1.5
        c_skills = set(s.lower() for s in oc.get("skills", []))
        score += len(target_skills.intersection(c_skills)) * 0.5

        salary_inr = oc.get("salary_inr", {})
        candidates.append({
            "score": score,
            "title": oc["title"],
            "slug": oc["slug"],
            "code": oc.get("riasec_code", "IRC"),
            "field": oc.get("field", "General"),
            "summary": oc.get("description", "")[:140] + ("..." if len(oc.get("description", "")) > 140 else ""),
            "skills": oc.get("skills", [])[:3],
            "salary_india": {
                "entry": salary_inr.get("fresher", "₹4 - ₹7 LPA"),
                "mid": salary_inr.get("mid", "₹10 - ₹18 LPA"),
                "senior": salary_inr.get("senior", "₹20 - ₹35+ LPA"),
            },
        })

    candidates.sort(key=lambda x: x["score"], reverse=True)
    results = []
    for item in candidates[:limit]:
        item.pop("score", None)
        results.append(item)
    return results


# ============================================================================
# SEARCH & QUERY ENGINE FOR CAREER EXPLORER
# ============================================================================

QUERY_SYNONYMS = {
    "acting": ["actor", "actors", "acting", "actress", "performer"],
    "actor": ["actor", "actors", "acting", "actress"],
    "actors": ["actor", "actors", "acting", "actress"],
    "biology": ["biologist", "biologists", "biological", "biology", "microbiologist"],
    "biologist": ["biologist", "biologists", "biological", "biology"],
    "biologists": ["biologist", "biologists", "biological", "biology"],
    "psychology": ["psychologist", "psychologists", "psychological", "psychology"],
    "psychologist": ["psychologist", "psychologists", "psychological", "psychology"],
    "psychologists": ["psychologist", "psychologists", "psychological", "psychology"],
    "accounting": ["accountant", "accountants", "accounting", "auditor", "auditors", "auditing"],
    "accountant": ["accountant", "accountants", "accounting", "auditor"],
    "accountants": ["accountant", "accountants", "accounting", "auditor"],
    "doctor": ["physician", "physicians", "doctor", "doctors", "medical doctor", "surgeon"],
    "physiotherapist": ["physical therapist", "physical therapists", "physiotherapist", "physiotherapists", "physiotherapy"],
    "physiotherapy": ["physical therapist", "physical therapists", "physiotherapist", "physiotherapists", "physiotherapy"],
    "film director": ["film director", "motion picture director", "director", "producers and directors", "filmmaker"],
    "legal researcher": ["legal researcher", "lawyer", "paralegal", "legal assistant", "judicial law clerk", "law clerk"],
    "frontend developer": ["frontend developer", "front end developer", "web developer", "web and digital interface designers", "ui developer"],
    "backend developer": ["backend developer", "back end developer", "software developer", "computer programmer", "database architect"],
    "architecture": ["architect", "architects", "architectural", "architecture", "landscape architect"],
    "architect": ["architect", "architects", "architectural", "architecture"],
}

_UNIFIED_CACHE = None

def get_unified_careers() -> list[dict]:
    global _UNIFIED_CACHE
    if _UNIFIED_CACHE is not None:
        return _UNIFIED_CACHE

    unified = []
    seen = set()

    for c in CAREERS:
        seen.add(c["slug"])
        ext = CAREER_EXTENDED_INFO.get(c["slug"], {})
        sal = ext.get("salary_india", {"entry": "₹4.5 - ₹8 LPA", "mid": "₹12 - ₹20 LPA", "senior": "₹22 - ₹42+ LPA"})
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
            "salary_india": sal,
            "education": c.get("education", "Bachelor's Degree"),
            "is_curated": True,
        })

    for oc in ONET_CAREERS:
        if oc["slug"] not in seen:
            seen.add(oc["slug"])
            sal_inr = oc.get("salary_inr", {})
            sal = {
                "entry": sal_inr.get("fresher", "₹4 - ₹7 LPA"),
                "mid": sal_inr.get("mid", "₹10 - ₹18 LPA"),
                "senior": sal_inr.get("senior", "₹20 - ₹35+ LPA"),
            }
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
                "salary_india": sal,
                "education": oc.get("education", "Bachelor's Degree"),
                "is_curated": False,
            })

    _UNIFIED_CACHE = unified
    return _UNIFIED_CACHE


def search_unified_careers(
    q: str | None = None,
    field: str | None = None,
    page: int = 1,
    limit: int = 24,
    sort: str = "popular",
) -> dict:
    unified = get_unified_careers()

    # Precompute field counts across all unified careers
    field_counts = {}
    for item in unified:
        f_name = item.get("field", "General")
        field_counts[f_name] = field_counts.get(f_name, 0) + 1

    career_by_slug = {c["slug"]: c for c in unified}

    # Filter by field if specified and not 'all'
    candidates = unified
    if field and field.strip() and field.lower() != "all":
        target_f = field.lower().strip()
        candidates = [c for c in candidates if target_f in c.get("field", "").lower()]

    if not q or not q.strip():
        # Browsing mode (no search query)
        filtered = list(candidates)
        if sort == "title_asc":
            filtered.sort(key=lambda x: x["title"].lower())
        elif sort == "title_desc":
            filtered.sort(key=lambda x: x["title"].lower(), reverse=True)
        else:
            # Default "popular" or balanced browse
            filtered.sort(key=lambda x: (not x.get("is_curated", False), x["title"].lower()))

        total = len(filtered)
        page = max(1, page)
        limit = max(1, min(limit, 100))
        start = (page - 1) * limit
        end = start + limit
        page_items = filtered[start:end]
        total_pages = (total + limit - 1) // limit if total > 0 else 1

        return {
            "careers": page_items,
            "total": total,
            "page": page,
            "limit": limit,
            "total_pages": total_pages,
            "fields": [{"field": k, "count": v} for k, v in sorted(field_counts.items())],
        }

    # Search mode (q is present)
    raw_q = q.strip()
    q_lower = raw_q.lower()
    clean_q = re.sub(r'[^a-z0-9\s-]', ' ', q_lower).strip()
    q_tokens = [t for t in clean_q.split() if t]

    synonyms = QUERY_SYNONYMS.get(q_lower, [])
    for t in q_tokens:
        if t in QUERY_SYNONYMS:
            synonyms.extend(QUERY_SYNONYMS[t])
    synonyms = list(set([s.lower() for s in synonyms]))

    is_explicit_teaching_query = any(w in q_lower for w in ["teacher", "professor", "teaching", "instructor", "faculty", "lecturer"])

    exact_q_regex = re.compile(r'\b' + re.escape(clean_q) + r'\b', re.IGNORECASE) if clean_q else None
    token_regexes = [re.compile(r'\b' + re.escape(t) + r'\b', re.IGNORECASE) for t in q_tokens]

    scores: dict[str, float] = {}
    matched_aliases: dict[str, str] = {}

    for c in candidates:
        slug = c["slug"]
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
        for syn in synonyms:
            syn_regex = re.compile(r'\b' + re.escape(syn) + r'\b', re.IGNORECASE)
            if syn_regex.search(c["title"]):
                score += 85.0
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

        # Postsecondary teacher demotion for general career exploration
        if not is_explicit_teaching_query and ("teachers, postsecondary" in title_clean or "postsecondary teachers" in title_clean):
            score -= 100.0

        if score > 0:
            scores[slug] = score

    # Semantic search integration
    if len(clean_q) >= 3:
        try:
            from matcher import semantic_search
            sem_results = semantic_search(raw_q, top_k=30, filter_field=field if field and field.lower() != "all" else None)
            for sr in sem_results:
                s_slug = sr.get("slug")
                sim = sr.get("similarity", 0.0)
                if s_slug in career_by_slug:
                    # Semantic boost (e.g. 0.50 sim adds +25 pts)
                    scores[s_slug] = scores.get(s_slug, 0.0) + (sim * 50.0)
        except Exception as e:
            print(f"Search semantic integration error: {e}")

    # Sort strictly by match score descending when searching
    sorted_slugs = sorted(scores.keys(), key=lambda s: scores[s], reverse=True)
    filtered = []
    for s in sorted_slugs:
        item = dict(career_by_slug[s])
        item["search_score"] = round(scores[s], 2)
        if s in matched_aliases:
            item["matched_alias"] = matched_aliases[s]
        filtered.append(item)

    total = len(filtered)
    page = max(1, page)
    limit = max(1, min(limit, 100))
    start = (page - 1) * limit
    end = start + limit
    page_items = filtered[start:end]
    total_pages = (total + limit - 1) // limit if total > 0 else 1

    return {
        "careers": page_items,
        "total": total,
        "page": page,
        "limit": limit,
        "total_pages": total_pages,
        "fields": [{"field": k, "count": v} for k, v in sorted(field_counts.items())],
    }


