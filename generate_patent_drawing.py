"""
Patent Drawing Generator for AI Context Intelligence Hub
Produces official patent drawings in PDF format matching the standard Indian Patent Office (IPO) / USPTO patent drawing style.
"""

import os
import sys
import math
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.pdfgen import canvas
import pymupdf

def draw_arrow(c, x1, y1, x2, y2, head_width=6, head_length=7):
    """Draws a crisp line with a filled directional arrowhead at (x2, y2)."""
    c.setLineWidth(1.0)
    c.setStrokeColor(colors.black)
    c.setFillColor(colors.black)
    c.line(x1, y1, x2, y2)
    
    angle = math.atan2(y2 - y1, x2 - x1)
    
    tip_x = x2
    tip_y = y2
    
    left_x = tip_x - head_length * math.cos(angle) + (head_width / 2.0) * math.sin(angle)
    left_y = tip_y - head_length * math.sin(angle) - (head_width / 2.0) * math.cos(angle)
    
    right_x = tip_x - head_length * math.cos(angle) - (head_width / 2.0) * math.sin(angle)
    right_y = tip_y - head_length * math.sin(angle) + (head_width / 2.0) * math.cos(angle)
    
    path = c.beginPath()
    path.moveTo(tip_x, tip_y)
    path.lineTo(left_x, left_y)
    path.lineTo(right_x, right_y)
    path.close()
    c.drawPath(path, fill=1, stroke=0)

def draw_diamond(c, cx, cy, w, h):
    """Draws a decision diamond centered at (cx, cy) and resets text fill to black."""
    c.setLineWidth(1.0)
    c.setStrokeColor(colors.black)
    c.setFillColor(colors.white)
    
    path = c.beginPath()
    path.moveTo(cx, cy + h / 2.0)
    path.lineTo(cx + w / 2.0, cy)
    path.lineTo(cx, cy - h / 2.0)
    path.lineTo(cx - w / 2.0, cy)
    path.close()
    c.drawPath(path, fill=1, stroke=1)
    c.setFillColor(colors.black)

def draw_box(c, x, y, w, h):
    """Draws a clean black rectangular box with white background and resets text fill to black."""
    c.setLineWidth(1.0)
    c.setStrokeColor(colors.black)
    c.setFillColor(colors.white)
    c.rect(x, y, w, h, fill=1, stroke=1)
    c.setFillColor(colors.black)

def draw_rounded_box(c, x, y, w, h, r=8):
    """Draws a rounded rectangular box (terminal node) and resets text fill to black."""
    c.setLineWidth(1.0)
    c.setStrokeColor(colors.black)
    c.setFillColor(colors.white)
    c.roundRect(x, y, w, h, r, fill=1, stroke=1)
    c.setFillColor(colors.black)

def draw_header(c, width, height, app_no="", applicant="SNS College of Technology", total_pages=1, page_no=1):
    c.setFont("Times-Roman", 11)
    c.setFillColor(colors.black)
    
    left_margin = 72
    right_margin = width - 72
    header_y1 = height - 70
    header_y2 = height - 85
    
    # Left Header
    c.drawString(left_margin, header_y1, f"Application No: {app_no}")
    c.drawString(left_margin, header_y2, "Applicant:   ")
    c.setFont("Times-Bold", 11)
    c.drawString(left_margin + 65, header_y2, applicant)
    
    # Right Header
    c.setFont("Times-Roman", 11)
    c.drawRightString(right_margin, header_y1, f"Total no. of pages: {total_pages}")
    c.drawRightString(right_margin, header_y2, f"Page no. {page_no} of {total_pages}")

def draw_figure_label(c, cx, y, text="Figure 1"):
    c.setFont("Times-Bold", 13)
    c.setFillColor(colors.black)
    c.drawCentredString(cx, y, text)

