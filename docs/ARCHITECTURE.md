# AI Personal Career Counselor — System & ML Architecture Document

**Document Version:** 2.0  
**Target Audience:** Senior AI/ML Engineers, System Architects, Technical Reviewers  
**Author / Team:** AI Personal Career Counselor Core Engineering  
**System Status:** Pre-Production / Validation Phase Complete  

---

## Executive Summary

The **AI Personal Career Counselor** is an end-to-end intelligent guidance platform designed to help students and early-career professionals discover realistic, aspirational, and legally viable career pathways. 

Unlike conventional career quizzes (which rely on static decision trees) or job boards (which require users to know their target role beforehand), this system operates on a dual-engine architecture:
1. **Hybrid Multi-Signal ML Recommendation Engine:** Ingests unstructured academic history, declared career goals, exploratory interests, technical skills, verified practical projects, and a 6-dimensional RIASEC psychometric assessment to rank candidates across **1,016 O\*NET occupational profiles** using a calibrated 5-component scoring objective.
2. **Generative AI Counseling & Explanation Layer:** Uses Low-Latency Large Language Models (Groq Cloud API) paired with deterministic knowledge guardrails to parse resumes, conduct adaptive diagnostic interviews, and ground recommendation rationales in concrete academic and statutory licensing realities.

---

## 1. High-Level System Architecture

The application is structured into a modern decoupled architecture comprising a React SPA frontend, a high-throughput FastAPI inference and routing layer, a dual storage tier (relational user state in Supabase PostgreSQL + in-memory vector embeddings), and cloud LLM inference via Groq.

![End-to-End System Architecture](images/01_system_architecture.png)

```mermaid
flowchart TD
    subgraph Client ["Client Tier (React + TypeScript SPA)"]
        Onboarding["Stage 1-5 Onboarding & Intake"]
        AssessmentUI["Adaptive Assessment & RIASEC"]
        RecUI["Career Discovery & Match Cards"]
        ChatUI["Interactive Voice / Text Counselor"]
        StorageClient["@supabase/supabase-js Client"]
    end

    subgraph Gateway ["API Gateway Tier (FastAPI)"]
        Routes["REST Endpoints (/api/career-match, /api/counselor, /api/assessment)"]
        CORS["CORS & Request Sanitization"]
        RateLimit["Rate Limiting & Error Boundaries"]
    end

    subgraph MLEngine ["ML & Recommendation Core"]
        Normalizer["Skill Normalizer (IDF Tiered Weights)"]
        EduClassifier["Education Classifier (Regex & Hierarchy AST)"]
        VecEngine["Semantic Retrieval Engine (SentenceTransformers / all-MiniLM-L6-v2)"]
        HybridScorer["Multi-Signal Hybrid Scorer (35/20/10/25/10)"]
        TaxonomyLayer["Career Relation & Taxonomy Classifier"]
        EligibilityEngine["Career Eligibility & Statutory Licensing Checker"]
    end

    subgraph LLMTier ["Generative AI Layer (Groq Cloud)"]
        GroqClient["Groq Inference API (Llama-3 70B/8B)"]
        PromptEngine["System Prompts & JSON Structured Outputs"]
        FallbackRules["Deterministic Rule-Based Fallback Guards"]
    end

    subgraph DataStorage ["Data & Persistence Tier"]
        ONetCatalog[("O*NET 31.0 Database (1,016 Careers, JSON)")]
        NpyEmbeddings[("Precomputed Embeddings (1,016 x 384 Float32, NPY)")]
        KnowledgeBase[("Career Knowledge Base (1,028 Inferred Pathways)")]
        SupabaseDB[("Supabase Cloud PostgreSQL (Profiles, Assessments, RLS)")]
    end

    Client -->|HTTPS / REST API| Gateway
    Client -->|Auth / Session State| StorageClient
    StorageClient -->|Direct PostgreSQL RLS| SupabaseDB

    Gateway --> MLEngine
    Gateway --> LLMTier

    MLEngine --> VecEngine
    MLEngine --> Normalizer
    MLEngine --> EduClassifier
    MLEngine --> HybridScorer
    MLEngine --> EligibilityEngine
    MLEngine --> TaxonomyLayer

    VecEngine --> ONetCatalog
    VecEngine --> NpyEmbeddings
    EligibilityEngine --> KnowledgeBase

    LLMTier --> GroqClient
    LLMTier --> FallbackRules
```

