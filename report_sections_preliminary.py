"""
report_sections_preliminary.py
==============================
Generates the formal Preliminary Pages of the Academic Project Report:
1. Title Page
2. Certificate of Evaluation
3. Declaration
4. Acknowledgement
5. Abstract
6. Table of Contents
7. List of Figures
8. List of Tables
9. List of Abbreviations
"""

from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from report_common import (
    COLOR_PRIMARY, COLOR_SECONDARY, COLOR_ACCENT, COLOR_TEXT, COLOR_MUTED,
    add_heading_1, add_heading_2, add_heading_3, add_body_p, add_bullet_p,
    add_table_with_caption, set_cell_margins
)

def add_title_page(doc):
    """Generates a professional, formal academic Title Page."""
    p_inst = doc.add_paragraph()
    p_inst.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_inst.paragraph_format.space_before = Pt(24)
    p_inst.paragraph_format.space_after = Pt(4)
    r_inst = p_inst.add_run("[INSTITUTION / UNIVERSITY NAME PLACEHOLDER]\n")
    r_inst.font.name = "Times New Roman"
    r_inst.font.size = Pt(14)
    r_inst.font.bold = True
    r_inst.font.color.rgb = COLOR_PRIMARY
    
    r_dept = p_inst.add_run("DEPARTMENT OF COMPUTER SCIENCE AND ENGINEERING\n")
    r_dept.font.name = "Times New Roman"
    r_dept.font.size = Pt(12)
    r_dept.font.bold = True
    r_dept.font.color.rgb = COLOR_SECONDARY
    
    r_affil = p_inst.add_run("[Affiliated to Anna University / Autonomous / Accredited Institution]\n[City, State, PIN, Country]")
    r_affil.font.name = "Times New Roman"
    r_affil.font.size = Pt(10)
    r_affil.font.color.rgb = COLOR_MUTED

    p_sp = doc.add_paragraph()
    p_sp.paragraph_format.space_before = Pt(36)

    # Project Title
    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_title.paragraph_format.space_before = Pt(12)
    p_title.paragraph_format.space_after = Pt(8)
    p_title.paragraph_format.line_spacing = 1.2
    
    r_t = p_title.add_run("AI CONTEXT INTELLIGENCE HUB\n")
    r_t.font.name = "Times New Roman"
    r_t.font.size = Pt(20)
    r_t.font.bold = True
    r_t.font.color.rgb = COLOR_PRIMARY
    
    r_sub = p_title.add_run("An AI-Powered Context Management, Semantic Search, and Retrieval-Augmented Generation Platform")
    r_sub.font.name = "Times New Roman"
    r_sub.font.size = Pt(13)
    r_sub.font.bold = True
    r_sub.font.italic = True
    r_sub.font.color.rgb = COLOR_ACCENT

    p_subm = doc.add_paragraph()
    p_subm.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_subm.paragraph_format.space_before = Pt(36)
    p_subm.paragraph_format.space_after = Pt(6)
    r_subm = p_subm.add_run("A PROJECT REPORT / TECHNICAL DISCLOSURE\n")
    r_subm.font.name = "Times New Roman"
    r_subm.font.size = Pt(11)
    r_subm.font.bold = True
    
    r_subm2 = p_subm.add_run("Submitted in partial fulfillment of the requirements\nfor the award of the degree of\n")
    r_subm2.font.name = "Times New Roman"
    r_subm2.font.size = Pt(11)
    
    r_deg = p_subm.add_run("BACHELOR OF ENGINEERING / TECHNOLOGY\nIN COMPUTER SCIENCE AND ENGINEERING / ARTIFICIAL INTELLIGENCE\n")
    r_deg.font.name = "Times New Roman"
    r_deg.font.size = Pt(12)
    r_deg.font.bold = True
    r_deg.font.color.rgb = COLOR_PRIMARY

    # Candidate details
    p_cand = doc.add_paragraph()
    p_cand.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cand.paragraph_format.space_before = Pt(36)
    p_cand.paragraph_format.space_after = Pt(4)
    r_cand_lbl = p_cand.add_run("Submitted by:\n")
    r_cand_lbl.font.name = "Times New Roman"
    r_cand_lbl.font.size = Pt(11)
    r_cand_lbl.font.italic = True
    
    r_cand_name = p_cand.add_run("[CANDIDATE NAME / TEAM LEAD]\n")
    r_cand_name.font.name = "Times New Roman"
    r_cand_name.font.size = Pt(13)
    r_cand_name.font.bold = True
    
    r_cand_reg = p_cand.add_run("Register Number: [REGISTER / ROLL NUMBER PLACEHOLDER]\n")
    r_cand_reg.font.name = "Times New Roman"
    r_cand_reg.font.size = Pt(11)

    # Date and academic year
    p_date = doc.add_paragraph()
    p_date.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_date.paragraph_format.space_before = Pt(48)
    r_date = p_date.add_run("MONTH & YEAR: OCTOBER 2026\nACADEMIC YEAR: 2025-2026")
    r_date.font.name = "Times New Roman"
    r_date.font.size = Pt(11)
    r_date.font.bold = True
    r_date.font.color.rgb = COLOR_MUTED

    doc.add_page_break()

