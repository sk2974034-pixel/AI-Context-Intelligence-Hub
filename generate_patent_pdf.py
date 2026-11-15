import os
import sys
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, KeepTogether, HRFlowable
)
from reportlab.pdfgen import canvas

class NumberedCanvas(canvas.Canvas):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_page_decorations(num_pages)
            super().showPage()
        super().save()

    def draw_page_decorations(self, page_count):
        self.saveState()
        self.setFont("Helvetica", 8)
        self.setFillColor(colors.HexColor("#64748B"))
        
        # Header (pages > 1)
        if self._pageNumber > 1:
            self.drawString(40, letter[1] - 30, "PATENT TECHNICAL DISCLOSURE: AI CONTEXT INTELLIGENCE HUB")
            self.drawRightString(letter[0] - 40, letter[1] - 30, "CONFIDENTIAL / PATENT PENDING")
            self.setStrokeColor(colors.HexColor("#CBD5E1"))
            self.setLineWidth(0.5)
            self.line(40, letter[1] - 34, letter[0] - 40, letter[1] - 34)

        # Footer
        text = f"Page {self._pageNumber} of {page_count}"
        self.drawRightString(letter[0] - 40, 25, text)
        self.drawString(40, 25, "System Architecture, Inventive Steps & Patent Claim Tree Specification")
        self.setStrokeColor(colors.HexColor("#CBD5E1"))
        self.setLineWidth(0.5)
        self.line(40, 35, letter[0] - 40, 35)
        self.restoreState()