---

## 2. Core Machine Learning & Recommendation Pipeline

The recommendation engine addresses the **cold-start problem**, **cross-domain transitions** (e.g., Commerce student wanting Software Engineering, or Mechanical Diploma transitioning to Web Development), and **qualification compliance**.

![Core Machine Learning Recommendation Pipeline & Multi-Signal Flow](images/02_recommendation_pipeline.png)

```mermaid
sequenceDiagram
    autonumber
    actor Student as Student Profile
    participant Gateway as FastAPI Router
    participant TextGen as Semantic Query Synthesizer
    participant VecEngine as Vector Search (384-d Cosine)
    participant Scorer as Hybrid Multi-Signal Scorer
    participant KB as Career Knowledge Base
    participant Resp as Recommended Matches

    Student->>Gateway: POST /api/career-match (Profile, Skills, Goals, Edu, RIASEC)
    Gateway->>TextGen: Synthesize Rich Query Text (Intent, Skills, Work Values)
    TextGen->>VecEngine: Generate Embedding (all-MiniLM-L6-v2)
    VecEngine->>VecEngine: Dot-Product vs 1,016 Occupational Embeddings
    VecEngine-->>Scorer: Top-k Candidates + Semantic Similarity (S_sem)
    Scorer->>Scorer: Calculate Goal Alignment (S_goal, Stemmed Overlap)
    Scorer->>Scorer: Calculate Interest Alignment (S_int)
    Scorer->>Scorer: Calculate Skill & Project Evidence (S_skill, 1.4x Multiplier)
    Scorer->>Scorer: Calculate Smooth 6D RIASEC Vector Distance (S_riasec)
    Scorer->>Scorer: Apply Deal-Breaker Penalties
    Scorer->>KB: Check Statutory Licensing & Academic Eligibility
    KB-->>Scorer: eligible_now (True/False/Null) + Concrete Bridge Steps
    Scorer->>Scorer: Classify Relation Badge (exact_target / hybrid / closely_related)
    Scorer-->>Resp: Return Ranked Matches + Signal Breakdown
```

---

### 2.1 Multi-Signal Objective Function

Every career $c \in \mathcal{C}$ (where $|\mathcal{C}| = 1,016$) is scored against a student profile $\mathcal{P}$ using a strict, calibrated objective function:

$$\text{FinalScore}(c, \mathcal{P}) = \left( 0.35 \cdot S_{\text{sem}} \right) + \left( 0.20 \cdot S_{\text{goal}} \right) + \left( 0.10 \cdot S_{\text{interest}} \right) + \left( 0.25 \cdot S_{\text{skill\_proj}} \right) + \left( 0.10 \cdot S_{\text{riasec}} \right) - \sum \text{Penalties}$$

Where all positive weights sum strictly to $1.00$ ($100\%$).

#### 1. Semantic Similarity Signal ($S_{\text{sem}} \in [0, 1]$, Weight = 35%)
- **Embedding Model:** `sentence-transformers/all-MiniLM-L6-v2` (384-dimensional dense vectors, optimized for CPU inference latency $<15\text{ms}$).
- **Document Vector:** Each O\*NET career vector $\mathbf{v}_c$ is constructed from canonical title, reported aliases, summary description, core tasks, and domain keywords.
- **Query Vector:** A structured text synthesis function concatenates:
  $$\mathbf{q} = \text{Embed}\Big(\text{Goals} \oplus \text{Interests} \oplus \text{Normalized Skills} \oplus \text{Flow State} \oplus \text{Work Values}\Big)$$
- **Score:** Scaled cosine similarity with a sigmoid floor to prevent arbitrary compression:
  $$S_{\text{sem}} = \max\left(0.0, \, \frac{\mathbf{q} \cdot \mathbf{v}_c}{\|\mathbf{q}\| \|\mathbf{v}_c\|}\right)$$