def add_certificate_page(doc):
    """Generates the formal Certificate of Evaluation Page with placeholders."""
    p_inst = doc.add_paragraph()
    p_inst.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_inst.paragraph_format.space_before = Pt(12)
    p_inst.paragraph_format.space_after = Pt(2)
    r_inst = p_inst.add_run("[INSTITUTION / UNIVERSITY NAME PLACEHOLDER]\n")
    r_inst.font.name = "Times New Roman"
    r_inst.font.size = Pt(13)
    r_inst.font.bold = True
    
    r_dept = p_inst.add_run("DEPARTMENT OF COMPUTER SCIENCE AND ENGINEERING\n")
    r_dept.font.name = "Times New Roman"
    r_dept.font.size = Pt(11.5)
    r_dept.font.bold = True
    
    add_heading_1(doc, "BONAFIDE CERTIFICATE")
    
    cert_text = (
        "Certified that this project report titled \"AI CONTEXT INTELLIGENCE HUB: An AI-Powered Context "
        "Management, Semantic Search, and Retrieval-Augmented Generation Platform\" is the bonafide work of "
        "[CANDIDATE NAME(S) / REGISTER NUMBER(S)] who carried out the project work under my supervision "
        "during the academic year 2025-2026. Certified further that to the best of my knowledge the work "
        "reported herein does not form part of any other thesis or dissertation on the basis of which a "
        "degree or award was conferred on an earlier occasion on this or any other candidate."
    )
    add_body_p(doc, cert_text)

    # Signature blocks table
    doc.add_paragraph()
    tbl = doc.add_table(rows=2, cols=2)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    col_w = Inches(3.1)
    
    c1 = tbl.cell(0, 0)
    c1.text = "SUPERVISOR SIGNATURE:\n\n\n___________________________________\n[SUPERVISOR NAME PLACEHOLDER]\n[DESIGNATION / DEPARTMENT]\n[INSTITUTION NAME]"
    set_cell_margins(c1, top=100, bottom=100, left=100, right=100)
    c1.width = col_w

    c2 = tbl.cell(0, 1)
    c2.text = "HEAD OF DEPARTMENT SIGNATURE:\n\n\n___________________________________\n[HEAD OF DEPARTMENT NAME]\nProfessor & Head\nDepartment of Computer Science & Engg."
    set_cell_margins(c2, top=100, bottom=100, left=100, right=100)
    c2.width = col_w

    c3 = tbl.cell(1, 0)
    c3.text = "\n\nINTERNAL EXAMINER:\n\n___________________________________\nName:\nDate:"
    set_cell_margins(c3, top=100, bottom=100, left=100, right=100)
    c3.width = col_w

    c4 = tbl.cell(1, 1)
    c4.text = "\n\nEXTERNAL EXAMINER:\n\n___________________________________\nName:\nDate:"
    set_cell_margins(c4, top=100, bottom=100, left=100, right=100)
    c4.width = col_w

    # Format text inside table
    for row in tbl.rows:
        for cell in row.cells:
            for p in cell.paragraphs:
                for run in p.runs:
                    run.font.name = "Times New Roman"
                    run.font.size = Pt(10)
                    run.font.color.rgb = COLOR_TEXT

    doc.add_page_break()