def build_pdf(filename="AI_Context_Intelligence_Hub_Patent_Disclosure.pdf"):
    doc = SimpleDocTemplate(
        filename,
        pagesize=letter,
        leftMargin=40,
        rightMargin=40,
        topMargin=46,
        bottomMargin=46
    )

    styles = getSampleStyleSheet()
    
    # Custom Palette
    c_primary = colors.HexColor("#0F172A")    # Deep Slate
    c_accent = colors.HexColor("#1E3A8A")     # Navy
    c_teal = colors.HexColor("#0F766E")       # Teal
    c_body = colors.HexColor("#1E293B")       # Dark Charcoal
    c_muted = colors.HexColor("#475569")      # Muted Slate
    c_bg_box = colors.HexColor("#F8FAFC")     # Light Box Bg
    c_border = colors.HexColor("#E2E8F0")     # Border

    title_style = ParagraphStyle(
        "CoverTitle",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=20,
        leading=24,
        textColor=c_accent,
        spaceAfter=8
    )

    subtitle_style = ParagraphStyle(
        "CoverSubTitle",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=12,
        leading=16,
        textColor=c_teal,
        spaceAfter=14
    )

    h1_style = ParagraphStyle(
        "SectionH1",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=13,
        leading=16,
        textColor=c_accent,
        spaceBefore=14,
        spaceAfter=6,
        keepWithNext=True
    )

    h2_style = ParagraphStyle(
        "SectionH2",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=10.5,
        leading=14,
        textColor=c_primary,
        spaceBefore=10,
        spaceAfter=4,
        keepWithNext=True
    )

    body_style = ParagraphStyle(
        "BodyDark",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=9,
        leading=12.5,
        textColor=c_body,
        spaceAfter=6
    )

    bullet_style = ParagraphStyle(
        "BulletDark",
        parent=body_style,
        leftIndent=15,
        firstLineIndent=-10,
        spaceAfter=3
    )

    callout_style = ParagraphStyle(
        "CalloutText",
        parent=styles["Normal"],
        fontName="Helvetica-Oblique",
        fontSize=8.5,
        leading=12,
        textColor=c_body
    )

    code_style = ParagraphStyle(
        "CodeText",
        parent=styles["Normal"],
        fontName="Courier",
        fontSize=7.5,
        leading=10,
        textColor=colors.HexColor("#0F172A")
    )

    table_header_style = ParagraphStyle(
        "TableHeader",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=8,
        leading=10.5,
        textColor=colors.white
    )

    table_cell_style = ParagraphStyle(
        "TableCell",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=7.5,
        leading=10,
        textColor=c_body
    )

    claim_style = ParagraphStyle(
        "ClaimText",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=8.5,
        leading=12,
        textColor=colors.HexColor("#0F172A")
    )

    claim_lead_style = ParagraphStyle(
        "ClaimLead",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=8.5,
        leading=12,
        textColor=c_accent
    )

    story = []

    # Title Block
    story.append(Paragraph("PATENT TECHNICAL DISCLOSURE &amp; SPECIFICATION", title_style))
    story.append(Paragraph("System, Method, and Computer-Readable Medium for Multi-Tenant Conversational Retrieval-Augmented Generation (RAG) with Adaptive Document Chunking, Algorithmic Query Dependency Reformulation, Source Diversity Enforcement, and Token-Budget Compaction", subtitle_style))
    
    meta_data = [
        [
            Paragraph("<b>Project Designation:</b> AI Context Intelligence Hub", body_style),
            Paragraph("<b>Target Classification:</b> G06F 16/332, G06F 40/30, G06N 3/04", body_style)
        ],
        [
            Paragraph("<b>Author / Assignee:</b> Santhosh Kumar", body_style),
            Paragraph("<b>Document Purpose:</b> Technical Baseline for AI Patent Drafting", body_style)
        ]
    ]
    meta_table = Table(meta_data, colWidths=[270, 260])
    meta_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor("#F1F5F9")),
        ('BOX', (0,0), (-1,-1), 1, colors.HexColor("#CBD5E1")),
        ('INNERGRID', (0,0), (-1,-1), 0.5, colors.HexColor("#CBD5E1")),
        ('TOPPADDING', (0,0), (-1,-1), 5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 5),
        ('LEFTPADDING', (0,0), (-1,-1), 8),
        ('RIGHTPADDING', (0,0), (-1,-1), 8),
    ]))
    story.append(meta_table)
    story.append(Spacer(1, 10))
    story.append(HRFlowable(width="100%", thickness=1, color=c_accent, spaceBefore=4, spaceAfter=8))

    # 1. Technical Field
    story.append(Paragraph("1. Technical Field", h1_style))
    story.append(Paragraph(
        "The present invention relates generally to computational natural language processing, semantic search, and generative artificial intelligence. More specifically, it pertains to multi-tenant conversational retrieval-augmented generation (RAG) systems that resolve pronoun ambiguity and antecedent drift in multi-turn dialogues, prevent document capture in vector search result sets, optimize long-context token budgets through automated rolling dialogue compaction, and enforce strict factual grounding via deterministic refusal guardrails.",
        body_style
    ))
    story.append(Paragraph("<b>Primary CPC/IPC Classifications:</b>", h2_style))
    story.append(Paragraph("• <b>G06F 16/332:</b> Query formulation, query reformulation, and conversational search interfaces.", bullet_style))
    story.append(Paragraph("• <b>G06F 16/35:</b> Automatic text categorization, segmentation, and semantic indexing into high-dimensional vector spaces.", bullet_style))
    story.append(Paragraph("• <b>G06F 40/284 / 40/30:</b> Lexical discourse management, referential pronoun resolution, and semantic text chunking.", bullet_style))
    story.append(Paragraph("• <b>G06F 21/62:</b> Multi-tenant security boundaries, relational RBAC, and payload-partitioned vector isolation.", bullet_style))
    story.append(Paragraph("• <b>G06N 3/04 / G06N 20/00:</b> Neural retrieval-augmented generation coupling vector stores with Large Language Models.", bullet_style))
    story.append(Paragraph("• <b>H04L 67/02 / 65/60:</b> Low-latency Server-Sent Events (SSE) streaming delivery with idempotency and cancellation safety.", bullet_style))

    # 2. Background & Technical Problem Statement
    story.append(Paragraph("2. Background of the Invention &amp; Technical Problems Solved", h1_style))
    story.append(Paragraph(
        "Conventional Retrieval-Augmented Generation (RAG) platforms suffer from five critical technical vulnerabilities that impede reliable enterprise deployment:",
        body_style
    ))
    story.append(Paragraph("<b>1. Conversational Pronoun Ambiguity in Follow-Up Inquiries:</b> When human operators submit referential follow-up questions (e.g., <i>'What about the second one?'</i> or <i>'Can you elaborate on that?'</i>), standard systems either vectorize the referential question directly (yielding irrelevant vectors) or unconditionally invoke an LLM for rewrite (incurring 300–800ms of latency penalty on every query).", bullet_style))
    story.append(Paragraph("<b>2. Retrieval Homogeneity &amp; Document Capture:</b> Top-k nearest-neighbor dense vector search tends to cluster all top matches from a single document having high lexical or syntactic similarity, completely starving other relevant workspace documents from the prompt context.", bullet_style))
    story.append(Paragraph("<b>3. Context Window Explosion in Long-Running Dialogues:</b> As conversations expand, passing complete chat transcripts into the LLM context window exhausts token budgets, exponentially elevates inference costs, increases time-to-first-token (TTFT), or truncates critical early agreements.", bullet_style))
    story.append(Paragraph("<b>4. Generative Hallucination under Low Grounding:</b> When workspace documents contain insufficient evidence, generic LLMs fabricate plausible-sounding answers rather than declining, creating enterprise compliance risks.", bullet_style))
    story.append(Paragraph("<b>5. Multi-Tenant Vector Space Leakage:</b> Co-mingling multi-tenant vector records without hardware or strict payload-level partition indexing introduces significant risks of cross-workspace data leakage.", bullet_style))

    # 3. Core Inventive Concepts
    story.append(Paragraph("3. Summary of the Invention &amp; Core Inventive Concepts", h1_style))
    story.append(Paragraph(
        "The AI Context Intelligence Hub resolves these technical challenges through an integrated software architecture comprising five key inventive mechanisms:",
        body_style
    ))
    
    inventive_steps = [
        ("Two-Tier Query Dependency Gating", "A deterministic heuristic classifier screens user queries against closed-set referential phrases, pronouns, and token lengths prior to vectorization. Standalone queries bypass LLM rewriting entirely, while referential follow-ups undergo dynamic LLM reformulation based on recent dialogue history."),
        ("Multi-Document Diversity & Deduplication Filter", "Retrieved vector candidates are deduplicated by hash/ID and filtered such that no single document exceeds a configurable chunk threshold (default 3 chunks per document). This guarantees multi-document representation across the LLM context window."),
        ("Rolling Token-Budget Preserving Summarization", "When a conversation exceeds a trigger depth (30 messages), a background compaction service compresses messages older than a recent window (12 messages) into a factual summary, which is injected as a synthetic user/assistant exchange."),
        ("Deterministic Anti-Hallucination Guardrails", "If vector retrieval produces zero sources or top chunk similarity falls below 0.20, the system short-circuits to a verified refusal message without issuing generative LLM calls, enforcing a strict 15-rule grounding protocol."),
        ("Idempotent Streaming Engine with Branch Tracing", "An asynchronous Server-Sent Events (SSE) streaming engine uses client-supplied message UUIDs for deduplication, tracks regeneration via 'replaces_message_id' pointers, and safely captures partial streams upon cancellation.")
    ]
    for title, desc in inventive_steps:
        story.append(Paragraph(f"• <b>{title}:</b> {desc}", bullet_style))

    story.append(Spacer(1, 6))

    # 4. Detailed System Architecture
    story.append(Paragraph("4. Detailed System Architecture &amp; Component Specifications", h1_style))
    
    arch_table_data = [
        [
            Paragraph("Subsystem Component", table_header_style),
            Paragraph("Core Technology &amp; Libraries", table_header_style),
            Paragraph("Technical Architecture &amp; Operational Function", table_header_style)
        ],
        [
            Paragraph("<b>Frontend Client</b>", table_cell_style),
            Paragraph("Next.js 16, React 19, Tailwind CSS, TypeScript", table_cell_style),
            Paragraph("Reactive single-page application managing SSE stream consumption (<code>use-chat-stream</code>), source citation popups, message feedback, auto-scroll locking, and workspace RBAC views.", table_cell_style)
        ],
        [
            Paragraph("<b>API Gateway &amp; Orchestrator</b>", table_cell_style),
            Paragraph("FastAPI, Python 3.11+, Uvicorn, Pydantic v2", table_cell_style),
            Paragraph("Asynchronous orchestration gateway handling JWT auth cookies, tenant verification, pipeline routing, background task worker threads, and token-by-token SSE streaming.", table_cell_style)
        ],
        [
            Paragraph("<b>Relational Persistence</b>", table_cell_style),
            Paragraph("PostgreSQL 16, SQLAlchemy 2.0, Alembic", table_cell_style),
            Paragraph("ACID relational store housing user credentials, workspaces, membership permissions, document metadata, chunk text records, conversation trees, summaries, and audit logs.", table_cell_style)
        ],
        [
            Paragraph("<b>Dense Vector Database</b>", table_cell_style),
            Paragraph("Qdrant Vector Engine (Cosine Metric, 384-D)", table_cell_style),
            Paragraph("High-performance vector engine. Employs payload schema indices on <code>workspace_id</code>, <code>memory_id</code>, <code>chunk_id</code>, and <code>tags</code> to enforce hard tenant isolation.", table_cell_style)
        ],
        [
            Paragraph("<b>Embedding Engine</b>", table_cell_style),
            Paragraph("SentenceTransformers (<code>all-MiniLM-L6-v2</code>)", table_cell_style),
            Paragraph("Thread-limited local dense neural encoder producing normalized 384-dimensional vectors; features startup dimension verification and an in-memory LRU query cache (5000 items).", table_cell_style)
        ],
        [
            Paragraph("<b>Generative AI Provider</b>", table_cell_style),
            Paragraph("Groq Cloud API (<code>llama-3.3-70b-versatile</code>)", table_cell_style),
            Paragraph("Low-latency inference engine invoked for answer generation, conversational query reformulation, and long-session transcript summarization.", table_cell_style)
        ]
    ]
    arch_table = Table(arch_table_data, colWidths=[110, 140, 280])
    arch_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), c_accent),
        ('ALIGN', (0,0), (-1,-1), 'LEFT'),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('GRID', (0,0), (-1,-1), 0.5, c_border),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, c_bg_box]),
        ('TOPPADDING', (0,0), (-1,-1), 4),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
        ('LEFTPADDING', (0,0), (-1,-1), 5),
        ('RIGHTPADDING', (0,0), (-1,-1), 5),
    ]))
    story.append(arch_table)
    story.append(Spacer(1, 8))

    # 5. Method Workflows
    story.append(Paragraph("5. Detailed Technical Workflows &amp; Algorithmic Formulations", h1_style))
    
    story.append(Paragraph("5.1 Ingestion, Structural Text Cleaning, and Adaptive Chunking", h2_style))
    story.append(Paragraph(
        "Documents uploaded to a workspace undergo an automated multi-stage pipeline: (1) <code>DocumentParser</code> inspects magic bytes and MIME types, routing native PDFs to PyMuPDF, DOCX to python-docx, CSV to a tabular formatter, and scanned images/PDFs to an EasyOCR/PyTesseract fallback. (2) <code>TextCleaner</code> applies Unicode NFKC normalization, strips non-printable control characters while preserving Markdown table formatting (<code>|</code>) and header/list indentations, and collapses excess whitespace. (3) <code>ChunkingEngine</code> applies recursive token/word-boundary splitting (default 800 characters with 120 character overlap) and captures explicit character offsets (<code>start_char</code>, <code>end_char</code>). (4) Chunks are batch-encoded by <code>EmbeddingEngine</code> and upserted into Qdrant alongside relational persistence in PostgreSQL.",
        body_style
    ))

    story.append(Paragraph("5.2 Two-Tier Query Dependency Gating &amp; Hybrid Retrieval", h2_style))
    story.append(Paragraph(
        "Upon receipt of a user query, the system evaluates contextual dependency through a mathematical decision boundary:",
        body_style
    ))
    
    formula_text = (
        "<b>Dependency Classifier Formulation:</b><br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;<b>IsDependent(Q, H)</b> = (H ≠ ∅) ∧ [ (∃ p ∈ P<sub>dep</sub> : p ⊆ Q<sub>lower</sub>) ∨ (∃ w ∈ W<sub>dep</sub> : w ∈ Tokens(Q<sub>lower</sub>)) ∨ (|Tokens(Q)| &lt; 3) ]<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;Where P<sub>dep</sub> is a closed set of referential phrases ('explain it', 'tell me more', 'the second one', 'compare them')<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;and W<sub>dep</sub> is a closed set of pronouns and referential terms ('it', 'this', 'that', 'these', 'those', 'former', 'latter').<br/><br/>"
        "<b>Hybrid Keyword Relevance Boost Equation:</b><br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;For each retrieved vector match candidate with base cosine similarity S<sub>cosine</sub>:<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;<b>S<sub>final</sub></b> = min( 1.0, S<sub>cosine</sub> + min( 0.20, 0.05 × C<sub>match</sub> ) )<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;Where C<sub>match</sub> represents the frequency count of exact lexical query terms (length ≥ 3) occurring in the chunk text."
    )
    f_table = Table([[Paragraph(formula_text, callout_style)]], colWidths=[530])
    f_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), c_bg_box),
        ('BOX', (0,0), (-1,-1), 1, c_teal),
        ('TOPPADDING', (0,0), (-1,-1), 6),
        ('BOTTOMPADDING', (0,0), (-1,-1), 6),
        ('LEFTPADDING', (0,0), (-1,-1), 8),
        ('RIGHTPADDING', (0,0), (-1,-1), 8),
    ]))
    story.append(f_table)
    story.append(Spacer(1, 6))

    story.append(Paragraph("5.3 Source Diversity &amp; Character Budget Formatting", h2_style))
    story.append(Paragraph(
        "Retrieved chunks are deduplicated by chunk ID and normalized text content hash. To prevent a single document from dominating the context window, <code>ContextAnswerService.enforce_source_diversity</code> enforces an upper bound of <code>max_chunks_per_document = 3</code>. Chunks are assembled into numbered blocks formatted as <code>[SOURCE idx] (Citation tag: [idx]) Title: ... Content: ...</code> subject to a strict hard character budget of 16,000 characters.",
        body_style
    ))

    story.append(Paragraph("5.4 Long-Dialogue Rolling Compaction", h2_style))
    story.append(Paragraph(
        "When total message count exceeds <code>chat_summary_trigger_messages = 30</code>, <code>ConversationSummaryService</code> compacts all messages older than the most recent 12 messages. An LLM generates a factual summary highlighting technical decisions and constraints, stored in <code>conversation_summaries</code>. This summary is injected into subsequent LLM prompts as a synthetic turn pair: <code>User: [EARLIER CONVERSATION SUMMARY]: ...</code> followed by <code>Assistant: I have reviewed the summary...</code>, preserving early conversation context indefinitely at minimal token cost.",
        body_style
    ))

    # 6. Database and Data Schemas
    story.append(Paragraph("6. Relational &amp; Vector Data Structures", h1_style))
    schema_desc = [
        ("workspaces", "id (UUID PK), name, description, owner_id (FK users.id), created_at"),
        ("workspace_members", "id (UUID PK), workspace_id (FK), user_id (FK), role (Enum: admin, editor, viewer), joined_at"),
        ("memories", "id (UUID PK), workspace_id (FK), title, content, memory_type, source, tags (JSONB), metadata (JSONB), file_path, embedding_status ('pending', 'processing', 'completed', 'failed')"),
        ("chunks", "id (UUID PK), memory_id (FK), workspace_id (FK), chunk_index, content (Text), vector_id (indexed string), metadata (JSONB: offsets, strategy)"),
        ("conversations", "id (UUID PK), workspace_id (FK), title, created_by (FK), last_message_at, created_at"),
        ("conversation_messages", "id (UUID PK), conversation_id (FK), client_message_id (UUID UK), replaces_message_id (FK self), role (user, assistant, system), content, sources (JSONB), model, context_used (Boolean), generation_time_ms, error_code"),
        ("conversation_summaries", "id (UUID PK), conversation_id (FK UK), summary (Text), covered_until_message_id (FK), covered_message_count (Int), model, updated_at"),
        ("message_feedback", "id (UUID PK), message_id (FK), user_id (FK), value (helpful, not_helpful), comment (Text), created_at"),
        ("Qdrant Payload Schema", "Indexed fields: workspace_id (UUID), memory_id (UUID), chunk_id (UUID), tags (KEYWORD). Vector: 384-D dense float32, Distance: Cosine.")
    ]
    s_rows = [[Paragraph(f"<b>{table}</b>", table_cell_style), Paragraph(fields, table_cell_style)] for table, fields in schema_desc]
    s_rows.insert(0, [Paragraph("Entity / Collection", table_header_style), Paragraph("Fields &amp; Key Constraints", table_header_style)])
    s_table = Table(s_rows, colWidths=[140, 390])
    s_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), c_accent),
        ('GRID', (0,0), (-1,-1), 0.5, c_border),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, c_bg_box]),
        ('TOPPADDING', (0,0), (-1,-1), 3),
        ('BOTTOMPADDING', (0,0), (-1,-1), 3),
        ('LEFTPADDING', (0,0), (-1,-1), 5),
        ('RIGHTPADDING', (0,0), (-1,-1), 5),
    ]))
    story.append(s_table)
    story.append(Spacer(1, 8))

    # 7. Real-Time Streaming Protocol
    story.append(Paragraph("7. Real-Time Server-Sent Events (SSE) Protocol", h1_style))
    story.append(Paragraph(
        "The streaming interface (<code>POST /messages/stream</code>) follows a strictly typed, deterministic SSE event progression:",
        body_style
    ))
    sse_events = [
        ("metadata", "Emitted immediately upon authorization; carries conversation_id, user_message_id, AI provider, and model."),
        ("sources", "Emitted after vector retrieval and diversity filtering; delivers complete source citation metadata array and context_used flag."),
        ("token", "Emitted iteratively per generated token chunk as yielded by the AI streaming engine."),
        ("done", "Emitted upon completion; contains assistant_message_id, total generation_time_ms, and token count."),
        ("error", "Emitted on upstream exceptions (rate limits, timeouts) with typed error codes (AI_RATE_LIMITED, AI_TIMEOUT)."),
        ("close", "Terminal sentinel event signaling the client to close the EventSource/fetch stream gracefully.")
    ]
    for ev, desc in sse_events:
        story.append(Paragraph(f"• <b>event: {ev}:</b> {desc}", bullet_style))

    story.append(Spacer(1, 6))

    # 8. Sample Patent Claims Tree
    story.append(Paragraph("8. Candidate Patent Claims Tree", h1_style))
    
    claims = [
        ("1. Independent System Claim", 
         "A context-aware conversational retrieval-augmented generation system comprising: one or more hardware processors; and a memory storing instructions that, when executed by the one or more hardware processors, configure the system to: receive, from a client computing device associated with an authenticated user, an input query associated with an active conversation within a multi-tenant workspace; determine whether the input query is contextually dependent on prior conversation history using a heuristic dependency analyzer; in response to determining that the input query is contextually dependent, transform the input query into a standalone retrieval query using a generative query reformulation model conditioned on the prior conversation history; in response to determining that the input query is not contextually dependent, assign the input query as the standalone retrieval query; execute a dense vector search across a vector collection partitioned by an identifier of the multi-tenant workspace to retrieve a candidate plurality of text chunks; compute a hybrid relevance score for each retrieved candidate text chunk by adjusting a base dense vector similarity score with an exact lexical match frequency boost; apply a source diversity filter to the scored candidate text chunks, wherein the source diversity filter enforces an upper bound on a quantity of chunks selected from any single document; format the filtered candidate text chunks into a structured context budget; generate a grounded conversational response token stream by transmitting the structured context budget and the input query to a large language model; and stream the generated conversational response token stream to the client computing device via a real-time server-sent events connection."),
        ("2. Dependent Claim (Compaction)",
         "The system of claim 1, wherein the instructions further configure the system to: evaluate whether a total message count of the active conversation satisfies a predetermined threshold; and in response to satisfying the threshold, generate a condensed factual summary of messages preceding a sliding window of recent messages, and inject the condensed factual summary as a synthetic conversation turn preceding the sliding window of recent messages within a context payload supplied to the large language model."),
        ("3. Dependent Claim (Heuristic Gating)",
         "The system of claim 1, wherein the heuristic dependency analyzer determines contextual dependency by verifying whether the input query contains at least one phrase selected from a predetermined set of referential phrases, contains a referential pronoun, or contains fewer than a threshold number of lexical tokens."),
        ("4. Dependent Claim (Grounding Refusal)",
         "The system of claim 1, wherein the instructions further configure the system to: verify whether any of the retrieved candidate text chunks exceed a predetermined similarity threshold; and in response to determining that no retrieved candidate text chunks exceed the predetermined similarity threshold, bypass transmission of the input query to the large language model and transmit a deterministic refusal message to the client computing device indicating that the uploaded workspace documents lack sufficient information."),
        ("5. Dependent Claim (Idempotency)",
         "The system of claim 1, wherein the input query is transmitted with a client-generated unique identifier, and wherein the system verifies whether a response has previously been generated for the client-generated unique identifier to prevent duplicate message persistence and inference."),
        ("6. Dependent Claim (Branch Tracking)",
         "The system of claim 1, wherein the instructions further configure the system to receive a message regeneration request comprising an identifier of a target assistant message, mark the target assistant message as replaced, and store a newly generated assistant message comprising a pointer referencing the target assistant message."),
        ("7. Dependent Claim (Ingestion Pipeline)",
         "The system of claim 1, wherein the instructions further configure the system to ingest a document by: extracting text using a multi-format parser; sanitizing the extracted text using a layout-preserving cleaner that normalizes Unicode characters and preserves markdown table structures; segmenting the sanitized text into chunks using an adaptive recursive chunker with word boundary preservation; and vectorizing the chunks and storing the resulting vectors in the vector collection with payload indexes comprising the identifier of the multi-tenant workspace and an identifier of the document."),
        ("8. Independent Method Claim",
         "A computer-implemented method for context-aware conversational retrieval-augmented generation, comprising: receiving, by a computing system, a conversational message from a client device within an identified workspace; evaluating, using a deterministic rule set, whether the conversational message constitutes a follow-up query requiring antecedent resolution; upon determining that antecedent resolution is required, reformulating the conversational message into an independent search query utilizing an artificial intelligence model and recent dialogue history; querying a vector database using an embedding of the independent search query and a payload filter restricting search results to the identified workspace; re-ranking matching text chunks by combining vector similarity scores with lexical match bonuses; filtering the re-ranked text chunks to enforce multi-document diversity by limiting representation from any single source document; formatting the filtered text chunks into an enumerated citation context conforming to a character limit; streaming tokens generated by a language model responding to the conversational message grounded in the enumerated citation context to the client device; and persisting the conversational message, generated tokens, and source citations in a relational database.")
    ]

    for c_title, c_text in claims:
        story.append(Paragraph(f"<b>{c_title}</b>", claim_lead_style))
        story.append(Paragraph(c_text, claim_style))
        story.append(Spacer(1, 4))

    story.append(Spacer(1, 6))

    # 9. Prior Art Differentiation
    story.append(Paragraph("9. Prior Art Differentiation &amp; Non-Obviousness Matrix", h1_style))
    
    prior_art_data = [
        [
            Paragraph("Prior Art Category", table_header_style),
            Paragraph("Prior Art Shortcomings", table_header_style),
            Paragraph("Present Invention Distinction", table_header_style),
            Paragraph("Technical Advantage / Non-Obviousness", table_header_style)
        ],
        [
            Paragraph("<b>Standard Conversational RAG (LangChain / LlamaIndex)</b>", table_cell_style),
            Paragraph("Vectorizes raw follow-up queries directly OR rewrites every query with an LLM unconditionally.", table_cell_style),
            Paragraph("Two-tier gating: Heuristic dependency analyzer evaluates pronouns/phrases first; only dependent queries trigger LLM reformulation.", table_cell_style),
            Paragraph("Reduces query pipeline latency by 300–800ms on standalone queries while maintaining high precision on follow-ups.", table_cell_style)
        ],
        [
            Paragraph("<b>Vanilla Top-k Vector Search</b>", table_cell_style),
            Paragraph("Returns top-k vectors irrespective of origin; one long document often captures all k positions.", table_cell_style),
            Paragraph("Score-weighted deduplication followed by a strict document diversity constraint (max 3 chunks per document).", table_cell_style),
            Paragraph("Guarantees cross-document synthesis; eliminates single-document retrieval capture.", table_cell_style)
        ],
        [
            Paragraph("<b>Naive Chat History Truncation</b>", table_cell_style),
            Paragraph("Drops older messages when context window fills, discarding initial requirements and constraints.", table_cell_style),
            Paragraph("Rolling summarizer triggered at threshold (30 msgs); compacts older history into synthetic user-assistant turn pair.", table_cell_style),
            Paragraph("Maintains indefinite multi-turn context coherence without token window explosion.", table_cell_style)
        ],
        [
            Paragraph("<b>Unconstrained Generative LLMs</b>", table_cell_style),
            Paragraph("Generates fictitious text (hallucinations) when documents lack supporting evidence.", table_cell_style),
            Paragraph("Deterministic short-circuit refusal when context score &lt; 0.20 or sources empty; 15 strict grounding rules.", table_cell_style),
            Paragraph("Zero-hallucination guarantee in empty-context scenarios; enterprise auditability.", table_cell_style)
        ]
    ]
    pa_table = Table(prior_art_data, colWidths=[100, 140, 150, 140])
    pa_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), c_teal),
        ('ALIGN', (0,0), (-1,-1), 'LEFT'),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('GRID', (0,0), (-1,-1), 0.5, c_border),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, c_bg_box]),
        ('TOPPADDING', (0,0), (-1,-1), 4),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
        ('LEFTPADDING', (0,0), (-1,-1), 5),
        ('RIGHTPADDING', (0,0), (-1,-1), 5),
    ]))
    story.append(pa_table)
    story.append(Spacer(1, 10))

    # 10. Conclusion & Guidelines for Patent AI
    story.append(Paragraph("10. Instructions for Downstream Patent Drafting AI", h1_style))
    story.append(Paragraph(
        "When employing this technical specification to draft a formal utility patent application: (1) <b>Claims:</b> Adopt Section 8 Claim 1 as the primary independent system claim and Claim 8 as the independent method claim. Generate corresponding CRM (Computer-Readable Medium) claims matching Claim 8 verbatim. (2) <b>Detailed Description:</b> Map Section 4 to System Architecture Figure 1, Section 5.1 to Ingestion Flowchart Figure 2, Section 5.2 to Query Gating & Retrieval Flowchart Figure 3, and Section 5.4 to Rolling Compaction State Diagram Figure 4. (3) <b>Novelty & Non-Obviousness:</b> Formulate patentability arguments based on the synergy between the two-tier dependency gating (saving computational overhead and latency) and the source diversity filter (mitigating vector density bias).",
        body_style
    ))

    doc.build(story, canvasmaker=NumberedCanvas)
    print(f"PDF successfully generated: {filename}")

if __name__ == "__main__":
    out_path = sys.argv[1] if len(sys.argv) > 1 else "AI_Context_Intelligence_Hub_Patent_Disclosure.pdf"
    build_pdf(out_path)
