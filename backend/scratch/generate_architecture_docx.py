"""
generate_architecture_docx.py
Generates an executive, beautifully styled Microsoft Word (.docx) document
for the AI Personal Career Counselor Architecture with embedded color diagram images.
"""

import os
from pathlib import Path
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

DOCS_DIR = Path("C:/Users/ABHISHEK/OneDrive/Documents/AI-Career-Councelor/AI-Personal-Career-Counselor/docs")
IMG_DIR = DOCS_DIR / "images"
OUT_DOCX = DOCS_DIR / "AI_Career_Counselor_Architecture.docx"

def set_cell_background(cell, hex_color):
    """Sets background color of a table cell."""
    tcPr = cell._element.get_or_add_tcPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_color}"/>')
    tcPr.append(shd)

def set_cell_margins(cell, top=100, bottom=100, left=150, right=150):
    """Sets cell padding in dxa (1 pt = 20 dxa)."""
    tcPr = cell._element.get_or_add_tcPr()
    tcMar = OxmlElement('w:tcMar')
    for m, val in [('top', top), ('bottom', bottom), ('left', left), ('right', right)]:
        node = OxmlElement(f'w:{m}')
        node.set(qn('w:w'), str(val))
        node.set(qn('w:type'), 'dxa')
        tcMar.append(node)
    tcPr.append(tcMar)

def add_callout(doc, text_runs, border_color="7C3AED", bg_color="F5F3FF"):
    """Creates a stylized callout box (single-cell table)."""
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    tbl.columns[0].width = Inches(6.5)
    
    cell = tbl.cell(0, 0)
    set_cell_background(cell, bg_color)
    set_cell_margins(cell, top=140, bottom=140, left=200, right=200)
    
    tcPr = cell._element.get_or_add_tcPr()
    borders = parse_xml(f'''
        <w:tcBorders {nsdecls("w")}>
            <w:top w:val="none"/>
            <w:left w:val="single" w:sz="36" w:space="0" w:color="{border_color}"/>
            <w:bottom w:val="none"/>
            <w:right w:val="none"/>
        </w:tcBorders>
    ''')
    tcPr.append(borders)
    
    p = cell.paragraphs[0]
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.line_spacing = 1.15
    for run_text, is_bold, is_italic, color in text_runs:
        run = p.add_run(run_text)
        run.bold = is_bold
        run.italic = is_italic
        run.font.name = "Segoe UI"
        run.font.size = Pt(10)
        if color:
            run.font.color.rgb = color
    doc.add_paragraph()

def add_custom_heading(doc, text, level=1):
    p = doc.add_paragraph()
    p.paragraph_format.keep_with_next = True
    if level == 1:
        p.paragraph_format.space_before = Pt(18)
        p.paragraph_format.space_after = Pt(6)
        r = p.add_run(text)
        r.font.name = "Segoe UI"
        r.font.size = Pt(16)
        r.font.bold = True
        r.font.color.rgb = RGBColor(109, 40, 217)  # Violet
    elif level == 2:
        p.paragraph_format.space_before = Pt(14)
        p.paragraph_format.space_after = Pt(4)
        r = p.add_run(text)
        r.font.name = "Segoe UI"
        r.font.size = Pt(13)
        r.font.bold = True
        r.font.color.rgb = RGBColor(15, 23, 42)   # Slate Navy
    elif level == 3:
        p.paragraph_format.space_before = Pt(10)
        p.paragraph_format.space_after = Pt(3)
        r = p.add_run(text)
        r.font.name = "Segoe UI"
        r.font.size = Pt(11)
        r.font.bold = True
        r.font.color.rgb = RGBColor(71, 85, 105)  # Muted Slate
    return p

def add_bullet(doc, bold_prefix, text):
    p = doc.add_paragraph(style='List Bullet')
    p.paragraph_format.space_before = Pt(1)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.line_spacing = 1.15
    r_bold = p.add_run(bold_prefix)
    r_bold.font.name = "Segoe UI"
    r_bold.font.size = Pt(10)
    r_bold.font.bold = True
    r_bold.font.color.rgb = RGBColor(15, 23, 42)
    
    r_text = p.add_run(text)
    r_text.font.name = "Segoe UI"
    r_text.font.size = Pt(10)
    r_text.font.color.rgb = RGBColor(51, 65, 85)