#### 2. Career Goal Alignment Signal ($S_{\text{goal}} \in [0, 1]$, Weight = 20%)
- **Exact / Alternate Match:** If the declared goal matches an official O\*NET title or one of the 5,000+ reported alternate titles (`Sample of Reported Titles.txt`), $S_{\text{goal}} \in [0.95, 1.00]$.
- **Stemmed Token Intersect:** Normalizes word variations using a suffix stemmer ($\text{"psychologist"} \leftrightarrow \text{"psychologists"}$, $\text{"developer"} \leftrightarrow \text{"development"}$, $\text{"counselor"} \leftrightarrow \text{"counseling"}$).
- **Stemmed Overlap Score:** $S_{\text{goal}} = 0.85$ if non-generic stems overlap.
- **Description Overlap:** $S_{\text{goal}} \in [0.45, 0.65]$ if core responsibilities overlap.
- **Disconnected Penalty:** $S_{\text{goal}} = 0.05$ if explicit technical goals clash with non-technical trades.

#### 3. Personal Interest Alignment Signal ($S_{\text{interest}} \in [0, 1]$, Weight = 10%)
- Cross-references student exploratory interests against the career's field, title, and day-to-day scope:
  $$S_{\text{interest}} = \min\left(1.0, \, 0.45 + 0.25 \cdot N_{\text{matched}}\right) \quad (\text{Neutral default } = 0.50 \text{ if no interest selected})$$

#### 4. Technical Skill & Project Evidence Signal ($S_{\text{skill\_proj}} \in [0, 1]$, Weight = 25%)
- **Tiered IDF Skill Weights:**
  - *Tier 3 (Domain Anchors, Weight = 4.0):* PyTorch, ROS, AutoCAD, Solidity, Verilog, Bioinformatics.
  - *Tier 2 (Specialized Frameworks, Weight = 2.5):* React, Docker, FastAPI, AWS, SQL, Kubernetes.
  - *Tier 1 (Foundational / Conceptual, Weight = 1.0–1.5):* HTML, CSS, Git, Problem Solving.
- **Project Verification Multiplier:** Skills validated through practical student projects receive a **1.4x weight bonus**.
- **Contextual Legacy Skill Discount:** If a candidate is shifting domains (e.g. Mechanical Diploma with AutoCAD shifting to Web Development), legacy tools receive a 50% discount on non-target careers to prevent past background from overwhelming aspirational goals.
- **Denominator Normalization Floor:** To prevent 1 basic skill (e.g., HTML) from scoring 100%, the effective denominator has a floor of 3.0:
  $$\text{EffectiveDenom} = \max\left(3.0, \, 0.45 \cdot \sum_{s \in \text{TargetTechs}} \text{Weight}(s)\right)$$
  $$S_{\text{skill\_proj}} = \min\left(1.0, \, \frac{\sum \text{MatchedWeight}}{\text{EffectiveDenom}}\right)$$

#### 5. Smooth 6-Dimensional RIASEC Psychometric Alignment ($S_{\text{riasec}} \in [0, 1]$, Weight = 10%)
- Avoids brittle discrete 3-letter permutation cliffs (where `RIA` vs `RAI` crashes the score).
- Constructs a normalized continuous 6D student vector $\mathbf{s} \in \mathbb{R}^6$ and an occupational RIASEC code vector $\mathbf{c} \in \mathbb{R}^6$ weighted by rank position ($3.0, 2.0, 1.0$).
- Computes smooth vector alignment:
  $$S_{\text{riasec}} = \min\left(1.0, \, \max\left(0.10, \, 1.5 \cdot (\mathbf{s} \cdot \mathbf{c})\right)\right)$$

---

## 3. Education-Aware Eligibility & Statutory Licensing Engine

A core innovation of the architecture is that **education never blocks career discovery**, but strictly dictates **licensing compliance and actionable bridge pathways**.

![Education Classifier & Statutory Licensing Verification Engine](images/03_eligibility_licensing_engine.png)

