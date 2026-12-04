# Stage 2 & Stage 3 Deliverable: After-10th Stream Recommendation & Career Pathway Guidance

**Status:** Stage 2 & Stage 3 Complete (Awaiting Review Before Stage 4)  
**Target Region (Initial):** Karnataka, India (`state_code = "KA"`, English medium initially; expandable to other Indian states and Kannada medium)  
**Core Invariant:** Existing O\*NET Career Matcher (`backend/matcher.py`: `0.35*S_sem + 0.20*S_goal + 0.10*S_interest + 0.25*S_skill_proj + 0.10*S_riasec - Penalties`) is **completely preserved and untouched**.

---

## 1. Stage 2: Database Schema & Relationship Diagram

The normalized SQL schema is defined in [`supabase/migrations/0005_after_10th_pathways.sql`](../supabase/migrations/0005_after_10th_pathways.sql). It separates **education pathway structure** from **O\*NET career records** and separates **student assessments** from **stream suitability recommendations**.

```mermaid
erDiagram
    education_pathways ||--o{ education_streams : "contains"
    education_pathways ||--o{ subject_combinations : "groups"
    education_streams ||--o{ subject_combinations : "offers"
    subject_combinations ||--o{ pathway_requirements : "governed_by"
    education_streams ||--o{ pathway_requirements : "stream_rules"

    subject_combinations ||--o{ education_transitions : "from_or_to"
    degree_programs ||--o{ education_transitions : "target_degree"
    professional_qualifications ||--o{ education_transitions : "requires_or_awards"

    degree_programs ||--o{ career_education_links : "qualifies_for"
    professional_qualifications ||--o{ career_education_links : "licenses_or_certifies"
    subject_combinations ||--o{ pathway_career_relationships : "leads_to_family"

    student_assessments ||--o{ pathway_recommendations : "generates"
    subject_combinations ||--o{ pathway_recommendations : "scored_against"
```

### Key Architectural Guarantees in Schema:
1. **Multi-State Expandability:** `state_code` (`'KA'`) and `mediums_supported` exist on `education_pathways`, `education_streams`, `subject_combinations`, `pathway_requirements`, and `education_transitions`, allowing Maharashtra, Tamil Nadu, CBSE national tracks, or Kannada medium to be added as data rows without schema rewrites.
2. **Zero O\*NET Duplication:** `career_education_links` and `pathway_career_relationships` store `onet_career_slug`, `onet_soc_code`, and `career_family` pointers rather than duplicating titles, descriptions, or salaries from `onet_careers.json` / `career_knowledge`.
3. **Multi-Route Support:** `education_transitions` is a directed graph supporting multiple paths into the same degree/career (e.g., `10th → PCMC → B.E./B.Tech` AND `10th → Diploma CSE → DCET → 2nd Yr B.E./B.Tech` AND `10th → 2-Yr ITI → Diploma Lateral Entry / KSEAB II PUC Equivalency`).
4. **Row Level Security (RLS):** Reference catalog tables use public read policies; `student_assessments` and `pathway_recommendations` enforce `auth.uid() = user_id`.

---

## 2. Stage 2: Proposed Engine 3 Stream Suitability Scoring Methodology

**Engine 3 (`stream_matcher.py`)** is completely independent from Engine 1 (`matcher.py`). It evaluates every post-10th pathway/combination across **three strictly separated dimensions**:

### Dimension A: Personal Suitability Score ($S_{\text{suitability}} \in [0, 100]$)
Measures *who the student is* regardless of marks:
$$S_{\text{suitability}} = 100 \times \Big(0.30 \cdot M_{\text{interests}} + 0.25 \cdot M_{\text{skills}} + 0.20 \cdot M_{\text{fav\_subjects}} + 0.15 \cdot M_{\text{learning\_style}} + 0.10 \cdot M_{\text{aspirations}}\Big)$$

- **$M_{\text{interests}}$ (30%):** Overlap between student's enjoyed activities, explored topics, and hobbies vs. the combination's `interest_tags` and linked career families.
- **$M_{\text{skills}}$ (25%):** Alignment across the 7 student strengths (Logical, Creativity, Communication, Problem-Solving, Practical, Leadership/Teamwork, Technical/Artistic) vs. `skill_tags`.
- **$M_{\text{fav\_subjects}}$ (20%):** Positive weight for student's favourite subjects matching `favourite_subjects_match`; gentle friction adjustment (never a hard block) if a core required subject is explicitly marked as *challenging* (e.g., Mathematics for PCMC vs. PCBH/HEBA).
- **$M_{\text{learning\_style}}$ (15%):** Alignment between work orientation preference (*academic/theoretical*, *practical/hands-on*, *creative*, *social*, *business*) and `work_orientations` (e.g., hands-on learners score higher on Polytechnic Diploma / ITI / NSQF D.Voc than purely exam-heavy PUC).
- **$M_{\text{aspirations}}$ (10%):** Alignment with careers the student is curious about; **defaults to neutral `0.50` when the student is unsure**, ensuring undecided students receive balanced multi-stream recommendations.