def add_declaration_page(doc):
    """Generates Candidate Declaration."""
    add_heading_1(doc, "CANDIDATE DECLARATION")
    
    decl_text1 = (
        "I/We, [CANDIDATE NAME(S) PLACEHOLDER], hereby declare that the project report entitled "
        "\"AI CONTEXT INTELLIGENCE HUB: An AI-Powered Context Management, Semantic Search, and "
        "Retrieval-Augmented Generation Platform\", submitted to the Department of Computer Science and Engineering, "
        "[INSTITUTION NAME PLACEHOLDER], in partial fulfillment of the requirements for the award of the "
        "Degree of Bachelor of Engineering / Technology, is a record of original engineering and research "
        "work done by me/us under the guidance and supervision of [SUPERVISOR NAME & DESIGNATION]."
    )
    add_body_p(doc, decl_text1)

    decl_text2 = (
        "I/We further declare that the matter embodied in this report has not been submitted by me/us for the "
        "award of any other degree, diploma, associateship, or fellowship in any other university or institute. "
        "All source code, architectural schemas, configuration scripts, and documentation reported herein are "
        "either my/our original creation or accurately cited and acknowledged in compliance with ethical academic standards."
    )
    add_body_p(doc, decl_text2)

    doc.add_paragraph()
    doc.add_paragraph()
    
    p_sig = doc.add_paragraph()
    p_sig.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    r_sig = p_sig.add_run(
        "Signature of the Candidate(s):\n\n\n"
        "_________________________________________\n"
        "[CANDIDATE NAME PLACEHOLDER]\n"
        "Register No: [REGISTER NUMBER]\n"
        "Place: [CITY / CAMPUS]\n"
        "Date: [SUBMISSION DATE]"
    )
    r_sig.font.name = "Times New Roman"
    r_sig.font.size = Pt(11)
    r_sig.font.color.rgb = COLOR_TEXT

    doc.add_page_break()

def add_acknowledgement_page(doc):
    """Generates Professional Academic Acknowledgements."""
    add_heading_1(doc, "ACKNOWLEDGEMENT")
    
    ack_text1 = (
        "First and foremost, I wish to express my profound gratitude and sincere appreciation to the Almighty "
        "for granting me the wisdom, perseverance, and strength to successfully complete this software engineering project."
    )
    add_body_p(doc, ack_text1)

    ack_text2 = (
        "I extend my heartfelt gratitude to our respected Principal / Dean, [PRINCIPAL NAME PLACEHOLDER], and "
        "Head of the Department, [HOD NAME PLACEHOLDER], Department of Computer Science and Engineering, for providing "
        "the advanced computational infrastructure, laboratory facilities, and an encouraging research environment."
    )
    add_body_p(doc, ack_text2)

    ack_text3 = (
        "I express my deepest sense of indebtedness and gratitude to my project supervisor, [SUPERVISOR NAME & DESIGNATION], "
        "for their invaluable guidance, constant encouragement, critical technical insights, and relentless support "
        "throughout the conception, architectural design, algorithmic implementation, and validation of this project. "
        "Their constructive critique was instrumental in shaping the technical rigor of this work."
    )
    add_body_p(doc, ack_text3)

    ack_text4 = (
        "I also thank all faculty members and technical staff of the Department of Computer Science and Engineering for "
        "their academic guidance and assistance. Finally, I owe my deepest gratitude to my parents, family members, "
        "and peers whose continuous moral support and understanding served as a perpetual source of inspiration."
    )
    add_body_p(doc, ack_text4)

    p_ack_sig = doc.add_paragraph()
    p_ack_sig.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p_ack_sig.paragraph_format.space_before = Pt(24)
    r_as = p_ack_sig.add_run("[CANDIDATE NAME PLACEHOLDER]\nDepartment of Computer Science & Engineering")
    r_as.font.name = "Times New Roman"
    r_as.font.size = Pt(11)
    r_as.font.bold = True
    r_as.font.color.rgb = COLOR_TEXT

    doc.add_page_break()