```mermaid
flowchart TD
    EduInput["Raw Student Education Input (e.g. 'B.Com 3rd Year')"] --> EduClassifier["Education Classifier (Regex Boundary & AST)"]
    EduClassifier --> CleanEdu["Structured Profile: Level, Domain, Specialization"]
    
    CleanEdu --> MatchCheck{"Check Against Career Knowledge Base"}
    MatchCheck -->|Direct Statutory Prerequisite Met| EligNow["eligible_now = True (Eligible Now)"]
    MatchCheck -->|Statutory Licensing Mandate Not Met| EligStudy["eligible_now = False (Possible after further study)"]
    MatchCheck -->|No Education Provided / Guest| EligVerify["eligible_now = null (Requirements to verify)"]

    EligStudy --> BridgeSteps["Generate Statutory Real Bridge Steps"]
    BridgeSteps --> Ex1["Advocates Act 1961: Requires 3-Year LL.B. + AIBE"]
    BridgeSteps --> Ex2["NMC Act 2019: Requires MBBS + NEET-PG"]
    BridgeSteps --> Ex3["AICTE Lateral Entry: 2nd Year B.Tech Entry for Polytechnic Diplomas"]
```

### Statutory vs. Non-Statutory Classification:
1. **Statutory Regulated Careers:** Governed by real Indian statutory acts (e.g., Advocates Act 1961 for Law, NMC Act 2019 for Medicine, ICAI Act 1949 for Chartered Accountancy, INC Act 1947 for Nursing). Candidates lacking the mandatory degree are marked `eligible_now: False` with exact statutory pathway bridge requirements.
2. **Merit & Portfolio Careers:** Modern software engineering, data science, UI/UX design, and digital marketing are non-statutory. Candidates are marked `eligible_now: True` based on demonstrable skills, projects, and portfolio evidence.

---

## 4. Career Taxonomy & Relationship Labeling

Every recommendation is classified into one of 4 taxonomy badges to provide total transparency:

| Taxonomy Label | Badge Name | Algorithmic Trigger Condition | User-Facing Meaning |
|---|---|---|---|
| `exact_target` | **Target Career** | $S_{\text{goal}} \ge 0.85$ AND non-generic keyword match | The direct occupational target the student explicitly declared. |
| `closely_related` | **Closely Related** | $0.60 \le S_{\text{goal}} < 0.85$ or same SOC 2-digit family | Functionally adjacent careers sharing core competencies. |
| `hybrid` | **Hybrid Pathway** | Bridges candidate's prior degree and target domain | Roles that combine background with new intent (e.g., MCA + Healthcare $\to$ Health Informatics). |
| `exploratory` | **Exploratory Match** | $S_{\text{goal}} < 0.60$ with high RIASEC / interest score | Serendipitous recommendations matching psychological flow state. |

---

## 5. Data Architecture & Schema Details

### 5.1 Storage Layer Allocation
- **O\*NET Occupational Database (`backend/data/onet_careers.json`):** 1,016 canonical records containing SOC codes, alternate titles, descriptions, skills, tools, and salary estimates.
- **Vector Embeddings (`backend/data/career_embeddings.npy`):** $1,016 \times 384$ precomputed float32 matrix.
- **Relational User Store (`Supabase Cloud PostgreSQL`):**
  - `profiles`: User onboarding status, course, year, interests, resume JSON, and `know_me` psychological state.
  - `assessments`: Timestamped discovery runs, answers, RIASEC scores, and match results.
  - `career_goals`: Active selected goals, reasoning, and roadmap milestones.
  - `career_knowledge`: Extensible metadata cache for projected Indian education pathways.

---

## 6. Generative AI Layer (Groq & Llama-3)

The LLM is strictly used for **conversational reasoning, resume extraction, and diagnostic guidance**, never as an unconstrained black box for recommendation scoring.

![Low-Latency Generative AI & LLM Orchestration Architecture](images/04_generative_ai_orchestration.png)