**Match Categories (derived strictly from Personal Suitability):**
- `Strong Fit`: $S_{\text{suitability}} \ge 72$
- `Good Alternative Fit`: $55 \le S_{\text{suitability}} < 72$
- `Exploratory Fit`: $S_{\text{suitability}} < 55$

### Dimension B: Academic Readiness Score ($S_{\text{readiness}} \in [0, 100]$)
Evaluates preparedness for the academic workload *without* altering Personal Suitability:
- Derived from 10th subject-wise marks (specifically core subjects tied to the stream, such as Math & Science for PCMB/PCMC/Diploma CSE, or English/Social Studies for HEPS/Arts) plus comfort vs. challenge ratings.
- If a student has **low 10th marks (e.g., 45%) but strong coding/logical interest**, PCMC / Diploma CSE still retain high **Personal Suitability**, while **Academic Readiness** transparently recommends bridge study habits or practical Diploma/ITI alternatives.

### Dimension C: Formal Admission Eligibility (`formal_eligibility_status`)
Deterministic rule check against `pathway_requirements`:
- **`eligible_now`**: Meets verified minimum board pass, required 10th subjects, age, and minimum % rule (e.g., $\ge 35\%$ aggregate for DTE Karnataka Polytechnic Diploma; SSLC pass with Science & Math for ITI Electrician).
- **`conditionally_eligible`**: Meets statutory board pass, but institutional merit cutoffs apply (e.g., Karnataka PUC combinations where premier PU colleges enforce higher cutoffs) OR sports trials are required (DYES Sports Hostels).
- **`requirements_to_verify`**: Marks/subjects incomplete or admission rule varies by admitting institute (e.g., NSQF D.Voc / B.Voc vertical credit recognition).
- **`not_eligible`**: Fails a hard verified requirement (e.g., $< 35\%$ aggregate or missing SSLC pass for Diploma; missing Science/Math for ITI Electrician).

---

## 3. Stage 2: Proposed API Contracts (To Implement in Stage 4–5)

| Method & Endpoint | Responsibility | Key Request / Response Contract |
|---|---|---|
| `POST /api/after10th/assessment` | Validate & normalize After-10th intake (`student_assessment.py`) | **Req:** `{ board, medium, subject_marks, favourite_subjects, challenging_subjects, interests, skills_strengths, aspirations, unsure_about_career, riasec_scores? }` <br>**Res:** `{ assessment_id, normalized_profile, inferred_riasec }` |
| `POST /api/after10th/stream-recommendations` | Run Engine 2 & Engine 3 (`stream_matcher.py`) | **Req:** Normalized assessment profile + `state_code="KA"` <br>**Res:** Ranked list of pathways/combinations, each containing separate `personal_suitability_score`, `academic_readiness_score`, `formal_eligibility_status`, `match_category`, `why_it_matches`, `subjects`, `institutional_availability`, `next_qualifications`, `career_families`. |
| `POST /api/after10th/career-recommendations` | Invoke **untouched Engine 1** (`matcher.py`) for future career directions | **Req:** Synthesized interests/skills/aspirations/RIASEC + `education="10th / SSLC"` <br>**Res:** Top O\*NET future careers with preserved `35/20/10/25/10` scores + `after_10th_routes[]` from Engine 4. |
| `GET /api/after10th/career-routes/{career_slug}` | Engine 4 lookup (`pathway_mapper.py`) | **Res:** All verified multi-step routes `10th → Stream/Diploma/ITI → Entrance/Exam → Degree → Career` + prerequisites & comparison attributes. |
| `GET /api/after10th/pathway-explorer/{pathway_id}` | Reverse exploration from selected stream | **Res:** Selected stream details, 6-subject / module structure, institutional availability disclaimer, onward `degree_programs`, `professional_qualifications`, and linked O\*NET careers. |
| `POST /api/after10th/guidance-report` | Integrated Report (`guidance_report.py`) | **Res:** Combined JSON payload for **Sections A–G** (Student Understanding, Stream Bar Chart Data, Career Compatibility Chart Data, Education-to-Career Routes, Flowchart Graph Nodes/Edges, Action Plan, Alternatives). |

---

## 4. Stage 3: Official Sources Used & Verification Summary