# =========================================================================
# FIGURE 1: Overall System Architecture Block Diagram
# =========================================================================
def draw_figure_1(c, width, height):
    cx = width / 2.0
    main_box_w = 276
    
    # 1. USER INTERFACE
    b1_h = 44
    b1_y = 660
    b1_x = cx - (main_box_w / 2.0)
    draw_box(c, b1_x, b1_y, main_box_w, b1_h)
    
    c.setFont("Times-Bold", 10.5)
    c.drawCentredString(cx, b1_y + 26, "USER INTERFACE")
    c.setFont("Times-Roman", 9)
    c.drawCentredString(cx, b1_y + 11, "(Web App - Next.js 16 / React 19 - Chat, Citations, Workspaces)")

    # Arrow 1: Box 1 -> Box 2
    b2_h = 44
    b2_y = 576
    b2_x = cx - (main_box_w / 2.0)
    draw_arrow(c, cx, b1_y, cx, b2_y + b2_h)

    # 2. API GATEWAY / BACKEND
    draw_box(c, b2_x, b2_y, main_box_w, b2_h)
    c.setFont("Times-Bold", 10.5)
    c.drawCentredString(cx, b2_y + 26, "API GATEWAY / BACKEND")
    c.setFont("Times-Roman", 9)
    c.drawCentredString(cx, b2_y + 11, "(FastAPI / Python 3.11 / REST & SSE Streaming)")

    # 3. 4 PARALLEL MODULE BOXES
    sub_box_w = 72
    sub_box_h = 48
    sub_gap = 8
    total_sub_w = 4 * sub_box_w + 3 * sub_gap  # 312 pt
    sub_start_x = cx - (total_sub_w / 2.0)      # cx - 156
    sub_y = 488

    sub_boxes = [
        ("QUERY REFORMULATION", "(Two-Tier Gating &", "LLM Rewrite)"),
        ("VECTOR RETRIEVAL", "(Dense Embeddings &", "Qdrant Cosine)"),
        ("DIVERSITY FILTER", "(Lexical Re-ranking &", "Max Chunks/Doc)"),
        ("ROLLING COMPACTOR", "(30-Msg Compaction &", "Token Budget)")
    ]

    sub_centers = []
    for i, (title, line2, line3) in enumerate(sub_boxes):
        bx = sub_start_x + i * (sub_box_w + sub_gap)
        bcx = bx + (sub_box_w / 2.0)
        sub_centers.append(bcx)
        
        draw_box(c, bx, sub_y, sub_box_w, sub_box_h)
        
        words = title.split()
        if len(words) == 2:
            c.setFont("Times-Bold", 6.8)
            c.drawCentredString(bcx, sub_y + 35, words[0])
            c.drawCentredString(bcx, sub_y + 26, words[1])
        else:
            c.setFont("Times-Bold", 7.0)
            c.drawCentredString(bcx, sub_y + 30, title)
            
        c.setFont("Times-Roman", 6.5)
        c.drawCentredString(bcx, sub_y + 16, line2)
        c.drawCentredString(bcx, sub_y + 7, line3)
        
        # Downward vertical arrow from Box 2 into each parallel box
        draw_arrow(c, bcx, b2_y, bcx, sub_y + sub_box_h)

    # 4. CONVERGING BUS LINES TO DATA PROCESSING
    junction_y = 452
    c.setLineWidth(1.0)
    c.setStrokeColor(colors.black)
    
    # Slanted lines from the 4 box bottoms to the junction bar
    c.line(sub_centers[0], sub_y, cx - 44, junction_y)
    c.line(sub_centers[1], sub_y, cx - 14, junction_y)
    c.line(sub_centers[2], sub_y, cx + 14, junction_y)
    c.line(sub_centers[3], sub_y, cx + 44, junction_y)
    
    # Horizontal bus bar
    c.line(cx - 44, junction_y, cx + 44, junction_y)
    
    # Arrow into Box 4
    b4_h = 44
    b4_y = 372
    b4_x = cx - (main_box_w / 2.0)
    draw_arrow(c, cx, junction_y, cx, b4_y + b4_h)

    # 5. DATA PROCESSING
    draw_box(c, b4_x, b4_y, main_box_w, b4_h)
    c.setFont("Times-Bold", 10.5)
    c.drawCentredString(cx, b4_y + 26, "DATA PROCESSING")
    c.setFont("Times-Roman", 9)
    c.drawCentredString(cx, b4_y + 11, "(Data Cleaning, Adaptive Chunking, Refusal Guardrails)")

    # Arrow 4: Box 4 -> Box 5
    b5_h = 80
    b5_y = 252
    b5_x = cx - (main_box_w / 2.0)
    draw_arrow(c, cx, b4_y, cx, b5_y + b5_h)

    # 6. DATABASE LAYER
    draw_box(c, b5_x, b5_y, main_box_w, b5_h)
    c.setFont("Times-Bold", 10.5)
    c.drawCentredString(cx, b5_y + 64, "DATABASE LAYER")
    
    c.setFont("Times-Roman", 8.5)
    indent_x = b5_x + 28
    c.drawString(indent_x, b5_y + 48, "- Relational DB (Users, Workspaces, Conversations)")
    c.drawString(indent_x, b5_y + 35, "- Dense Vector Store (Qdrant / Tenant Isolated Payloads)")
    c.drawString(indent_x, b5_y + 22, "- Document & Chunk Metadata Storage")
    c.drawCentredString(cx, b5_y + 8, "(PostgreSQL / SQLAlchemy 2.0 / Qdrant)")

    # Arrow 5: Box 5 -> Box 6
    b6_h = 60
    b6_y = 152
    b6_x = cx - (main_box_w / 2.0)
    draw_arrow(c, cx, b5_y, cx, b6_y + b6_h)

    # 7. EXTERNAL DATA SOURCES
    draw_box(c, b6_x, b6_y, main_box_w, b6_h)
    c.setFont("Times-Bold", 10.5)
    c.drawCentredString(cx, b6_y + 44, "EXTERNAL DATA SOURCES & AI")
    
    c.setFont("Times-Roman", 8.5)
    indent_x6 = b6_x + 28
    c.drawString(indent_x6, b6_y + 28, "- Generative AI Models (Groq Cloud API - LLaMA-3.3-70B)")
    c.drawString(indent_x6, b6_y + 15, "- Multi-Format Document Ingestion (PDF, DOCX, CSV, OCR)")

    # 8. FIGURE 1 LABEL
    draw_figure_label(c, cx, 102, "Figure 1")