```mermaid
flowchart LR
    UserInput["User Free Text / Resume PDF"] --> Parser["PyMuPDF Text Extractor"]
    Parser --> PromptTemplate["Prompt Engineer (JSON Schema Spec)"]
    PromptTemplate --> Groq["Groq Cloud API (Llama-3-70b-versatile)"]
    Groq --> Validator{"JSON Schema & Safety Validation"}
    Validator -->|Success| StructuredState["Pydantic State Update"]
    Validator -->|Failure / Timeout| FallbackEngine["Deterministic Rule-Based Fallback"]
```

- **Model:** `llama-3.3-70b-versatile` / `llama-3.1-8b-instant` via Groq.
- **Execution Mode:** Temperature 0.0–0.2 with `response_format: {"type": "json_object"}`.
- **Fallback Guarantee:** If Groq rate limits, times out ($>10.0\text{s}$), or returns malformed JSON, execution falls back seamlessly to deterministic rule-based matching without crashing the user session.

---

## 7. Current Technical Debt & Open Architecture Questions for the AI/ML Senior Reviewer

To help you review and suggest targeted architectural improvements, here are the exact challenges and trade-offs we are evaluating:

### 1. Vector Search Architecture: In-Memory NumPy vs. Database pgvector
- *Current:* $1,016 \times 384$ matrix multiplication runs via NumPy in Python process memory. It is fast for 1,000 items ($<5\text{ms}$), but every Uvicorn worker process loads SentenceTransformers and the embeddings file into RAM.
- *Question for AML:* Should we migrate embedding storage to **Supabase `pgvector`** with an HNSW index, or maintain an in-memory / Redis vector cache to avoid database round-trip network latency?

### 2. Multi-Signal Weight Optimization: Heuristic Weights vs. Learning-to-Rank (LTR)
- *Current:* Weights ($0.35, 0.20, 0.10, 0.25, 0.10$) are empirically calibrated using 28 benchmark profiles.
- *Question for AML:* Would you recommend transitioning to a **Learning-to-Rank (LTR)** model (e.g. LambdaMART or a lightweight cross-encoder re-ranker) trained on student selection/save interactions, or does a transparent rule-weighted linear ensemble offer better explainability and controllability for career counseling?

### 3. Asynchronous Inference & Streaming in FastAPI
- *Current:* The Groq counselor chat endpoint calls `chat.completions.create` synchronously with a 10s timeout, causing frontend wait times of 3–5 seconds.
- *Question for AML:* What is the recommended production pattern for streaming counselor responses—Server-Sent Events (SSE) via FastAPI `StreamingResponse`, or a persistent WebSocket channel that handles both diagnostic interview state and token streaming?

### 4. Cold-Start Handling for Non-Technical Careers
- *Current:* Tech and Data careers have rich software tools in O\*NET. Humanities, arts, and social sciences have fewer explicit software tools, meaning skill-matching scores for arts profiles rely more heavily on O\*NET Work Activities and domain knowledge competencies.
- *Question for AML:* How do you recommend balancing skill denominator normalizers when comparing tool-dense engineering roles against communication-dense counseling/management roles?

---

## 8. Technology Stack Specification

| Tier | Component / Technology | Purpose |
|---|---|---|
| **Frontend** | React 18, TypeScript, Vite, Tailwind CSS | High-performance responsive single page application |
| **Backend API** | Python 3.11, FastAPI, Uvicorn, Pydantic v2 | High-throughput async REST API and validation gateway |
| **Embeddings & ML** | `sentence-transformers`, `all-MiniLM-L6-v2`, `numpy` | 384-dimensional dense semantic retrieval |
| **Document Parsing** | `PyMuPDF` (fitz) | High-speed PDF text and layout extraction |
| **LLM Inference** | Groq Cloud API, Llama-3-70B/8B | Low-latency diagnostic chat and resume entity extraction |
| **Database & Auth** | Supabase (PostgreSQL 15), Row Level Security (RLS) | User authentication, profile persistence, and assessment history |
| **Taxonomy Data** | O\*NET 31.0 Database (U.S. Dept of Labor), SOC 2018 | 1,016 canonical occupations, 5,000+ alternate reported titles |

---
*End of Architecture Specification.*