| Source Body | Official Portal URL | Scope Verified |
|---|---|---|
| **Department of Pre-University Education (DPUE), Karnataka** | https://pue.karnataka.gov.in | 6-subject PUC structure (English + 1 language + 4 electives), Science/Commerce/Arts stream combinations (`PCMB`, `PCMC`, `PCME`, `PCMS`, `PCBH`, `CEBA`, `SEBA`, `HEBA`, `BEBA/MEBA`, `HEPS`, `HEPG`, Psychology/Journalism electives). |
| **Karnataka School Examination and Assessment Board (KSEAB)** | https://kseab.karnataka.gov.in | SSLC & II PUC public examination framework, 80+20 Arts/non-lab scheme, II PUC language equivalency pathway for 2-year NCVT ITI holders. |
| **Dept. of Collegiate & Technical Education (DTE / DCTE Karnataka)** | https://dtek.karnataka.gov.in | 3-year Diploma (6 semesters), minimum **35% SSLC aggregate**, **merit-based admission (no entrance exam for 1st year)**, Karnataka 5-year study quota rule, and branches (CSE, ECE, EEE, ME/AE, Civil, Commercial Practice, ADF, Architecture). |
| **Karnataka Examinations Authority (KEA)** | https://cetonline.karnataka.gov.in/kea/ | KCET (Engineering, B.Sc Agri, B.Pharm, Nursing), NEET-UG medical counselling, and **DCET** (exclusively for Diploma holders entering 2nd-year B.E./B.Tech). |
| **Directorate of Industrial Training & Employment (DITE Karnataka)** | https://cite.karnataka.gov.in | Merit-based ITI admission (no entrance exam), 2-year NCVT ITI lateral entry to 2nd-year Polytechnic Diploma, Industry 4.0 ITI upgrades. |
| **Directorate General of Training (DGT / NCVT)** | https://www.dgt.gov.in | Craftsmen Training Scheme (CTS) eligibility (14+ years age as of Aug 1; Science & Math for Electrician/Electronics Mechanic; NTC award). |
| **Dept. of Youth Empowerment & Sports (DYES Karnataka)** | https://dyes.karnataka.gov.in | State Sports Residential Schools & Senior (1st PUC) Sports Hostels via taluk/district/state trials. |
| **Sports Authority of India (SAI) & NSNIS** | https://sportsauthorityofindia.gov.in | NCOE Bengaluru training schemes, NSNIS Diploma in Sports Coaching eligibility. |
| **University Grants Commission (UGC / NSQF)** | https://www.ugc.gov.in | Multi-exit NSQF framework, D.Voc and B.Voc (60% OJT + 40% general curriculum). |

---

## 5. Missing / Unverified Information & Institutional Availability Notes

1. **College-Specific Cutoff Percentages:** DPUE/KSEAB legally require SSLC pass for PUC, and DTE mandates $\ge 35\%$ SSLC aggregate for Diploma; however, **exact college-level cutoff marks** vary yearly by institution and category and are marked `null` + `"unverified_items"`.
2. **Institutional Subject Combination Availability:** Combinations like `PCME`, `PCMS`, `PCBH`, `BEBA/MEBA`, `HEPG`, and `Arts with Psychology/Journalism`, as well as specialized Polytechnics (`Commercial Practice`, `Apparel Design`, `Architecture`), are **not offered at every institution**—marked explicitly via `institutional_availability` (`widely_offered`, `select_institutions`, `specialized_or_womens_polytechnics`, `district_centers_merit_trials`, `varies_by_institution`).
3. **University-Specific B.Voc / ITI Vertical Credit Transfers:** Exact credit-transfer acceptance for short-term NSQF certificates or 1-year COPA into B.Voc / 2nd-year Diploma varies by university and is flagged `partially_verified_institution_varies`.
4. **DYES / SAI Annual Notification Dates & Age Thresholds:** Selection trial calendars and exact seat counts per sports discipline change annually and are flagged for user verification on `dyes.karnataka.gov.in`.
5. **Sound Engineering After 10th:** Verified that **Sound Engineering is NOT a standard DTE Karnataka 3-year Polytechnic Diploma branch**; it is excluded from standard DTE tracks to avoid inventing course availability.

---

## 6. Updated Implementation Plan for Stages 4–8

- **Stage 4 (Backend Engines):** Implement `student_assessment.py`, `education_pathway_engine.py`, `stream_matcher.py`, `pathway_mapper.py`, and `guidance_report.py` with unit tests for all ranking/eligibility edge cases.
- **Stage 5 (Career Integration & FastAPI APIs):** Wire the 6 After-10th endpoints in `backend/main.py` while keeping `backend/matcher.py` untouched (`35/20/10/25/10` preserved).
- **Stage 6 (Interactive Frontend & Visualizations):** Build the dedicated After-10th guided experience (Assessment, Stream Suitability Bar Chart, Career Compatibility Chart, Interactive Pathway Flowchart & Explorer, Integrated Sections A–G Report).
- **Stage 7 (10-Profile Integrated Validation):** Execute automated end-to-end tests across all 10 required profiles (CS/Math, Commerce/Finance, Biology/Healthcare, Drawing/Creativity, Sports, Practical Technical, Social Sciences/Helping, Multiple Interests, Undecided Goal, Low Marks + Strong Interests/Abilities).
- **Stage 8 (Final Audit & Release Sign-Off):** Re-run full backend `unittest` suite, frontend `tsc -b && vite build`, and compile final verification report with raw test evidence.