# =========================================================================
# FIGURE 2: Two-Tier Query Dependency Gating Flowchart
# =========================================================================
def draw_figure_2(c, width, height):
    cx = width / 2.0
    
    # 1. Start Node
    s_w, s_h = 130, 30
    s_y = 675
    draw_rounded_box(c, cx - s_w/2.0, s_y, s_w, s_h)
    c.setFont("Times-Bold", 10)
    c.drawCentredString(cx, s_y + 10, "START: Receive Query")
    
    # Arrow to Receive Input Box
    box_w, box_h = 240, 36
    b1_y = 608
    draw_arrow(c, cx, s_y, cx, b1_y + box_h)
    
    # 2. Extract Query & History
    draw_box(c, cx - box_w/2.0, b1_y, box_w, box_h)
    c.setFont("Times-Bold", 9.5)
    c.drawCentredString(cx, b1_y + 21, "PARSE INCOMING REQUEST")
    c.setFont("Times-Roman", 8.5)
    c.drawCentredString(cx, b1_y + 8, "Extract Input Query (Q) & Dialogue History (H)")
    
    # Arrow to Decision Diamond
    d_w, d_h = 260, 68
    d_y = 512
    draw_arrow(c, cx, b1_y, cx, d_y + d_h/2.0)
    
    # 3. Decision Diamond: IsDependent(Q, H)?
    draw_diamond(c, cx, d_y, d_w, d_h)
    c.setFont("Times-Bold", 8.0)
    c.drawCentredString(cx, d_y + 9, "HEURISTIC DEPENDENCY GATING")
    c.setFont("Times-Roman", 7.0)
    c.drawCentredString(cx, d_y - 2, "Contains Pronouns (W_dep) OR Phrases (P_dep)")
    c.drawCentredString(cx, d_y - 13, "OR Query Token Count < 3?")
    
    # Left Branch: NO (Standalone Query)
    left_x = cx - 176
    left_box_w = 114
    left_box_h = 44
    left_y = 410
    c.line(cx - d_w/2.0, d_y, left_x, d_y)
    draw_arrow(c, left_x, d_y, left_x, left_y + left_box_h)
    c.setFont("Times-Bold", 9)
    c.drawString(cx - d_w/2.0 - 24, d_y + 5, "NO")
    
    draw_box(c, left_x - left_box_w/2.0, left_y, left_box_w, left_box_h)
    c.setFont("Times-Bold", 8)
    c.drawCentredString(left_x, left_y + 28, "STANDALONE QUERY")
    c.setFont("Times-Roman", 7)
    c.drawCentredString(left_x, left_y + 17, "Assign Q_standalone = Q")
    c.drawCentredString(left_x, left_y + 7, "(Bypass LLM: -400ms Latency)")
    
    # Right Branch: YES (Dependent Query)
    right_x = cx + 176
    right_box_w = 118
    right_box_h = 44
    right_y = 410
    c.line(cx + d_w/2.0, d_y, right_x, d_y)
    draw_arrow(c, right_x, d_y, right_x, right_y + right_box_h)
    c.setFont("Times-Bold", 9)
    c.drawString(cx + d_w/2.0 + 8, d_y + 5, "YES")
    
    draw_box(c, right_x - right_box_w/2.0, right_y, right_box_w, right_box_h)
    c.setFont("Times-Bold", 8)
    c.drawCentredString(right_x, right_y + 28, "LLM REFORMULATION")
    c.setFont("Times-Roman", 7)
    c.drawCentredString(right_x, right_y + 17, "Condition on Recent Turns (H)")
    c.drawCentredString(right_x, right_y + 7, "Resolve Antecedents & Pronouns")
    
    # Converge into Vector Search Box
    v_box_w = 260
    v_box_h = 42
    v_y = 315
    
    c.line(left_x, left_y, left_x, v_y + v_box_h + 20)
    c.line(right_x, right_y, right_x, v_y + v_box_h + 20)
    c.line(left_x, v_y + v_box_h + 20, right_x, v_y + v_box_h + 20)
    draw_arrow(c, cx, v_y + v_box_h + 20, cx, v_y + v_box_h)
    
    # 4. Dense Vector Retrieval
    draw_box(c, cx - v_box_w/2.0, v_y, v_box_w, v_box_h)
    c.setFont("Times-Bold", 9.5)
    c.drawCentredString(cx, v_y + 25, "DENSE VECTOR RETRIEVAL (QDRANT)")
    c.setFont("Times-Roman", 8.5)
    c.drawCentredString(cx, v_y + 10, "SentenceTransformers 384-D + Workspace Payload Filter")
    
    # Arrow to Hybrid Scoring & Diversity Filter
    h_box_w = 260
    h_box_h = 42
    h_y = 235
    draw_arrow(c, cx, v_y, cx, h_y + h_box_h)
    
    # 5. Hybrid Scoring & Diversity Filter
    draw_box(c, cx - h_box_w/2.0, h_y, h_box_w, h_box_h)
    c.setFont("Times-Bold", 9.5)
    c.drawCentredString(cx, h_y + 25, "HYBRID RE-RANK & DIVERSITY FILTER")
    c.setFont("Times-Roman", 8.5)
    c.drawCentredString(cx, h_y + 10, "Lexical Match Boost (min +0.20) + Max 3 Chunks/Document")
    
    # Arrow to Terminal Node
    e_y = 155
    draw_arrow(c, cx, h_y, cx, e_y + s_h)
    
    # 6. End Node
    draw_rounded_box(c, cx - s_w/2.0, e_y, s_w, s_h)
    c.setFont("Times-Bold", 10)
    c.drawCentredString(cx, e_y + 10, "OUTPUT CONTEXT")
    
    draw_figure_label(c, cx, 102, "Figure 2")