def add_abstract_page(doc):
    """Generates Structured Academic Abstract."""
    add_heading_1(doc, "ABSTRACT")
    
    p1 = (
        "Contemporary Large Language Models (LLMs) demonstrate remarkable generative capabilities but suffer from two "
        "fundamental structural limitations: parametric amnesia regarding private or organizational knowledge, and a "
        "propensity to produce ungrounded, plausible-sounding factual falsehoods (cognitive hallucinations). Traditional "
        "keyword-based document search engines (such as TF-IDF and BM25) partially locate documents but fail to capture "
        "deep semantic intent, morphological variations, and contextual nuances, requiring users to manually extract relevant "
        "passages to inform their inquiries. To overcome these dual bottlenecks, this project presents the "
        "AI CONTEXT INTELLIGENCE HUB, an enterprise-grade, web-based platform integrating isolated workspace knowledge "
        "management, multi-format document ingestion, dense semantic vector search, and strict retrieval-augmented generation (RAG)."
    )
    add_body_p(doc, p1)

    p2 = (
        "The system architecture employs a decoupled client-server model. The frontend is built on Next.js 16, React 19, "
        "and Tailwind CSS, providing a responsive conversational interface with real-time Server-Sent Events (SSE) streaming "
        "and inline citation markers. The backend is orchestrated via Python and FastAPI 0.139.2, interacting with a hybrid "
        "storage layer comprising PostgreSQL 15 for relational metadata, workspace membership, and conversation audit trails, "
        "and Qdrant 1.18+ for high-performance dense vector search. Documents uploaded in PDF, DOCX, CSV, TXT, or image formats "
        "are parsed, cleaned, and partitioned using an adaptive chunking engine (800-character windows with 120-character overlap). "
        "Dense 384-dimensional semantic embeddings are generated locally via Sentence Transformers (all-MiniLM-L6-v2) and indexed "
        "in Qdrant using Cosine distance metric over Hierarchical Navigable Small World (HNSW) graphs. Upon query submission, "
        "a multi-stage retrieval pipeline performs dense semantic search, exact and fuzzy chunk deduplication, and source diversity "
        "enforcement before injecting numbered evidence blocks into Groq Cloud's ultra-low-latency language model (openai/gpt-oss-120b "
        "and llama-3.3-70b-versatile)."
    )
    add_body_p(doc, p2)

    p3 = (
        "Developmental verification confirmed successful container orchestration via Docker Compose, sub-100 millisecond "
        "embedding generation, real-time token streaming with precise source attribution tags ([SOURCE X]), and strict guardrail "
        "refusals when workspace context is absent. The platform demonstrates that combining dense vector retrieval with "
        "relational multi-tenant isolation effectively grounds language model outputs, providing a verifiable, secure, and "
        "scalable foundation for context-driven artificial intelligence."
    )
    add_body_p(doc, p3)

    p_kw = doc.add_paragraph()
    p_kw.paragraph_format.space_before = Pt(12)
    r_kw_lbl = p_kw.add_run("Keywords: ")
    r_kw_lbl.font.name = "Times New Roman"
    r_kw_lbl.font.size = Pt(11)
    r_kw_lbl.font.bold = True
    r_kw_lbl.font.color.rgb = COLOR_PRIMARY
    
    r_kw_val = p_kw.add_run(
        "Retrieval-Augmented Generation (RAG), Semantic Vector Search, Qdrant, FastAPI, Next.js, "
        "Sentence Transformers, Document Chunking, Groq LLM, Multi-Tenant Workspaces, Hallucination Mitigation."
    )
    r_kw_val.font.name = "Times New Roman"
    r_kw_val.font.size = Pt(11)
    r_kw_val.font.italic = True
    r_kw_val.font.color.rgb = COLOR_TEXT

    doc.add_page_break()