def build_docx():
    doc = Document()
    
    # Page setup
    for s in doc.sections:
        s.top_margin = Inches(0.75)
        s.bottom_margin = Inches(0.75)
        s.left_margin = Inches(0.8)
        s.right_margin = Inches(0.8)
        
    style_normal = doc.styles['Normal']
    font = style_normal.font
    font.name = 'Segoe UI'
    font.size = Pt(10)
    font.color.rgb = RGBColor(15, 23, 42)

    # ==========================
    # COVER / HEADER BLOCK
    # ==========================
    title_p = doc.add_paragraph()
    title_p.paragraph_format.space_before = Pt(10)
    title_p.paragraph_format.space_after = Pt(2)
    run_title = title_p.add_run("AI Personal Career Counselor")
    run_title.font.size = Pt(24)
    run_title.font.bold = True
    run_title.font.color.rgb = RGBColor(109, 40, 217)

    sub_p = doc.add_paragraph()
    sub_p.paragraph_format.space_before = Pt(0)
    sub_p.paragraph_format.space_after = Pt(12)
    run_sub = sub_p.add_run("System & Machine Learning Architecture Specification")
    run_sub.font.size = Pt(13)
    run_sub.font.color.rgb = RGBColor(71, 85, 105)
    
    # Metadata Table
    meta_table = doc.add_table(rows=4, cols=2)
    meta_table.alignment = WD_TABLE_ALIGNMENT.CENTER
    meta_table.autofit = False
    meta_table.columns[0].width = Inches(1.8)
    meta_table.columns[1].width = Inches(4.7)
    
    meta_data = [
        ("Document Version", "2.0 (Senior Technical Review)"),
        ("Target Audience", "Senior AI/ML Engineers, System Architects, Technical Leads"),
        ("System Domain", "Personalized Career Recommendation, Psychometrics & Legal Compliance"),
        ("Dataset & Scale", "O*NET 31.0 Database (1,016 Canonical Occupations, 22 SOC Major Domains)")
    ]
    for row_idx, (k, v) in enumerate(meta_data):
        row = meta_table.rows[row_idx]
        c0, c1 = row.cells[0], row.cells[1]
        set_cell_background(c0, "F8FAFC")
        set_cell_background(c1, "FFFFFF")
        set_cell_margins(c0, top=50, bottom=50, left=100, right=100)
        set_cell_margins(c1, top=50, bottom=50, left=100, right=100)
        p0 = c0.paragraphs[0]
        r0 = p0.add_run(k)
        r0.font.bold = True
        r0.font.size = Pt(9.5)
        p1 = c1.paragraphs[0]
        r1 = p1.add_run(v)
        r1.font.size = Pt(9.5)
    doc.add_paragraph()

    # Executive Summary
    add_callout(doc, [
        ("Core Product Mission: ", True, False, RGBColor(109, 40, 217)),
        ("Interest-led career discovery + skill/project-aware suitability + education-aware statutory eligibility and actionable pathways. Education qualifications never block discovery; they strictly govern statutory licensing compliance and concrete lateral entry bridge roadmaps.", False, False, RGBColor(30, 41, 59))
    ], border_color="7C3AED", bg_color="F5F3FF")

    # ==========================
    # SECTION 1: SYSTEM ARCHITECTURE
    # ==========================
    add_custom_heading(doc, "1. High-Level System Architecture", level=1)
    p = doc.add_paragraph("The application operates as a decoupled architecture comprising a modern React single-page application (SPA), a high-throughput FastAPI inference and API gateway, a hybrid machine learning recommendation core, a low-latency Groq Cloud generative AI tier, and a dual-storage persistence layer.")
    p.paragraph_format.line_spacing = 1.15

    # EMBED IMAGE 1
    img1_path = str(IMG_DIR / "01_system_architecture.png")
    if os.path.exists(img1_path):
        p_img = doc.add_paragraph()
        p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_img.paragraph_format.space_before = Pt(8)
        p_img.paragraph_format.space_after = Pt(4)
        run_img = p_img.add_run()
        run_img.add_picture(img1_path, width=Inches(6.4))
        p_cap = doc.add_paragraph()
        p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_cap.paragraph_format.space_after = Pt(12)
        r_cap = p_cap.add_run("Figure 1: End-to-End System Architecture (Client, Gateway, ML Core, Groq LLM, and Dual Storage)")
        r_cap.font.size = Pt(8.5)
        r_cap.font.italic = True
        r_cap.font.color.rgb = RGBColor(100, 116, 139)

    add_bullet(doc, "Client Tier (React 18 + TypeScript): ", "Manages 5 onboarding stages, adaptive RIASEC psychometric testing, interactive match cards, and direct Supabase auth/session synchronization.")
    add_bullet(doc, "API Gateway (FastAPI Async): ", "Exposes high-speed REST endpoints (/api/career-match, /api/counselor, /api/assessment) with Pydantic v2 input validation and CORS security.")
    add_bullet(doc, "ML & Recommendation Core: ", "Combines SentenceTransformers (all-MiniLM-L6-v2) vector search with a 5-signal hybrid scoring objective function and statutory licensing checkers.")
    add_bullet(doc, "Generative AI Tier (Groq Cloud): ", "Low-latency Llama-3-70B-Versatile inference for conversational counseling, diagnostic profile extraction, and resume parsing with deterministic fallbacks.")
    add_bullet(doc, "Data & Persistence Tier: ", "Dual storage model splitting 1,016 O*NET occupations and precomputed 384-d vector embeddings (.npy) from relational user profiles in Supabase PostgreSQL.")

    # ==========================
    # SECTION 2: RECOMMENDATION PIPELINE
    # ==========================
    add_custom_heading(doc, "2. Core Machine Learning & Recommendation Pipeline", level=1)
    p = doc.add_paragraph("The recommendation engine is formulated as a multi-signal hybrid scoring objective that ranks 1,016 occupational profiles for any candidate without getting trapped by cold-start backgrounds or cross-domain career shifts.")
    p.paragraph_format.line_spacing = 1.15

    # EMBED IMAGE 2
    img2_path = str(IMG_DIR / "02_recommendation_pipeline.png")
    if os.path.exists(img2_path):
        p_img = doc.add_paragraph()
        p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_img.paragraph_format.space_before = Pt(8)
        p_img.paragraph_format.space_after = Pt(4)
        run_img = p_img.add_run()
        run_img.add_picture(img2_path, width=Inches(6.4))
        p_cap = doc.add_paragraph()
        p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_cap.paragraph_format.space_after = Pt(12)
        r_cap = p_cap.add_run("Figure 2: Multi-Signal Hybrid Scoring Engine and Vector Retrieval Flow")
        r_cap.font.size = Pt(8.5)
        r_cap.font.italic = True
        r_cap.font.color.rgb = RGBColor(100, 116, 139)

    add_callout(doc, [
        ("Mathematical Scoring Objective:\n", True, False, RGBColor(5, 150, 105)),
        ("FinalScore(c, P) = (0.35 * S_sem) + (0.20 * S_goal) + (0.10 * S_interest) + (0.25 * S_skill_proj) + (0.10 * S_riasec) - Penalties\n", True, False, RGBColor(15, 23, 42)),
        ("Where all positive weights sum strictly to 1.00 (100%). Empirically benchmarked across 28 cross-domain validation runs.", False, False, RGBColor(71, 85, 105))
    ], border_color="059669", bg_color="ECFDF5")

    add_custom_heading(doc, "Signal Component Breakdown", level=2)
    add_bullet(doc, "1. Semantic Similarity (35%): ", "384-dimensional dense cosine similarity using sentence-transformers/all-MiniLM-L6-v2 against synthesized profile query vectors.")
    add_bullet(doc, "2. Career Goal Alignment (20%): ", "Matches target goals against canonical titles, 5,000+ reported aliases, and suffix-stemmed token intersections (e.g. 'psychologist' <-> 'psychologists').")
    add_bullet(doc, "3. Personal Interest Alignment (10%): ", "Evaluates curiosity and exploratory domain affinities with neutral default (0.50) when no preference is selected.")
    add_bullet(doc, "4. Skills & Project Evidence (25%): ", "Calculates match using Tiered IDF Weights (Tier 1: 1.0-1.5, Tier 2: 2.5, Tier 3: 4.0). Verified practical projects receive a 1.4x bonus. Baseline denominator floor = 3.0.")
    add_bullet(doc, "5. Smooth 6D RIASEC Alignment (10%): ", "Normalized continuous 6-dimensional dot-product eliminates brittle discrete letter permutation cliffs.")

    # ==========================
    # SECTION 3: ELIGIBILITY & STATUTORY LICENSING
    # ==========================
    add_custom_heading(doc, "3. Education Classifier & Statutory Licensing Engine", level=1)
    p = doc.add_paragraph("A core design innovation is that academic degrees never act as punitive walls against aspirational exploration, but strictly govern statutory legal licensing compliance and transparent bridge pathways.")
    p.paragraph_format.line_spacing = 1.15

    # EMBED IMAGE 3
    img3_path = str(IMG_DIR / "03_eligibility_licensing_engine.png")
    if os.path.exists(img3_path):
        p_img = doc.add_paragraph()
        p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_img.paragraph_format.space_before = Pt(8)
        p_img.paragraph_format.space_after = Pt(4)
        run_img = p_img.add_run()
        run_img.add_picture(img3_path, width=Inches(6.4))
        p_cap = doc.add_paragraph()
        p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_cap.paragraph_format.space_after = Pt(12)
        r_cap = p_cap.add_run("Figure 3: Education Classifier and Real Statutory Licensing Verification Engine")
        r_cap.font.size = Pt(8.5)
        r_cap.font.italic = True
        r_cap.font.color.rgb = RGBColor(100, 116, 139)

    add_bullet(doc, "Word-Boundary Regex Guards: ", "Prevents substring misclassification (e.g. regex boundary prevents 'humanities' from matching ITI trades).")
    add_bullet(doc, "Advocates Act, 1961 (Law): ", "Enforces 3-Year LL.B. + All India Bar Exam (AIBE) registration before certifying legal eligibility.")
    add_bullet(doc, "National Medical Commission Act, 2019 (Medicine): ", "Enforces MBBS degree + State Medical Council registration for clinical physicians.")
    add_bullet(doc, "Chartered Accountants Act, 1949 (ICAI): ", "Recognizes commerce degrees for Direct Entry into ICAI Intermediate + 3-year Articleship.")
    add_bullet(doc, "AICTE Lateral Entry Regulations: ", "Formally recognizes 3-year Polytechnic Diplomas for direct admission into the 2nd year of B.Tech/B.E.")

    # ==========================
    # SECTION 4: GENERATIVE AI & ORCHESTRATION
    # ==========================
    add_custom_heading(doc, "4. Low-Latency Generative AI & LLM Orchestration", level=1)
    p = doc.add_paragraph("The LLM is strictly employed for natural conversation, diagnostic question answering, and resume data extraction—never as an unconstrained black box for scoring.")
    p.paragraph_format.line_spacing = 1.15

    # EMBED IMAGE 4
    img4_path = str(IMG_DIR / "04_generative_ai_orchestration.png")
    if os.path.exists(img4_path):
        p_img = doc.add_paragraph()
        p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_img.paragraph_format.space_before = Pt(8)
        p_img.paragraph_format.space_after = Pt(4)
        run_img = p_img.add_run()
        run_img.add_picture(img4_path, width=Inches(6.4))
        p_cap = doc.add_paragraph()
        p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_cap.paragraph_format.space_after = Pt(12)
        r_cap = p_cap.add_run("Figure 4: Groq Cloud Llama-3 Architecture with Circuit Breaker and Deterministic Fallbacks")
        r_cap.font.size = Pt(8.5)
        r_cap.font.italic = True
        r_cap.font.color.rgb = RGBColor(100, 116, 139)

    add_bullet(doc, "Groq Cloud API: ", "Ultra-low latency inference using Llama-3.3-70B-Versatile with temperature 0.0-0.2 for strict JSON extraction.")
    add_bullet(doc, "Token Budget Enforcer: ", "Limits input context to 12,000 characters to prevent free-tier context exhaustion.")
    add_bullet(doc, "Circuit Breaker Fallback: ", "If Groq experiences a 429 rate limit or 10.0s timeout, execution transitions seamlessly to rule-based matching without crashing the session.")

    # ==========================
    # SECTION 5: QUESTIONS FOR REVIEWER
    # ==========================
    add_custom_heading(doc, "5. Strategic Architecture Questions for the Senior AI/ML Reviewer", level=1)
    p = doc.add_paragraph("To guide our architectural discussions, we have framed 4 critical questions evaluating scalability, vector architecture, and learning-to-rank:")
    p.paragraph_format.line_spacing = 1.15

    add_callout(doc, [
        ("Question 1: Vector Search Scaling (In-Memory NumPy vs pgvector)\n", True, False, RGBColor(217, 119, 6)),
        ("Currently, 1,016 x 384 dot-product operations execute in Python RAM via NumPy (<5ms). Every worker loads the model and vector matrix into memory. Should we migrate vector storage to Supabase pgvector with an HNSW index, or maintain an in-memory/Redis vector cache to eliminate database round-trips?", False, False, RGBColor(30, 41, 59))
    ], border_color="D97706", bg_color="FFFBEB")

    add_callout(doc, [
        ("Question 2: Multi-Signal Weight Tuning (Heuristic vs Learning-to-Rank)\n", True, False, RGBColor(217, 119, 6)),
        ("Our 35/20/10/25/10 linear ensemble is calibrated across 28 benchmark profiles. Would you recommend transitioning to a Learning-to-Rank (LTR / LambdaMART) model or lightweight cross-encoder re-ranker trained on student saves/clicks, or does the transparent linear formula provide superior explainability for counseling?", False, False, RGBColor(30, 41, 59))
    ], border_color="D97706", bg_color="FFFBEB")

    add_callout(doc, [
        ("Question 3: Counselor Streaming Architecture\n", True, False, RGBColor(217, 119, 6)),
        ("Currently, counselor chat calls Groq synchronously, causing 3-5 second waiting states. What is the recommended production pattern: Server-Sent Events (SSE) via FastAPI StreamingResponse, or a persistent WebSocket channel?", False, False, RGBColor(30, 41, 59))
    ], border_color="D97706", bg_color="FFFBEB")

    add_callout(doc, [
        ("Question 4: Cross-Domain Skill Denominator Normalization\n", True, False, RGBColor(217, 119, 6)),
        ("O*NET has dense software tools for IT/Engineering, but fewer explicit tools for Arts, Teaching, and Healthcare Management. How do you recommend calibrating the skill denominator so tool-heavy candidates do not unfairly overshadow communication-heavy professions?", False, False, RGBColor(30, 41, 59))
    ], border_color="D97706", bg_color="FFFBEB")

    # Tech Stack Table
    add_custom_heading(doc, "6. Complete Technology Stack Specification", level=1)
    stack_tbl = doc.add_table(rows=7, cols=3)
    stack_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    stack_tbl.autofit = False
    stack_tbl.columns[0].width = Inches(1.8)
    stack_tbl.columns[1].width = Inches(2.3)
    stack_tbl.columns[2].width = Inches(2.4)
    
    headers = ["Layer", "Technology / Framework", "Architecture Role"]
    row_h = stack_tbl.rows[0]
    for i, h in enumerate(headers):
        c = row_h.cells[i]
        set_cell_background(c, "6D28D9")
        p = c.paragraphs[0]
        r = p.add_run(h)
        r.font.bold = True
        r.font.color.rgb = RGBColor(255, 255, 255)
        r.font.size = Pt(9.5)

    data = [
        ("Frontend SPA", "React 18, TypeScript, Vite, Tailwind", "Component-driven responsive student UI"),
        ("Backend Gateway", "Python 3.11, FastAPI, Uvicorn", "Async REST routing, validation & middleware"),
        ("Embedding Model", "sentence-transformers / all-MiniLM-L6-v2", "384-dimensional dense semantic retrieval"),
        ("Generative AI", "Groq Cloud API, Llama-3-70B-Versatile", "Low-latency diagnostic chat & resume parsing"),
        ("Database & Auth", "Supabase (PostgreSQL 15), RLS", "User authentication, profile & assessment store"),
        ("Taxonomy Dataset", "O*NET 31.0 Database (SOC 2018)", "1,016 occupations, 5,000+ alternate aliases")
    ]
    for row_idx, (l, t, d_role) in enumerate(data, start=1):
        row = stack_tbl.rows[row_idx]
        bg = "F8FAFC" if row_idx % 2 == 1 else "FFFFFF"
        for i, val in enumerate([l, t, d_role]):
            cell = row.cells[i]
            set_cell_background(cell, bg)
            set_cell_margins(cell, top=40, bottom=40, left=80, right=80)
            p = cell.paragraphs[0]
            r = p.add_run(val)
            r.font.size = Pt(9)
            if i == 0:
                r.font.bold = True

    doc.save(str(OUT_DOCX))
    print(f"Successfully generated Word Document: {OUT_DOCX}")

if __name__ == "__main__":
    build_docx()