# =========================================================================
# FIGURE 3: Document Ingestion, Cleaning & Adaptive Chunking Pipeline
# =========================================================================
def draw_figure_3(c, width, height):
    cx = width / 2.0
    box_w = 260
    
    # 1. Start Node: Document Ingestion
    s_w, s_h = 160, 30
    s_y = 675
    draw_rounded_box(c, cx - s_w/2.0, s_y, s_w, s_h)
    c.setFont("Times-Bold", 10)
    c.drawCentredString(cx, s_y + 10, "DOCUMENT INGESTION")
    
    # Step 1: MIME Type & Format Routing
    b1_h = 44
    b1_y = 595
    draw_arrow(c, cx, s_y, cx, b1_y + b1_h)
    draw_box(c, cx - box_w/2.0, b1_y, box_w, b1_h)
    c.setFont("Times-Bold", 9.5)
    c.drawCentredString(cx, b1_y + 26, "MULTI-FORMAT DOCUMENT PARSER")
    c.setFont("Times-Roman", 8.5)
    c.drawCentredString(cx, b1_y + 11, "MIME Detection: PyMuPDF (PDF), python-docx, CSV, OCR")

    # Step 2: Unicode & Layout-Preserving Cleaning
    b2_h = 44
    b2_y = 515
    draw_arrow(c, cx, b1_y, cx, b2_y + b2_h)
    draw_box(c, cx - box_w/2.0, b2_y, box_w, b2_h)
    c.setFont("Times-Bold", 9.5)
    c.drawCentredString(cx, b2_y + 26, "TEXT CLEANING & NORMALIZATION")
    c.setFont("Times-Roman", 8.5)
    c.drawCentredString(cx, b2_y + 11, "NFKC Unicode Normalization, Whitespace Collapse, Table Retain")

    # Step 3: Recursive Adaptive Chunking
    b3_h = 48
    b3_y = 431
    draw_arrow(c, cx, b2_y, cx, b3_y + b3_h)
    draw_box(c, cx - box_w/2.0, b3_y, box_w, b3_h)
    c.setFont("Times-Bold", 9.5)
    c.drawCentredString(cx, b3_y + 30, "ADAPTIVE RECURSIVE CHUNKER")
    c.setFont("Times-Roman", 8.5)
    c.drawCentredString(cx, b3_y + 17, "Target Size: 800 Chars | Overlap: 120 Chars")
    c.drawCentredString(cx, b3_y + 6, "Preserve Sentence & Word Boundaries + Explicit Offsets")

    # Step 4: Neural Dense Embedding
    b4_h = 44
    b4_y = 351
    draw_arrow(c, cx, b3_y, cx, b4_y + b4_h)
    draw_box(c, cx - box_w/2.0, b4_y, box_w, b4_h)
    c.setFont("Times-Bold", 9.5)
    c.drawCentredString(cx, b4_y + 26, "NEURAL DENSE EMBEDDING")
    c.setFont("Times-Roman", 8.5)
    c.drawCentredString(cx, b4_y + 11, "all-MiniLM-L6-v2 (384-D Normalized Vectors, In-Memory LRU)")

    # Step 5: Dual Storage Persistence
    b5_h = 60
    b5_y = 255
    draw_arrow(c, cx, b4_y, cx, b5_y + b5_h)
    draw_box(c, cx - box_w/2.0, b5_y, box_w, b5_h)
    c.setFont("Times-Bold", 9.5)
    c.drawCentredString(cx, b5_y + 44, "DUAL PERSISTENCE STORAGE")
    c.setFont("Times-Roman", 8.5)
    c.drawString(cx - box_w/2.0 + 20, b5_y + 28, "• PostgreSQL: Chunks Table (Foreign Keys, Offsets, Text)")
    c.drawString(cx - box_w/2.0 + 20, b5_y + 14, "• Qdrant: Indexed Vectors with Multi-Tenant Payload Filters")

    # Step 6: Complete Node
    e_y = 175
    draw_arrow(c, cx, b5_y, cx, e_y + s_h)
    draw_rounded_box(c, cx - s_w/2.0, e_y, s_w, s_h)
    c.setFont("Times-Bold", 10)
    c.drawCentredString(cx, e_y + 10, "INGESTION COMPLETED")

    draw_figure_label(c, cx, 102, "Figure 3")