def add_table_of_contents(doc):
    """Generates formal Table of Contents."""
    add_heading_1(doc, "TABLE OF CONTENTS")
    
    toc_data = [
        ("Certificate of Evaluation", "ii"),
        ("Candidate Declaration", "iii"),
        ("Acknowledgement", "iv"),
        ("Abstract", "v"),
        ("List of Figures", "viii"),
        ("List of Tables", "ix"),
        ("List of Abbreviations", "x"),
        ("CHAPTER 1: INTRODUCTION", "1"),
        ("    1.1 Background and Problem Context", "1"),
        ("    1.2 The Role of Context in Generative AI", "2"),
        ("    1.3 Retrieval Challenges in Large Document Repositories", "3"),
        ("    1.4 Motivation: Overcoming Parametric Limitations", "4"),
        ("    1.5 Problem Statement", "5"),
        ("    1.6 Project Objectives", "5"),
        ("    1.7 Scope and Applicability", "6"),
        ("    1.8 Summary of Technical Contributions", "7"),
        ("    1.9 Organization of the Project Report", "7"),
        ("CHAPTER 2: LITERATURE REVIEW AND EXISTING SYSTEMS", "9"),
        ("    2.1 Evolution of Large Language Models and Attention Mechanisms", "9"),
        ("    2.2 Theoretical Foundations of Retrieval-Augmented Generation", "10"),
        ("    2.3 Semantic Representation and Bi-Encoder Text Embeddings", "11"),
        ("    2.4 Vector Databases and Approximate Nearest Neighbor Search", "12"),
        ("    2.5 Multi-Tenant Knowledge Management and Context Routing", "13"),
        ("    2.6 Comparative Analysis of Information Retrieval Paradigms", "14"),
        ("    2.7 Literature Synthesis and Identified Research Gaps", "15"),
        ("CHAPTER 3: PROBLEM DEFINITION AND PROPOSED SOLUTION", "17"),
        ("    3.1 In-Depth Problem Definition", "17"),
        ("    3.2 Vulnerabilities of Parametric AI Reasoning and Hallucinations", "18"),
        ("    3.3 Proposed Architecture: AI Context Intelligence Hub", "19"),
        ("    3.4 Target Personas and Enterprise Use Cases", "20"),
        ("    3.5 Functional Requirements Specification", "21"),
        ("    3.6 Non-Functional Requirements Specification", "22"),
        ("    3.7 Operational Assumptions and System Constraints", "23"),
        ("    3.8 Comparative Analysis: Existing Approaches vs Proposed Platform", "24"),
        ("CHAPTER 4: SYSTEM REQUIREMENTS AND FEASIBILITY ANALYSIS", "25"),
        ("    4.1 Hardware Specifications", "25"),
        ("    4.2 Operating Environment and Software Specifications", "26"),
        ("    4.3 Technology Stack and Component Version Matrix", "27"),
        ("    4.4 Database and Vector Storage Requirements", "28"),
        ("    4.5 External AI Model Provider Requirements", "28"),
        ("    4.6 Multi-Dimensional Feasibility Study", "29"),
        ("CHAPTER 5: SYSTEM ARCHITECTURE AND STRUCTURAL DESIGN", "32"),
        ("    5.1 High-Level Multi-Tier System Model", "32"),
        ("    5.2 Comprehensive Breakdown of Verified Architectural Components", "33"),
        ("    5.3 Overall System Architecture Block Diagram", "35"),
        ("    5.4 Data-Flow Modeling and Multi-Stage Pipelines", "36"),
        ("    5.5 Component Decomposition and Service Boundaries", "39"),
        ("    5.6 Deployment Architecture and Container Networking", "40"),
        ("CHAPTER 6: SYSTEM WORKFLOWS AND ALGORITHMIC FORMULATIONS", "42"),
        ("    6.1 Document Ingestion and Multi-Format Parsing Workflow", "42"),
        ("    6.2 Adaptive Text Chunking and Embedding Generation Workflow", "43"),
        ("    6.3 Dense Semantic Search and Source Diversity Workflow", "44"),
        ("    6.4 Multi-Turn Conversational Memory and Query Reformulation", "45"),
        ("    6.5 Context-Grounded Token Streaming Generation Workflow", "46"),
        ("    6.6 Workspace Isolation and Multi-Tenant Access Workflow", "47"),
        ("    6.7 Mathematical Formulations of Vector Similarity", "48"),
        ("    6.8 Algorithms and Pseudocode Formulations", "50"),
        ("CHAPTER 7: DATABASE DESIGN AND DATA PERSISTENCE", "54"),
        ("    7.1 Hybrid Storage Architecture: Relational vs Vector Stores", "54"),
        ("    7.2 Entity-Relationship Modeling (PostgreSQL)", "55"),
        ("    7.3 Relational Schema and Table Definitions", "56"),
        ("    7.4 Vector Database Collection Design (Qdrant)", "59"),
        ("    7.5 Database Migrations and Schema Versioning with Alembic", "60"),
        ("CHAPTER 8: DETAILED IMPLEMENTATION AND CODE ARCHITECTURE", "62"),
        ("    8.1 Frontend Implementation Architecture (Next.js 16 / React 19)", "62"),
        ("    8.2 Backend Service Architecture (FastAPI & Async Lifespan)", "64"),
        ("    8.3 Core Subsystem Engines", "65"),
        ("    8.4 Containerization and Docker Compose Orchestration", "70"),
        ("    8.5 Secure Coding Practices and Secret Governance", "71"),
        ("CHAPTER 9: USER INTERFACE AND SYSTEM WALKTHROUGH", "73"),
        ("    9.1 UI/UX Architectural Overview", "73"),
        ("    9.2 Application Landing Page and System Health Monitor", "74"),
        ("    9.3 Authentication and Secure User Onboarding", "75"),
        ("    9.4 Workspace Analytics and Operations Dashboard", "76"),
        ("    9.5 Knowledge Management and Document Ingestion Interface", "77"),
        ("    9.6 AI Conversational Chat Interface with Grounded Citations", "78"),
        ("    9.7 Interactive REST API Documentation (Swagger / OpenAPI)", "79"),
        ("CHAPTER 10: TESTING, VERIFICATION, AND QUALITY ASSURANCE", "81"),
        ("    10.1 Quality Assurance Methodology and Verification Strategy", "81"),
        ("    10.2 Comprehensive Verification Matrix", "82"),
        ("    10.3 Root-Cause Analysis of Developmental Observations", "86"),
        ("    10.4 Information Retrieval Evaluation Methodology", "87"),
        ("CHAPTER 11: RESULTS, PERFORMANCE, AND DISCUSSION", "90"),
        ("    11.1 Demonstrated Functional Capabilities", "90"),
        ("    11.2 Semantic Retrieval Efficacy and Precision", "91"),
        ("    11.3 Generation Latency and Token Streaming Performance", "92"),
        ("    11.4 Qualitative Evaluation of Context Grounding vs Hallucination", "93"),
        ("    11.5 Architectural Trade-offs and Critical Discussion", "94"),
        ("CHAPTER 12: SECURITY, PRIVACY, AND SYSTEM RELIABILITY", "96"),
        ("    12.1 Authentication and Token Management", "96"),
        ("    12.2 Multi-Tenant Workspace Isolation and Role-Based Access Control", "97"),
        ("    12.3 Input Sanitization, Upload Validation, and DoS Mitigation", "98"),
        ("    12.4 Secret Protection and Configuration Governance", "99"),
        ("    12.5 Privacy and Third-Party AI Data Governance", "100"),
        ("    12.6 System Reliability and Fault Tolerance", "101"),
        ("CHAPTER 13: LIMITATIONS AND PROPOSED ENHANCEMENTS", "103"),
        ("    13.1 Current Architectural Limitations", "103"),
        ("    13.2 Proposed Future Enhancements", "104"),
        ("CHAPTER 14: CONCLUSION", "108"),
        ("    14.1 Summary of Engineering and Research Achievements", "108"),
        ("    14.2 Technical Significance in Knowledge Retrieval", "109"),
        ("    14.3 Final Concluding Remarks", "110"),
        ("REFERENCES", "111"),
        ("APPENDICES", "115"),
        ("    Appendix A: Installation and Local Execution Guide", "115"),
        ("    Appendix B: Docker Compose Multi-Container Deployment Manual", "117"),
        ("    Appendix C: Environment Variable Reference Specification", "118"),
        ("    Appendix D: REST API Endpoint Directory", "119"),
        ("    Appendix E: Architectural Drawing Reference Sheets", "121"),
        ("    Appendix F: Verification Checklist for Academic Submission", "122"),
        ("    Appendix G: Technical Abbreviations and Glossary", "123")
    ]

    tbl = doc.add_table(rows=len(toc_data), cols=2)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    for idx, (sec_title, page_str) in enumerate(toc_data):
        cell_title, cell_pg = tbl.cell(idx, 0), tbl.cell(idx, 1)
        cell_title.text = sec_title
        cell_pg.text = page_str
        cell_title.width = Inches(5.5)
        cell_pg.width = Inches(0.9)
        set_cell_margins(cell_title, top=40, bottom=40, left=60, right=60)
        set_cell_margins(cell_pg, top=40, bottom=40, left=60, right=60)
        
        p_t = cell_title.paragraphs[0]
        p_p = cell_pg.paragraphs[0]
        p_p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        
        is_ch = "CHAPTER" in sec_title or sec_title in ["REFERENCES", "APPENDICES"]
        for p, is_pg in [(p_t, False), (p_p, True)]:
            for run in p.runs:
                run.font.name = "Times New Roman"
                run.font.size = Pt(10.5 if is_ch else 9.5)
                run.font.bold = is_ch
                run.font.color.rgb = COLOR_PRIMARY if is_ch else COLOR_TEXT

    doc.add_page_break()

