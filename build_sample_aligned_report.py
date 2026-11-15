"""
build_sample_aligned_report.py
==============================
Generates the Academic Project Report for AI CONTEXT INTELLIGENCE HUB
strictly following the sample report's chapter structure, visual formatting,
and page budget (target: 35-45 pages maximum).
"""

import os
import sys
import subprocess
import time
from pathlib import Path

import docx
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import qn, nsdecls

COLOR_PRIMARY = RGBColor(0, 0, 0)
COLOR_BORDER = "CBD5E1"

def set_cell_background(cell, hex_color):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_color}"/>')
    tcPr.append(shd)

def set_cell_margins(cell, top=100, bottom=100, left=140, right=140):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = parse_xml(
        f'<w:tcMar {nsdecls("w")}>'
        f'<w:top w:w="{top}" w:type="dxa"/>'
        f'<w:bottom w:w="{bottom}" w:type="dxa"/>'
        f'<w:left w:w="{left}" w:type="dxa"/>'
        f'<w:right w:w="{right}" w:type="dxa"/>'
        f'</w:tcMar>'
    )
    tcPr.append(tcMar)

def set_table_borders(table, border_color=COLOR_BORDER):
    tblPr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'<w:top w:val="single" w:sz="6" w:space="0" w:color="{border_color}"/>'
        f'<w:bottom w:val="single" w:sz="6" w:space="0" w:color="{border_color}"/>'
        f'<w:left w:val="none"/>'
        f'<w:right w:val="none"/>'
        f'<w:insideH w:val="single" w:sz="4" w:space="0" w:color="{border_color}"/>'
        f'<w:insideV w:val="none"/>'
        f'</w:tblBorders>'
    )
    tblPr.append(borders)

def init_styles(doc):
    section = doc.sections[0]
    section.page_width = Inches(8.27)
    section.page_height = Inches(11.69)
    section.top_margin = Inches(1.0)
    section.bottom_margin = Inches(1.0)
    section.left_margin = Inches(1.0)
    section.right_margin = Inches(1.0)
    section.different_first_page_header_footer = True

    style_normal = doc.styles['Normal']
    style_normal.font.name = 'Times New Roman'
    style_normal.font.size = Pt(12)
    style_normal.paragraph_format.line_spacing = 1.5
    style_normal.paragraph_format.space_after = Pt(6)
    style_normal.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

    footer = section.footer
    fp = footer.paragraphs[0]
    fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    fldSimple = OxmlElement('w:fldSimple')
    fldSimple.set(qn('w:instr'), 'PAGE')
    fp._p.append(fldSimple)

def add_chapter_title(doc, chapter_num, title):
    p1 = doc.add_paragraph()
    p1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p1.paragraph_format.space_before = Pt(16)
    p1.paragraph_format.space_after = Pt(4)
    p1.paragraph_format.keep_with_next = True
    r1 = p1.add_run(f"CHAPTER {chapter_num}")
    r1.font.name = "Times New Roman"
    r1.font.size = Pt(14)
    r1.font.bold = True

    p2 = doc.add_paragraph()
    p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p2.paragraph_format.space_before = Pt(2)
    p2.paragraph_format.space_after = Pt(14)
    p2.paragraph_format.keep_with_next = True
    r2 = p2.add_run(title)
    r2.font.name = "Times New Roman"
    r2.font.size = Pt(14)
    r2.font.bold = True