# =========================================================================
# FIGURE 4: Rolling Compaction & Grounded SSE Generation Flowchart
# =========================================================================
def draw_figure_4(c, width, height):
    cx = width / 2.0
    box_w = 270
    
    # 1. Start Node
    s_w, s_h = 170, 30
    s_y = 675
    draw_rounded_box(c, cx - s_w/2.0, s_y, s_w, s_h)
    c.setFont("Times-Bold", 10)
    c.drawCentredString(cx, s_y + 10, "CONVERSATIONAL INQUIRY")

    # Step 1: Idempotency & Branching Check
    b1_h = 44
    b1_y = 595
    draw_arrow(c, cx, s_y, cx, b1_y + b1_h)
    draw_box(c, cx - box_w/2.0, b1_y, box_w, b1_h)
    c.setFont("Times-Bold", 9.5)
    c.drawCentredString(cx, b1_y + 26, "IDEMPOTENT REQUEST GATEWAY")
    c.setFont("Times-Roman", 8.5)
    c.drawCentredString(cx, b1_y + 11, "Validate Client UUID & replaces_message_id Pointer")

    # Step 2: Decision Grounding / Similarity Check
    d_w, d_h = 260, 68
    d_y = 502
    draw_arrow(c, cx, b1_y, cx, d_y + d_h/2.0)
    draw_diamond(c, cx, d_y, d_w, d_h)
    c.setFont("Times-Bold", 8.0)
    c.drawCentredString(cx, d_y + 9, "GROUNDING SIMILARITY CHECK")
    c.setFont("Times-Roman", 7.0)
    c.drawCentredString(cx, d_y - 2, "Candidate Chunks Found AND")
    c.drawCentredString(cx, d_y - 13, "Top Similarity Score >= 0.20?")

    # Left: NO -> Deterministic Refusal
    left_x = cx - 180
    left_w, left_h = 104, 42
    left_y = 405
    c.line(cx - d_w/2.0, d_y, left_x, d_y)
    draw_arrow(c, left_x, d_y, left_x, left_y + left_h)
    c.setFont("Times-Bold", 9)
    c.drawString(cx - d_w/2.0 - 24, d_y + 5, "NO")
    
    draw_box(c, left_x - left_w/2.0, left_y, left_w, left_h)
    c.setFont("Times-Bold", 7.8)
    c.drawCentredString(left_x, left_y + 26, "REFUSAL GUARDRAIL")
    c.setFont("Times-Roman", 6.8)
    c.drawCentredString(left_x, left_y + 15, "Short-circuit Generative LLM")
    c.drawCentredString(left_x, left_y + 6, "Emit Grounding Refusal")

    # Right: YES -> Context Formatting & Compaction Check
    right_x = cx + 180
    right_w, right_h = 112, 42
    right_y = 405
    c.line(cx + d_w/2.0, d_y, right_x, d_y)
    draw_arrow(c, right_x, d_y, right_x, right_y + right_h)
    c.setFont("Times-Bold", 9)
    c.drawString(cx + d_w/2.0 + 8, d_y + 5, "YES")
    
    draw_box(c, right_x - right_w/2.0, right_y, right_w, right_h)
    c.setFont("Times-Bold", 7.8)
    c.drawCentredString(right_x, right_y + 26, "CONTEXT COMPACTOR")
    c.setFont("Times-Roman", 6.8)
    c.drawCentredString(right_x, right_y + 15, "Count >= 30 Messages?")
    c.drawCentredString(right_x, right_y + 6, "Compress Pre-12 Msg History")

    # Converge into Prompt Assembly
    p_w, p_h = 260, 44
    p_y = 312
    c.line(left_x, left_y, left_x, p_y + p_h + 20)
    c.line(right_x, right_y, right_x, p_y + p_h + 20)
    c.line(left_x, p_y + p_h + 20, right_x, p_y + p_h + 20)
    draw_arrow(c, cx, p_y + p_h + 20, cx, p_y + p_h)

    # Step 3: Prompt Assembly
    draw_box(c, cx - p_w/2.0, p_y, p_w, p_h)
    c.setFont("Times-Bold", 9.5)
    c.drawCentredString(cx, p_y + 26, "GROUNDED PROMPT ASSEMBLY")
    c.setFont("Times-Roman", 8.5)
    c.drawCentredString(cx, p_y + 11, "16K Character Budget + Strict Citation Tags [1]..[N]")

    # Step 4: Real-Time SSE Streaming
    s_box_h = 44
    s_box_y = 232
    draw_arrow(c, cx, p_y, cx, s_box_y + s_box_h)
    draw_box(c, cx - p_w/2.0, s_box_y, p_w, s_box_h)
    c.setFont("Times-Bold", 9.5)
    c.drawCentredString(cx, s_box_y + 26, "REAL-TIME SSE STREAMING (GROQ LLM)")
    c.setFont("Times-Roman", 8.5)
    c.drawCentredString(cx, s_box_y + 11, "Events: metadata -> sources -> token -> done -> close")

    # Step 5: Terminal Node
    e_y = 152
    draw_arrow(c, cx, s_box_y, cx, e_y + s_h)
    draw_rounded_box(c, cx - s_w/2.0, e_y, s_w, s_h)
    c.setFont("Times-Bold", 10)
    c.drawCentredString(cx, e_y + 10, "RESPONSE STREAM COMPLETE")

    draw_figure_label(c, cx, 102, "Figure 4")