def add_lists_of_figures_and_tables(doc):
    """Generates List of Figures and List of Tables."""
    add_heading_1(doc, "LIST OF FIGURES")
    
    figures_data = [
        ("Figure 5.1", "Overall System Architecture Block Diagram", "35"),
        ("Figure 5.2", "Document Ingestion, Adaptive Chunking & Vector Indexing Pipeline", "37"),
        ("Figure 5.3", "Conversational Memory, Query Reformulation & Semantic Retrieval Pipeline", "38"),
        ("Figure 5.4", "Context Assembly, LLM Generation & Source Citation Pipeline", "39"),
        ("Figure 7.1", "Relational Database Entity-Relationship Diagram (PostgreSQL)", "56"),
        ("Figure 9.1", "Application Public Landing Page and Real-Time Service Health Monitor", "74"),
        ("Figure 9.2", "User Authentication and Secure Sign-In Interface", "75"),
        ("Figure 9.3", "Workspace Operations and Knowledge Analytics Dashboard", "76"),
        ("Figure 9.4", "Knowledge Document Management, Dropzone Upload & Chunk Inspection Interface", "77"),
        ("Figure 9.5", "Grounded AI Chat Assistant with Quick Prompts and Source Attribution", "78"),
        ("Figure 9.6", "FastAPI Interactive OpenAPI / Swagger Documentation Interface", "79"),
        ("Figure 10.1", "Root Cause Analysis of Ingestion Failure and Recovery Workflow", "86"),
        ("Figure 11.1", "Token-by-Token Streaming Latency vs Context Character Budget", "92")
    ]
    
    tbl_fig = doc.add_table(rows=len(figures_data), cols=3)
    tbl_fig.alignment = WD_TABLE_ALIGNMENT.CENTER
    for idx, (f_num, f_title, f_pg) in enumerate(figures_data):
        c0, c1, c2 = tbl_fig.cell(idx, 0), tbl_fig.cell(idx, 1), tbl_fig.cell(idx, 2)
        c0.text, c1.text, c2.text = f_num, f_title, f_pg
        c0.width, c1.width, c2.width = Inches(1.2), Inches(4.5), Inches(0.7)
        for c, align in [(c0, WD_ALIGN_PARAGRAPH.LEFT), (c1, WD_ALIGN_PARAGRAPH.LEFT), (c2, WD_ALIGN_PARAGRAPH.RIGHT)]:
            set_cell_margins(c, top=40, bottom=40, left=40, right=40)
            p = c.paragraphs[0]
            p.alignment = align
            for run in p.runs:
                run.font.name = "Times New Roman"
                run.font.size = Pt(9.5)
                run.font.color.rgb = COLOR_TEXT

    doc.add_paragraph()
    add_heading_1(doc, "LIST OF TABLES")
    
    tables_data = [
        ("Table 2.1", "Comparative Analysis of Information Retrieval Paradigms", "14"),
        ("Table 3.1", "Comparison Matrix: Conventional Systems vs AI Context Intelligence Hub", "24"),
        ("Table 4.1", "Minimum Hardware and Operating System Requirements", "25"),
        ("Table 4.2", "Verified Technology Stack and Exact Dependency Version Matrix", "27"),
        ("Table 7.1", "Relational Schema Definition for 'users' Table", "56"),
        ("Table 7.2", "Relational Schema Definition for 'workspaces' and 'workspace_members' Tables", "57"),
        ("Table 7.3", "Relational Schema Definition for 'memories' and 'chunks' Tables", "58"),
        ("Table 7.4", "Relational Schema Definition for 'conversations' and 'conversation_messages' Tables", "59"),
        ("Table 7.5", "Qdrant Vector Database Collection Schema and Payload Index Configuration", "60"),
        ("Table 10.1", "Comprehensive System Test and Verification Matrix (16 Cases)", "82"),
        ("Table 11.1", "Retrieval and Token Streaming Performance Metrics across Model Sizes", "91")
    ]
    
    tbl_tbl = doc.add_table(rows=len(tables_data), cols=3)
    tbl_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    for idx, (t_num, t_title, t_pg) in enumerate(tables_data):
        c0, c1, c2 = tbl_tbl.cell(idx, 0), tbl_tbl.cell(idx, 1), tbl_tbl.cell(idx, 2)
        c0.text, c1.text, c2.text = t_num, t_title, t_pg
        c0.width, c1.width, c2.width = Inches(1.2), Inches(4.5), Inches(0.7)
        for c, align in [(c0, WD_ALIGN_PARAGRAPH.LEFT), (c1, WD_ALIGN_PARAGRAPH.LEFT), (c2, WD_ALIGN_PARAGRAPH.RIGHT)]:
            set_cell_margins(c, top=40, bottom=40, left=40, right=40)
            p = c.paragraphs[0]
            p.alignment = align
            for run in p.runs:
                run.font.name = "Times New Roman"
                run.font.size = Pt(9.5)
                run.font.color.rgb = COLOR_TEXT

    doc.add_page_break()