def add_sec(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(12)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    r.font.name = "Times New Roman"
    r.font.size = Pt(12)
    r.font.bold = True
    return p

def add_subsec(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    r.font.name = "Times New Roman"
    r.font.size = Pt(12)
    r.font.bold = True
    return p

def add_p(doc, text, bold_prefix=None):
    p = doc.add_paragraph()
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    if bold_prefix:
        r_pre = p.add_run(bold_prefix)
        r_pre.font.name = "Times New Roman"
        r_pre.font.size = Pt(12)
        r_pre.font.bold = True
    r = p.add_run(text)
    r.font.name = "Times New Roman"
    r.font.size = Pt(12)
    return p

def add_bullet(doc, text, bold_title=None):
    p = doc.add_paragraph(style='List Bullet')
    p.paragraph_format.line_spacing = 1.3
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    if bold_title:
        r_t = p.add_run(bold_title)
        r_t.font.name = "Times New Roman"
        r_t.font.size = Pt(11.5)
        r_t.font.bold = True
    r = p.add_run(text)
    r.font.name = "Times New Roman"
    r.font.size = Pt(11.5)
    return p

def add_fig(doc, img_path, fig_no_str, title_str, width=Inches(5.4)):
    if os.path.exists(img_path):
        p_img = doc.add_paragraph()
        p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_img.paragraph_format.space_before = Pt(8)
        p_img.paragraph_format.space_after = Pt(2)
        run_img = p_img.add_run()
        run_img.add_picture(img_path, width=width)
    p_cap = doc.add_paragraph()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.space_before = Pt(2)
    p_cap.paragraph_format.space_after = Pt(8)
    p_cap.paragraph_format.keep_with_next = True
    r = p_cap.add_run(f"Fig {fig_no_str} {title_str}")
    r.font.name = "Times New Roman"
    r.font.size = Pt(10)
    r.font.bold = True

def add_table_custom(doc, headers, rows, col_widths=None):
    tbl = doc.add_table(rows=len(rows) + 1, cols=len(headers))
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(tbl)
    for idx, h in enumerate(headers):
        c = tbl.cell(0, idx)
        c.text = h
        set_cell_background(c, "E2E8F0")
        set_cell_margins(c, 80, 80, 100, 100)
        p = c.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        for run in p.runs:
            run.font.name = "Times New Roman"
            run.font.size = Pt(9.5)
            run.font.bold = True
        if col_widths and idx < len(col_widths):
            c.width = col_widths[idx]
    for r_idx, r_data in enumerate(rows, start=1):
        bg = "FFFFFF" if r_idx % 2 == 1 else "F8FAFC"
        for c_idx, val in enumerate(r_data):
            c = tbl.cell(r_idx, c_idx)
            c.text = str(val)
            set_cell_background(c, bg)
            set_cell_margins(c, 60, 60, 80, 80)
            p = c.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            for run in p.runs:
                run.font.name = "Times New Roman"
                run.font.size = Pt(9)
            if col_widths and c_idx < len(col_widths):
                c.width = col_widths[c_idx]
    doc.add_paragraph().paragraph_format.space_after = Pt(4)

# ---------------------------------------------------------------------------
# PRELIMINARY PAGES (Sample Report Match)
# ---------------------------------------------------------------------------
def build_preliminary_pages(doc):
    # 1. TITLE PAGE
    p_t = doc.add_paragraph()
    p_t.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_t.paragraph_format.space_before = Pt(36)
    p_t.paragraph_format.space_after = Pt(4)
    r_t = p_t.add_run("AI CONTEXT INTELLIGENCE HUB:\nAN AI-POWERED CONTEXT MANAGEMENT, SEMANTIC SEARCH, AND RETRIEVAL-AUGMENTED GENERATION PLATFORM\n")
    r_t.font.name = "Times New Roman"
    r_t.font.size = Pt(14)
    r_t.font.bold = True

    p_proj = doc.add_paragraph()
    p_proj.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_proj.paragraph_format.space_before = Pt(28)
    p_proj.paragraph_format.space_after = Pt(24)
    r_proj = p_proj.add_run("19AMP401 PROJECT I REPORT\n\nSubmitted by\n")
    r_proj.font.name = "Times New Roman"
    r_proj.font.size = Pt(12)
    r_proj.font.bold = True

    p_names = doc.add_paragraph()
    p_names.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_names.paragraph_format.space_before = Pt(4)
    p_names.paragraph_format.space_after = Pt(36)
    p_names.paragraph_format.line_spacing = 1.3
    r_n = p_names.add_run(
        "SANTHOSH KUMAR S      (713522AM045)\n"
        "[TEAM MEMBER 2]       ([REGISTER NO 2])\n"
        "[TEAM MEMBER 3]       ([REGISTER NO 3])\n"
        "[TEAM MEMBER 4]       ([REGISTER NO 4])\n"
    )
    r_n.font.name = "Times New Roman"
    r_n.font.size = Pt(12)
    r_n.font.bold = True

    p_deg = doc.add_paragraph()
    p_deg.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_deg.paragraph_format.space_before = Pt(12)
    p_deg.paragraph_format.space_after = Pt(36)
    p_deg.paragraph_format.line_spacing = 1.2
    r_deg = p_deg.add_run(
        "in partial fulfillment for the award of the degree\nof\n"
        "BACHELOR OF TECHNOLOGY\nin\nARTIFICIAL INTELLIGENCE AND MACHINE LEARNING\n"
    )
    r_deg.font.name = "Times New Roman"
    r_deg.font.size = Pt(12)
    r_deg.font.bold = True

    p_inst = doc.add_paragraph()
    p_inst.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_inst.paragraph_format.space_before = Pt(12)
    r_i = p_inst.add_run("SNS COLLEGE OF TECHNOLOGY\n(AN AUTONOMOUS INSTITUTION)\nCOIMBATORE-641035\n\nDECEMBER 2025")
    r_i.font.name = "Times New Roman"
    r_i.font.size = Pt(12)
    r_i.font.bold = True

    doc.add_page_break()

    # 2. BONAFIDE CERTIFICATE
    p_c = doc.add_paragraph()
    p_c.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_c.paragraph_format.space_before = Pt(24)
    p_c.paragraph_format.space_after = Pt(24)
    r_c = p_c.add_run("BONAFIDE CERTIFICATE")
    r_c.font.name = "Times New Roman"
    r_c.font.size = Pt(14)
    r_c.font.bold = True

    add_p(
        doc,
        "Certified that this Project Report titled AI CONTEXT INTELLIGENCE HUB: AN AI-POWERED CONTEXT "
        "MANAGEMENT, SEMANTIC SEARCH, AND RETRIEVAL-AUGMENTED GENERATION PLATFORM is the bonafide work of:\n"
        "1. SANTHOSH KUMAR S (713522AM045)\n"
        "2. [TEAM MEMBER 2] ([REGISTER NO 2])\n"
        "3. [TEAM MEMBER 3] ([REGISTER NO 3])\n"
        "4. [TEAM MEMBER 4] ([REGISTER NO 4])\n"
        "who carried out the Project work under my supervision. Certified further, that to the best of my knowledge "
        "the work reported herein does not form part of any other project report or dissertation on the basis of which "
        "a degree or award was conferred on an earlier occasion on this or any other candidate."
    )

    doc.add_paragraph().paragraph_format.space_after = Pt(16)

    tbl_guide = doc.add_table(rows=1, cols=2)
    tbl_guide.alignment = WD_TABLE_ALIGNMENT.CENTER
    c1, c2 = tbl_guide.cell(0, 0), tbl_guide.cell(0, 1)
    c1.width, c2.width = Inches(3.2), Inches(3.2)
    c1.text = "PROJECT GUIDE\n\nMrs. S. DIVYA\nAssistant Professor,\nDepartment of Artificial Intelligence\nand Machine Learning,\nSNS College of Technology,\nCoimbatore-641035."
    c2.text = "HEAD OF THE DEPARTMENT\n\nDr. S. ANGEL LATHA MARY\nHead of the Department,\nDepartment of Artificial Intelligence\nand Machine Learning,\nSNS College of Technology,\nCoimbatore-641035."
    for c in [c1, c2]:
        for p in c.paragraphs:
            for run in p.runs:
                run.font.name = "Times New Roman"
                run.font.size = Pt(10.5)

    doc.add_paragraph().paragraph_format.space_after = Pt(28)
    p_viva = doc.add_paragraph()
    p_viva.paragraph_format.space_before = Pt(20)
    p_viva.paragraph_format.space_after = Pt(28)
    r_v = p_viva.add_run("Submitted for the Viva-Voce examination held at SNS College of Technology, on.....................")
    r_v.font.name = "Times New Roman"
    r_v.font.size = Pt(11)

    tbl_exam = doc.add_table(rows=1, cols=2)
    tbl_exam.alignment = WD_TABLE_ALIGNMENT.CENTER
    e1, e2 = tbl_exam.cell(0, 0), tbl_exam.cell(0, 1)
    e1.width, e2.width = Inches(3.2), Inches(3.2)
    e1.text = "Internal Examiner"
    e2.text = "External Examiner"
    for e in [e1, e2]:
        for p in e.paragraphs:
            for run in p.runs:
                run.font.name = "Times New Roman"
                run.font.size = Pt(11)
                run.font.bold = True

    doc.add_page_break()

    # 3. ABSTRACT (Page i)
    p_abs = doc.add_paragraph()
    p_abs.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_abs.paragraph_format.space_before = Pt(24)
    p_abs.paragraph_format.space_after = Pt(18)
    r_a = p_abs.add_run("ABSTRACT")
    r_a.font.name = "Times New Roman"
    r_a.font.size = Pt(14)
    r_a.font.bold = True

    add_p(
        doc,
        "Contemporary artificial intelligence applications face significant operational barriers when processing proprietary "
        "and multi-tenant documentation. While modern Large Language Models (LLMs) exhibit impressive fluency, they suffer "
        "from parametric amnesia regarding private records and are prone to cognitive hallucinations when queried on ungrounded "
        "facts. Traditional search techniques rely on exact keyword matches, failing to capture semantic context or synthesize "
        "structured answers. There is an urgent need for an intelligent, scalable context retrieval platform that unifies document "
        "processing, semantic memory storage, and grounded generative responses."
    )
    add_p(
        doc,
        "This project proposes the AI Context Intelligence Hub, an end-to-end, web-based platform designed to organize, process, "
        "retrieve, and synthesize contextual knowledge from private documents and workspace archives. The platform combines "
        "dense vector representations with cloud and containerized persistence. Using local Sentence Transformer bi-encoders "
        "(all-MiniLM-L6-v2), documents are parsed into semantically coherent overlapping chunks and indexed into Qdrant vector database "
        "using Cosine distance over HNSW graph structures. A decoupled FastAPI backend coordinates multi-tenant workspace isolation "
        "and PostgreSQL metadata storage, while a Next.js 16 / React 19 frontend delivers responsive conversational interfaces "
        "with real-time Server-Sent Events (SSE) token streaming."
    )
    add_p(
        doc,
        "The system incorporates strict epistemic grounding guardrails. When an inquiry is submitted, the platform executes "
        "semantic search, exact chunk deduplication, and source diversity filtering before supplying numbered evidence blocks to "
        "Groq Cloud's language processing units (openai/gpt-oss-120b and llama-3.3-70b-versatile). The assistant provides verifiable "
        "inline citations ([1], [2]) and immediately refuses ungrounded speculation when evidence is absent. By bridging private "
        "knowledge repositories with low-latency LLM synthesis, this project delivers an auditable, secure, and production-ready "
        "foundation for context-driven artificial intelligence."
    )

    doc.add_page_break()

    # 4. ACKNOWLEDGEMENT (Page ii)
    p_ack = doc.add_paragraph()
    p_ack.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_ack.paragraph_format.space_before = Pt(24)
    p_ack.paragraph_format.space_after = Pt(18)
    r_ack = p_ack.add_run("ACKNOWLEDGEMENT")
    r_ack.font.name = "Times New Roman"
    r_ack.font.size = Pt(14)
    r_ack.font.bold = True

    add_p(
        doc,
        "First and foremost, we extend our heartfelt gratitude to the Management of SNS College of Technology for providing "
        "us with all the necessary computational resources, laboratory facilities, and support to successfully complete this Project I."
    )
    add_p(
        doc,
        "We express our sincere thanks to our Principal, Dr. S. Chenthur Pandian, for his valuable guidance and constant "
        "encouragement throughout the course of this project."
    )
    add_p(
        doc,
        "We are deeply grateful to Dr. R. Sudhakaran, Final Year Cluster Head CS Stream, Dr. L. M. Nithya, Professor & Dean (CSE, IT & AIML), "
        "Dr. S. Angel Latha Mary, Professor & Head (IT & AIML), and Dr. S. Narayanan, IV Year HoD (IT & AIML), for their valuable "
        "suggestions, technical guidance, and positive support extended to us from the beginning to the completion of this project."
    )
    add_p(
        doc,
        "We express our sincere appreciation to our Project Coordinator, Ms. S. Rajarajeswari, Assistant Professor, Department of AIML, "
        "for her continuous encouragement and constructive reviews in carrying out this project effectively."
    )
    add_p(
        doc,
        "We take immense pleasure in expressing our profound gratitude to our Project Guide, Mrs. S. Divya, Assistant Professor, "
        "Department of AIML, for her remarkable guidance, insightful suggestions, and constant motivation, which helped us "
        "complete the project successfully and on time."
    )
    add_p(
        doc,
        "Finally, we extend our heartfelt thanks to all Faculty Members, Technical Staff, Parents, and Dear Friends for their "
        "moral support and encouragement throughout the completion of this Project-I."
    )

    doc.add_page_break()

    # 5. TABLE OF CONTENTS
    p_toc = doc.add_paragraph()
    p_toc.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_toc.paragraph_format.space_before = Pt(24)
    p_toc.paragraph_format.space_after = Pt(16)
    r_toc = p_toc.add_run("TABLE OF CONTENTS")
    r_toc.font.name = "Times New Roman"
    r_toc.font.size = Pt(14)
    r_toc.font.bold = True

    toc_items = [
        ("CHAPTER NO", "TITLE", "PAGE NO"),
        ("", "ABSTRACT", "i"),
        ("", "ACKNOWLEDGEMENT", "ii"),
        ("", "LIST OF FIGURES", "v"),
        ("1", "INTRODUCTION", "1"),
        ("", "1.1 OVERVIEW", "1"),
        ("", "1.2 PROBLEM STATEMENT", "6"),
        ("", "1.3 PURPOSE OF PROJECT", "8"),
        ("", "1.4 DOMAIN OVERVIEW", "12"),
        ("", "    1.4.1 ARTIFICIAL INTELLIGENCE & MACHINE LEARNING", "12"),
        ("", "    1.4.2 CLOUD COMPUTING & VECTOR DATABASES", "13"),
        ("", "    1.4.3 FULL STACK DEVELOPMENT", "14"),
        ("", "    1.4.4 DATA ANALYTICS AND VISUALIZATION", "15"),
        ("", "    1.4.5 NATURAL LANGUAGE PROCESSING & SEMANTIC RETRIEVAL", "16"),
        ("2", "LITERATURE SURVEY", "17"),
        ("3", "WORK DONE IN PHASE I", "23"),
        ("", "3.1 EXISTING SYSTEM", "23"),
        ("", "    3.1.1 CHARACTERISTICS OF EXISTING SYSTEM", "24"),
        ("", "    3.1.2 DRAWBACKS", "25"),
        ("", "3.2 PROPOSED SYSTEM", "26"),
        ("", "    3.2.1 KEY OBJECTIVES", "26"),
        ("", "    3.2.2 WORK DONE FOR PHASE I", "29"),
        ("", "3.3 SYSTEM ARCHITECTURE", "31"),
        ("", "3.4 SYSTEM WORKFLOW", "32"),
        ("", "3.5 BLOCK DIAGRAM", "33"),
        ("4", "SYSTEM REQUIREMENTS", "34"),
        ("", "4.1 SOFTWARE REQUIREMENTS", "35"),
        ("", "4.2 LIST OF MODULES", "36"),
        ("", "4.3 MODULE DESCRIPTION", "36"),
        ("", "4.4 DATASET COLLECTION & OUTPUT", "40"),
        ("", "4.5 FEATURE EXTRACTION", "43"),
        ("", "4.6 ALGORITHM", "44"),
        ("", "4.7 ACCURACY GENERATION AND PERFORMANCE TESTING", "46"),
        ("5", "CONCLUSION AND FUTURE WORK", "47"),
        ("", "5.1 CONCLUSION", "47"),
        ("", "5.2 FUTURE WORK", "47"),
        ("6", "APPENDIX 1", "48"),
        ("", "A1.1 SOFTWARE SPECIFICATION", "48"),
        ("", "APPENDIX 2", "49"),
        ("", "A2.1 SOURCE CODE", "49"),
        ("", "APPENDIX 3", "52"),
        ("", "A3.1 TEAM MEMBERS", "52"),
        ("7", "REFERENCES", "53")
    ]

    tbl_toc = doc.add_table(rows=len(toc_items), cols=3)
    tbl_toc.alignment = WD_TABLE_ALIGNMENT.CENTER
    for idx, (c_no, c_title, c_pg) in enumerate(toc_items):
        cell0, cell1, cell2 = tbl_toc.cell(idx, 0), tbl_toc.cell(idx, 1), tbl_toc.cell(idx, 2)
        cell0.text, cell1.text, cell2.text = c_no, c_title, c_pg
        cell0.width, cell1.width, cell2.width = Inches(1.2), Inches(4.5), Inches(0.8)
        set_cell_margins(cell0, 30, 30, 40, 40)
        set_cell_margins(cell1, 30, 30, 40, 40)
        set_cell_margins(cell2, 30, 30, 40, 40)
        p0, p1, p2 = cell0.paragraphs[0], cell1.paragraphs[0], cell2.paragraphs[0]
        p2.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        is_hdr = idx == 0
        is_ch = c_no != "" or c_title in ["ABSTRACT", "ACKNOWLEDGEMENT", "LIST OF FIGURES", "REFERENCES"]
        for p in [p0, p1, p2]:
            for run in p.runs:
                run.font.name = "Times New Roman"
                run.font.size = Pt(10 if not is_hdr else 10.5)
                run.font.bold = is_hdr or is_ch

    doc.add_page_break()

    # 6. LIST OF FIGURES (Page v)
    p_lof = doc.add_paragraph()
    p_lof.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_lof.paragraph_format.space_before = Pt(24)
    p_lof.paragraph_format.space_after = Pt(16)
    r_lof = p_lof.add_run("LIST OF FIGURES")
    r_lof.font.name = "Times New Roman"
    r_lof.font.size = Pt(14)
    r_lof.font.bold = True

    figures_list = [
        ("FIGURE NO", "TITLE", "PAGE NO"),
        ("3.5.1", "AI Context Intelligence Hub System Architecture Block Diagram", "33"),
        ("4.4.1", "UI/UX of Homepage and Real-Time System Health Monitor", "40"),
        ("4.4.2", "UI/UX of User Authentication and Secure Login Portal", "40"),
        ("4.4.3", "UI/UX of Workspace Analytics and Operations Dashboard", "41"),
        ("4.4.4", "UI/UX of Knowledge Management & Ingestion Dropzone", "41"),
        ("4.4.5", "UI/UX of Grounded AI Conversational Chat Assistant", "42"),
        ("A2.1.1", "Frontend Next.js Server-Sent Events Chat Stream Hook", "49"),
        ("A2.1.2", "Backend FastAPI RAG Streaming Endpoint Implementation", "50"),
        ("A2.1.3", "Adaptive Chunking Engine Implementation Code", "51"),
        ("A2.1.4", "Qdrant Vector Storage and Cosine Retrieval Engine Code", "51"),
        ("A3.1.1", "Team Members including Project Guide", "52")
    ]

    tbl_lof = doc.add_table(rows=len(figures_list), cols=3)
    tbl_lof.alignment = WD_TABLE_ALIGNMENT.CENTER
    for idx, (f_no, f_title, f_pg) in enumerate(figures_list):
        c0, c1, c2 = tbl_lof.cell(idx, 0), tbl_lof.cell(idx, 1), tbl_lof.cell(idx, 2)
        c0.text, c1.text, c2.text = f_no, f_title, f_pg
        c0.width, c1.width, c2.width = Inches(1.3), Inches(4.4), Inches(0.8)
        set_cell_margins(c0, 40, 40, 40, 40)
        set_cell_margins(c1, 40, 40, 40, 40)
        set_cell_margins(c2, 40, 40, 40, 40)
        p0, p1, p2 = c0.paragraphs[0], c1.paragraphs[0], c2.paragraphs[0]
        p2.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        is_hdr = idx == 0
        for p in [p0, p1, p2]:
            for run in p.runs:
                run.font.name = "Times New Roman"
                run.font.size = Pt(10 if not is_hdr else 10.5)
                run.font.bold = is_hdr

    doc.add_page_break()

print("Preliminary pages builder configured.")