# =========================================================================
# PDF BUILDERS
# =========================================================================
def build_figure_1_pdf(pdf_path="AI_Context_Intelligence_Hub_Patent_Drawing.pdf", applicant="SNS College of Technology", app_no=""):
    """Generates the single-sheet patent drawing matching the uploaded sample."""
    c = canvas.Canvas(pdf_path, pagesize=A4)
    width, height = A4
    draw_header(c, width, height, app_no=app_no, applicant=applicant, total_pages=1, page_no=1)
    draw_figure_1(c, width, height)
    c.showPage()
    c.save()
    print(f"Generated Figure 1 Drawing PDF: {pdf_path}")

def build_complete_patent_drawings_pdf(pdf_path="AI_Context_Intelligence_Hub_Patent_Drawings_Complete.pdf", applicant="SNS College of Technology", app_no=""):
    """Generates the complete 4-figure patent drawing set."""
    c = canvas.Canvas(pdf_path, pagesize=A4)
    width, height = A4
    total_pages = 4
    
    # Sheet 1: Figure 1
    draw_header(c, width, height, app_no=app_no, applicant=applicant, total_pages=total_pages, page_no=1)
    draw_figure_1(c, width, height)
    c.showPage()
    
    # Sheet 2: Figure 2
    draw_header(c, width, height, app_no=app_no, applicant=applicant, total_pages=total_pages, page_no=2)
    draw_figure_2(c, width, height)
    c.showPage()
    
    # Sheet 3: Figure 3
    draw_header(c, width, height, app_no=app_no, applicant=applicant, total_pages=total_pages, page_no=3)
    draw_figure_3(c, width, height)
    c.showPage()
    
    # Sheet 4: Figure 4
    draw_header(c, width, height, app_no=app_no, applicant=applicant, total_pages=total_pages, page_no=4)
    draw_figure_4(c, width, height)
    c.showPage()
    
    c.save()
    print(f"Generated Complete 4-Sheet Patent Drawings PDF: {pdf_path}")