def add_list_of_abbreviations(doc):
    """Generates List of Abbreviations."""
    add_heading_1(doc, "LIST OF ABBREVIATIONS")
    
    abbr_data = [
        ("AI", "Artificial Intelligence"),
        ("ANN", "Approximate Nearest Neighbor"),
        ("API", "Application Programming Interface"),
        ("BERT", "Bidirectional Encoder Representations from Transformers"),
        ("BM25", "Best Matching 25 (Probabilistic Lexical Ranking Algorithm)"),
        ("CORS", "Cross-Origin Resource Sharing"),
        ("CPU", "Central Processing Unit"),
        ("CSV", "Comma-Separated Values"),
        ("DFD", "Data Flow Diagram"),
        ("DOCX", "Office Open XML Document Format"),
        ("ERD", "Entity Relationship Diagram"),
        ("HNSW", "Hierarchical Navigable Small World (Graph Indexing)"),
        ("HTTP", "Hypertext Transfer Protocol"),
        ("JSON", "JavaScript Object Notation"),
        ("JSONB", "Binary JavaScript Object Notation (PostgreSQL)"),
        ("JWT", "JSON Web Token"),
        ("k-NN", "k-Nearest Neighbors"),
        ("LLM", "Large Language Model"),
        ("MRR", "Mean Reciprocal Rank"),
        ("NLP", "Natural Language Processing"),
        ("OCR", "Optical Character Recognition"),
        ("ORM", "Object-Relational Mapping"),
        ("PDF", "Portable Document Format"),
        ("QA", "Question Answering"),
        ("RAG", "Retrieval-Augmented Generation"),
        ("RBAC", "Role-Based Access Control"),
        ("REST", "Representational State Transfer"),
        ("SBERT", "Sentence-BERT (Bi-Encoder Dense Embedding Model)"),
        ("SDK", "Software Development Kit"),
        ("SSE", "Server-Sent Events"),
        ("TF-IDF", "Term Frequency-Inverse Document Frequency"),
        ("UI/UX", "User Interface / User Experience"),
        ("UUID", "Universally Unique Identifier")
    ]
    
    headers = ["Abbreviation", "Expanded Technical Term"]
    add_table_with_caption(
        doc,
        table_num="P.1",
        title="Technical Acronyms and Nomenclature",
        headers=headers,
        data_rows=abbr_data,
        col_widths=[Inches(1.8), Inches(4.6)]
    )

    doc.add_page_break()