def render_preview_images():
    """Renders high-res PNG previews of all generated drawing sheets."""
    doc = pymupdf.open("AI_Context_Intelligence_Hub_Patent_Drawings_Complete.pdf")
    for i, page in enumerate(doc):
        pix = page.get_pixmap(dpi=150)
        out_img = f"AI_Context_Intelligence_Hub_Patent_Sheet_{i+1}_preview.png"
        pix.save(out_img)
        print(f"Saved preview: {out_img}")

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Generate official Patent Drawings for AI Context Intelligence Hub")
    parser.add_argument("--applicant", default="SNS College of Technology", help="Applicant Name (default: 'SNS College of Technology')")
    parser.add_argument("--app-no", default="", help="Patent Application Number (optional)")
    parser.add_argument("--out-fig1", default="AI_Context_Intelligence_Hub_Patent_Drawing.pdf", help="Output file for Figure 1 single-sheet PDF")
    parser.add_argument("--out-complete", default="AI_Context_Intelligence_Hub_Patent_Drawings_Complete.pdf", help="Output file for complete 4-sheet PDF")
    args = parser.parse_args()

    # Generate single sheet (Figure 1: identical format to the reference sample)
    build_figure_1_pdf(args.out_fig1, applicant=args.applicant, app_no=args.app_no)
    build_figure_1_pdf("AI_Context_Intelligence_Hub_Patent_Drawing_Fig1.pdf", applicant=args.applicant, app_no=args.app_no)
    
    # Generate complete multi-figure patent drawing set (Figures 1 to 4)
    build_complete_patent_drawings_pdf(args.out_complete, applicant=args.applicant, app_no=args.app_no)
    render_preview_images()
