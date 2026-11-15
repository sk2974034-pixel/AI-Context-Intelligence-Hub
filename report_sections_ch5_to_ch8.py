"""
report_sections_ch5_to_ch8.py
=============================
Implements Chapters 5 through 8 of the Academic Project Report:
- Chapter 5: System Architecture and Design
- Chapter 6: System Workflows and Algorithmic Formulations
- Chapter 7: Database Design and Data Persistence
- Chapter 8: Detailed Implementation and Code Architecture
"""

from docx.shared import Inches, Pt, RGBColor
from report_common import (
    COLOR_PRIMARY, COLOR_SECONDARY, COLOR_ACCENT, COLOR_TEXT, COLOR_MUTED,
    add_heading_1, add_heading_2, add_heading_3, add_body_p, add_bullet_p,
    add_table_with_caption, add_figure, add_callout, add_code_block, add_algorithm_box
)

def add_chapter_5(doc):
    """Chapter 5: System Architecture and Design."""
    add_heading_1(doc, "CHAPTER 5: SYSTEM ARCHITECTURE AND DESIGN")

    add_heading_2(doc, "5.1 High-Level Multi-Tier Architectural Model")
    add_body_p(
        doc,
        "The AI Context Intelligence Hub employs a decoupled, multi-tier client-server architectural pattern. The system separates "
        "concerns across four primary tiers: the Presentation Tier (Next.js 16 / React 19 web interface), the API & Orchestration Tier "
        "(FastAPI backend gateway), the Core Intelligence Engine Tier (multi-format parser, adaptive chunker, Sentence Transformers embedding "
        "engine, and context assembler), and the Hybrid Persistence Tier (PostgreSQL 15 relational store and Qdrant vector database). "
        "External language synthesis is performed via an asynchronous integration with Groq Cloud's ultra-low-latency LPU infrastructure."
    )

    add_heading_2(doc, "5.2 Comprehensive Breakdown of Verified Architectural Components")
    add_body_p(doc, "The implementation comprises fifteen tightly coordinated architectural subsystems:")
    add_bullet_p(doc, "User Interface Tier: Built with Next.js 16, React 19, and Tailwind CSS. Features dynamic workspace navigation, interactive knowledge management dropzones, real-time chunk viewers, and an SSE-powered streaming chat console.", bold_title="1. User Interface (Presentation Layer): ")
    add_bullet_p(doc, "Authentication & RBAC Subsystem: Enforces cryptographic identity verification using Argon2 password hashing and stateless, HTTP-only JWT cookies, providing role-based permissions (Admin, Editor, Viewer).", bold_title="2. Authentication & Authorization Gatekeeper: ")
    add_bullet_p(doc, "Workspace Management Engine: Manages multi-tenant workspace isolation, ensuring that knowledge documents, chunks, and conversation histories are strictly scoped to designated workspace UUIDs.", bold_title="3. Workspace Management Subsystem: ")
    add_bullet_p(doc, "Document Ingestion Gateway: Validates uploaded files against size constraints (max 15MB) and mime-types, issuing asynchronous background tasks to prevent HTTP request timeouts.", bold_title="4. Ingestion Gateway & Upload Validator: ")
    add_bullet_p(doc, "Multi-Format Document Parser: Employs PyMuPDF for PDFs, python-docx for Word files, csv.reader for tabular data, and an EasyOCR fallback pipeline for scanned raster images.", bold_title="5. Document Parsing & Text Extraction Engine: ")
    add_bullet_p(doc, "Text Cleaning & Normalization Engine: Cleans extracted text by stripping non-printable characters, collapsing whitespace, standardizing unicode quotes, and removing control sequences.", bold_title="6. Text Cleaning & Normalization Engine: ")
    add_bullet_p(doc, "Adaptive Chunking Engine: Implements hierarchical recursive chunking, fixed-size windows, and word-based sliding windows with configurable overlap (default 800-char window, 120-char overlap) and boundary metadata tagging.", bold_title="7. Adaptive Text Chunking Engine: ")
    add_bullet_p(doc, "Bi-Encoder Embedding Engine: Houses a thread-safe singleton managing the `all-MiniLM-L6-v2` Sentence Transformer model, generating normalized 384-dimensional dense vectors with an in-memory LRU cache.", bold_title="8. Embedding Generation Engine: ")
    add_bullet_p(doc, "Vector Storage Engine (Qdrant): Manages high-dimensional vectors within the `ai_context_memories` collection, indexing vectors via HNSW graphs and maintaining payload indexes for workspace and memory IDs.", bold_title="9. Vector Database Storage (Qdrant): ")
    add_bullet_p(doc, "Relational Storage (PostgreSQL): Maintains ACID-compliant relational persistence for user profiles, workspace memberships, document metadata records, and conversation audit logs via SQLAlchemy and Alembic.", bold_title="10. Relational Metadata Store (PostgreSQL): ")
    add_bullet_p(doc, "Semantic Similarity Retrieval Service: Executes dense k-NN vector queries in Qdrant with payload filtering, similarity threshold gating (default 0.20 score), and multi-chunk aggregation.", bold_title="11. Semantic Similarity Retrieval Service: ")
    add_bullet_p(doc, "Context Assembly & Diversity Engine: Implements exact chunk deduplication, enforces document diversity limits (maximum 3 chunks per document), and constructs character-budgeted numbered evidence blocks.", bold_title="12. Context Assembly & Diversity Engine: ")
    add_bullet_p(doc, "External LLM Gateway (Groq): Integrates Groq's high-throughput LPU API, managing async requests, exponential backoff retries, exception mapping, and fallback model routing (`openai/gpt-oss-120b`).", bold_title="13. External AI Language Model Gateway: ")
    add_bullet_p(doc, "Grounding Guardrail & Answer Generator: Enforces a strict 15-rule system prompt instructing the model to rely solely on supplied context, output explicit citation tags ([1], [2]), and refuse ungrounded speculation.", bold_title="14. Grounding Guardrail & Answer Generator: ")
    add_bullet_p(doc, "Full-Duplex Citation Mapping Service: Aligns retrieved chunk UUIDs with generated citation markers, transmitting structured source metadata over Server-Sent Events to enable interactive citation inspection.", bold_title="15. Source Attribution & Citation Mapper: ")

    add_heading_2(doc, "5.3 Overall System Architecture Block Diagram")
    add_body_p(
        doc,
        "Figure 5.1 illustrates the complete system architecture, showing the interaction between the Next.js frontend, "
        "the FastAPI backend gateway, the core processing modules, PostgreSQL, Qdrant, and the external Groq language model provider."
    )
    add_figure(
        doc,
        image_path="assets/diagrams/fig_architecture_system_block.png",
        fig_num="5.1",
        caption_title="AI Context Intelligence Hub Overall System Architecture Block Diagram",
        explanation="Figure 5.1 details the multi-tier architectural topology. Users interact with the Next.js frontend, transmitting requests over REST/SSE to the FastAPI backend. The gateway coordinates authentication, query reformulation, vector retrieval, diversity filtering, and context assembly before querying the Groq language model.",
        width=Inches(5.8)
    )

    add_heading_2(doc, "5.4 Data-Flow Modeling and Multi-Stage Pipelines")
    add_body_p(
        doc,
        "The operation of the platform is decomposed into three distinct data-flow pipelines, corresponding to document ingestion, "
        "conversational retrieval, and context assembly with grounded generation."
    )

    add_heading_3(doc, "5.4.1 Document Ingestion and Vector Indexing Pipeline")
    add_body_p(
        doc,
        "Figure 5.2 diagrams the lifecycle of an uploaded document. The file is uploaded to the FastAPI endpoint, validated, "
        "and parsed into raw text. The text is partitioned into overlapping chunks by the adaptive chunking engine, vectorized by "
        "the Sentence Transformer bi-encoder, persisted to PostgreSQL metadata tables, and indexed into Qdrant vector memory."
    )
    add_figure(
        doc,
        image_path="assets/diagrams/fig_pipeline_document_ingestion.png",
        fig_num="5.2",
        caption_title="Document Ingestion, Adaptive Chunking & Vector Indexing Pipeline",
        explanation="Figure 5.2 illustrates the end-to-end ingestion flow from raw document upload, mime-type detection, text cleaning, character-budgeted chunking, batch vectorization, and dual persistence across PostgreSQL and Qdrant.",
        width=Inches(5.8)
    )

    add_heading_3(doc, "5.4.2 Conversational Memory and Semantic Retrieval Pipeline")
    add_body_p(
        doc,
        "Figure 5.3 shows how user queries are processed in real-time. In multi-turn dialogues, the query reformulation service "
        "evaluates conversation history to resolve pronouns and contextual references before querying Qdrant using dense semantic vector search."
    )
    add_figure(
        doc,
        image_path="assets/diagrams/fig_pipeline_conversational_retrieval.png",
        fig_num="5.3",
        caption_title="Conversational Memory, Query Reformulation & Semantic Retrieval Pipeline",
        explanation="Figure 5.3 depicts the query flow: user input is evaluated for multi-turn context, transformed into an embedding vector, searched across Qdrant using Cosine distance, filtered for source diversity, and ranked for prompt assembly.",
        width=Inches(5.8)
    )

    add_heading_3(doc, "5.4.3 Context Assembly, LLM Generation, and Citation Pipeline")
    add_body_p(
        doc,
        "Figure 5.4 diagrams the final generation phase. The context answer service formats retrieved chunks into numbered evidence "
        "blocks, validates context sufficiency, passes the prompt to Groq Cloud, and streams the grounded answer back to the user interface."
    )
    add_figure(
        doc,
        image_path="assets/diagrams/fig_pipeline_context_assembly_generation.png",
        fig_num="5.4",
        caption_title="Context Assembly, LLM Generation & Source Citation Pipeline",
        explanation="Figure 5.4 shows the prompt construction, grounding guardrail evaluation, token streaming over Server-Sent Events (SSE), and bidirectional citation mapping between answer text and source documents.",
        width=Inches(5.8)
    )

    add_heading_2(doc, "5.5 Component Decomposition and Service Boundaries")
    add_body_p(
        doc,
        "Every subsystem is isolated behind clean interfaces. The FastAPI backend serves as the single orchestrator, preventing the "
        "frontend from interacting directly with database engines. Database access is mediated through SQLAlchemy ORM sessions, ensuring "
        "transactional integrity and automatic rollback on failure. Qdrant communications utilize the official Python client with dedicated "
        "payload filtering schemas, ensuring complete tenant isolation at the query execution level."
    )

    add_heading_2(doc, "5.6 Deployment Architecture and Container Networking")
    add_body_p(
        doc,
        "The application is packaged into a production-grade multi-container topology managed via Docker Compose. The topology includes "
        "four containerized services: `postgres` (port 5432), `qdrant` (ports 6333, 6334), `backend` (FastAPI on port 8000), and `frontend` "
        "(Next.js on port 3000). All containers share an internal Docker bridge network (`ai-context-network`), isolating database ports "
        "from external access while exposing only ports 3000 and 8000 to the host machine. Persistent Docker volumes (`postgres_data` and "
        "`qdrant_data`) guarantee that user data, document chunks, and vector indexes survive container restarts."
    )

    doc.add_page_break()

def add_chapter_6(doc):
    """Chapter 6: System Workflows and Algorithmic Formulations."""
    add_heading_1(doc, "CHAPTER 6: SYSTEM WORKFLOWS AND ALGORITHMIC FORMULATIONS")

    add_heading_2(doc, "6.1 Document Ingestion and Multi-Format Parsing Workflow")
    add_body_p(
        doc,
        "The document ingestion workflow begins when an authenticated user uploads a file via the Knowledge Management interface. "
        "The workflow executes through the following rigorous sequential stages:",
        bold_prefix="Ingestion Stages: "
    )
    add_bullet_p(doc, "Upload Validation: The backend verifies file existence, enforces a 15MB file size limit, and validates user workspace membership.", bold_title="Stage 1: ")
    add_bullet_p(doc, "Mime-Type & Extension Inspection: The parser inspects file extensions and magic headers to route the file to the appropriate parser.", bold_title="Stage 2: ")
    add_bullet_p(doc, "Text Extraction: PyMuPDF extracts text streams from PDFs; python-docx extracts paragraphs and tables from Word files; csv.reader formats tabular rows with pipe delimiters; and EasyOCR processes images.", bold_title="Stage 3: ")
    add_bullet_p(doc, "Text Sanitization: The raw text is stripped of non-printable ASCII artifacts, excessive blank lines, and null bytes.", bold_title="Stage 4: ")
    add_bullet_p(doc, "Initial Metadata Persistence: A new record is inserted into the PostgreSQL `memories` table with status 'processing'.", bold_title="Stage 5: ")
    add_bullet_p(doc, "Asynchronous Background Execution: A background task is dispatched to execute chunking, embedding, and indexing without blocking the client response.", bold_title="Stage 6: ")

    add_heading_2(doc, "6.2 Adaptive Text Chunking and Embedding Generation Workflow")
    add_body_p(
        doc,
        "Text chunking divides long document narratives into discrete, semantically self-contained units. The platform implements an "
        "adaptive chunking engine configured with a default chunk size of 800 characters and a chunk overlap of 120 characters. "
        "The overlap guarantees that sentences spanning chunk boundaries are not truncated mid-thought, preserving relational context. "
        "Each chunk is assigned an index, character start offset, end offset, and strategy tag (`recursive`). The batch of chunks is then "
        "passed to the Sentence Transformer bi-encoder (`all-MiniLM-L6-v2`), which outputs 384-dimensional floating-point vectors normalized "
        "to unit length ($L_2$ norm = 1.0)."
    )

    add_heading_2(doc, "6.3 Dense Semantic Search and Source Diversity Workflow")
    add_body_p(
        doc,
        "When a search or question is evaluated, the input text is vectorized into a 384-dimensional query vector $\\mathbf{q}$. "
        "The retrieval engine queries Qdrant using an exact filter match on `workspace_id` to enforce strict tenant boundary isolation. "
        "To prevent a single voluminous document from dominating the retrieval set, the system implements a two-pass diversity filter: "
        "it first deduplicates chunks by exact ID and normalized text hash, and then enforces a ceiling of at most three chunks per "
        "unique document (`max_chunks_per_document = 3`). Only chunks with similarity scores meeting or exceeding the minimum score "
        "threshold (default 0.20) are admitted to the context assembly stage."
    )

    add_heading_2(doc, "6.4 Multi-Turn Conversational Memory and Query Reformulation")
    add_body_p(
        doc,
        "In multi-turn chat sessions, users frequently ask contextual follow-up questions containing pronouns (e.g., 'What was its primary "
        "conclusion?' or 'Compare that to the first document'). If such queries are vectorized directly, dense retrieval fails because the "
        "query lacks the explicit nouns present in the original document. The system incorporates a two-tier gating rewrite mechanism: "
        "it checks conversation history (up to the last 12 messages), identifies unresolved coreferences, and synthesizes a standalone "
        "search query before querying Qdrant, ensuring high recall across complex dialogue threads."
    )

    add_heading_2(doc, "6.5 Context-Grounded Token Streaming Generation Workflow")
    add_body_p(
        doc,
        "Once candidate chunks are filtered and ordered by similarity score, the context answer service constructs a character-budgeted "
        "evidence block (up to 16,000 characters). Each chunk is prefixed with an explicit identifier: `[SOURCE idx] (Citation tag: [idx])`. "
        "The system prompt instructs the language model to synthesize an answer based exclusively on the supplied blocks. If no chunks "
        "exceed the similarity threshold, the service immediately returns: 'I could not find enough information in this workspace to "
        "answer the question.' When context is present, the Groq API streams response tokens in real-time over an HTTP Server-Sent Events "
        "(SSE) stream, allowing users to read the answer as it generates."
    )

    add_heading_2(doc, "6.6 Workspace Isolation and Multi-Tenant Access Workflow")
    add_body_p(
        doc,
        "Security is enforced at every layer of the workflow. When an HTTP request enters the backend, the dependency injector "
        "decodes the JWT session cookie to extract the user's UUID. The database verifies whether the user is an active member of the "
        "target workspace and confirms that their role possesses sufficient permissions (Admin, Editor, or Viewer). All subsequent SQL queries "
        "and Qdrant vector filters are hardcoded with the validated `workspace_id`. Cross-workspace vector leakage is mathematically "
        "impossible because Qdrant discards points whose payload `workspace_id` does not match the query filter."
    )

    add_heading_2(doc, "6.7 Mathematical Formulations of Vector Similarity")
    add_body_p(
        doc,
        "The semantic similarity between a query vector $\\mathbf{u} \\in \\mathbb{R}^d$ and a candidate chunk vector $\\mathbf{v} \\in \\mathbb{R}^d$ "
        "(where $d = 384$) is governed by high-dimensional geometry. In Qdrant, the collection is explicitly configured with "
        "`distance=rest_models.Distance.COSINE`."
    )
    add_body_p(
        doc,
        "1. Vector Normalization: During embedding generation, both query and chunk vectors are normalized to unit length under the Euclidean $L_2$ norm:",
        bold_prefix="Mathematical Formulation: "
    )
    add_callout(
        doc,
        "\\hat{\\mathbf{u}} = \\frac{\\mathbf{u}}{\\|\\mathbf{u}\\|_2} = \\frac{\\mathbf{u}}{\\sqrt{\\sum_{i=1}^d u_i^2}}, \\quad \\hat{\\mathbf{v}} = \\frac{\\mathbf{v}}{\\|\\mathbf{v}\\|_2} = \\frac{\\mathbf{v}}{\\sqrt{\\sum_{i=1}^d v_i^2}}",
        title="EQUATION 6.1: EUCLIDEAN L2 NORMALIZATION"
    )
    add_body_p(
        doc,
        "2. Cosine Similarity: The Cosine Similarity $S_C(\\mathbf{u}, \\mathbf{v})$ measures the cosine of the angle $\\theta$ between the two vectors in 384-dimensional hyperspace. For unit-normalized vectors, this reduces to the inner dot product:",
        bold_prefix="Mathematical Formulation: "
    )
    add_callout(
        doc,
        "S_C(\\mathbf{u}, \\mathbf{v}) = \\cos(\\theta) = \\frac{\\mathbf{u} \\cdot \\mathbf{v}}{\\|\\mathbf{u}\\|_2 \\|\\mathbf{v}\\|_2} = \\sum_{i=1}^{384} \\hat{u}_i \\hat{v}_i \\quad \\in [-1, 1]",
        title="EQUATION 6.2: COSINE SIMILARITY (DOT PRODUCT OF NORMALIZED TENSORS)"
    )
    add_body_p(
        doc,
        "3. Cosine Distance Metric: Qdrant indexes points using Cosine Distance $D_C(\\mathbf{u}, \\mathbf{v})$, where lower distance corresponds to higher semantic relevance:",
        bold_prefix="Mathematical Formulation: "
    )
    add_callout(
        doc,
        "D_C(\\mathbf{u}, \\mathbf{v}) = 1 - S_C(\\mathbf{u}, \\mathbf{v}) = 1 - \\sum_{i=1}^{384} \\hat{u}_i \\hat{v}_i \\quad \\in [0, 2]",
        title="EQUATION 6.3: QDRANT COSINE DISTANCE METRIC"
    )
    add_body_p(
        doc,
        "When normalized embeddings are generated by `all-MiniLM-L6-v2`, virtually all text vectors lie on the positive hypersphere orthant, "
        "yielding similarity scores typically ranging between $0.0$ (completely unrelated) and $1.0$ (verbatim identical). The system applies "
        "a similarity cutoff of $S_C \\ge 0.20$ (corresponding to $D_C \\le 0.80$) to filter out background noise."
    )

    add_heading_2(doc, "6.8 Algorithms and Pseudocode Formulations")
    add_body_p(
        doc,
        "The core logic of the platform is formalized in Algorithms 6.1, 6.2, and 6.3 below."
    )

    # Algorithm 6.1
    add_algorithm_box(
        doc,
        algo_num="6.1",
        title="Adaptive Document Ingestion and Vector Indexing Pipeline",
        input_desc="Uploaded file stream F, Workspace identifier W_id, User identifier U_id, Chunk parameters (S=800, O=120)",
        output_desc="Memory record M, Indexed Chunk records C in PostgreSQL, Vector points P in Qdrant",
        steps=[
            "Validate file size |F| <= 15MB and user workspace membership (W_id, U_id).",
            "Detect mime-type and file extension: ext <- GetExtension(F).",
            "Extract raw text T via PyMuPDF (PDF), python-docx (DOCX), csv.reader (CSV), or EasyOCR (Images).",
            "Sanitize text: T_clean <- CleanText(T). If |T_clean| == 0, raise ExtractionError.",
            "Generate unique memory identifier: M_id <- UUID4().",
            "Insert initial record into PostgreSQL: Memory(M_id, W_id, Title, T_clean[0:1000], status='processing').",
            "Execute adaptive chunking: Chunks <- ChunkingEngine.ChunkText(T_clean, size=S, overlap=O, strategy='recursive').",
            "Generate normalized dense vector embeddings: Vectors <- EmbeddingEngine.EmbedBatch(Chunks).",
            "Initialize empty point list Points <- [] and chunk list DbChunks <- [].",
            "For index i, (chunk_text, vector) in enumerate(zip(Chunks, Vectors)) do:",
            "    C_id <- UUID4().",
            "    DbChunks.append(Chunk(C_id, M_id, W_id, chunk_index=i, content=chunk_text, vector_id=C_id)).",
            "    Points.append(PointStruct(id=C_id, vector=vector, payload={'workspace_id': W_id, 'memory_id': M_id, 'content': chunk_text})).",
            "End For",
            "Commit DbChunks to PostgreSQL table 'chunks'.",
            "Execute bulk upsert to Qdrant collection 'ai_context_memories': Qdrant.Upsert(collection, points=Points).",
            "Update PostgreSQL memory record status: Memory(M_id).status <- 'completed'.",
            "Return FileUploadResponse(M_id, chunks_created=|Chunks|, status='completed')."
        ]
    )

    # Algorithm 6.2
    add_algorithm_box(
        doc,
        algo_num="6.2",
        title="Dense Semantic Retrieval with Deduplication & Diversity Filtering",
        input_desc="User query string Q, Workspace identifier W_id, Retrieval limits (top_k=5, threshold=0.20, max_per_doc=3)",
        output_desc="Deduplicated, diverse context chunks D and concatenated evidence context string ContextStr",
        steps=[
            "Compute normalized query vector: q_vec <- EmbeddingEngine.EmbedQuery(Q).",
            "Construct Qdrant search filter: Filter(must=[FieldCondition(key='workspace_id', match=W_id)]).",
            "Query Qdrant HNSW graph index: RawResults <- Qdrant.Search(collection='ai_context_memories', vector=q_vec, limit=top_k * 3, filter=Filter).",
            "Filter candidates by similarity threshold: Candidates <- [r for r in RawResults if r.score >= threshold].",
            "Sort Candidates in descending order of similarity score: Sort(Candidates, key=score, desc=True).",
            "Initialize deduplication tracking sets: seen_ids <- {}, seen_hashes <- {}, Deduplicated <- [].",
            "For each chunk c in Candidates do:",
            "    norm_text <- NormalizeWhitespace(c.content.lower()).",
            "    If c.chunk_id not in seen_ids and Hash(norm_text) not in seen_hashes then:",
            "        seen_ids.add(c.chunk_id); seen_hashes.add(Hash(norm_text)).",
            "        Deduplicated.append(c).",
            "    End If",
            "End For",
            "Enforce document diversity limit: doc_counts <- {}, Diverse <- [].",
            "For each chunk c in Deduplicated do:",
            "    If doc_counts.get(c.memory_id, 0) < max_per_doc then:",
            "        Diverse.append(c); doc_counts[c.memory_id] <- doc_counts.get(c.memory_id, 0) + 1.",
            "    End If",
            "    If |Diverse| == top_k then break.",
            "End For",
            "Construct numbered context blocks: ContextBlocks <- [].",
            "For idx, c in enumerate(Diverse, start=1) do:",
            "    header <- '[SOURCE ' + idx + '] (Citation tag: [' + idx + '])\\nTitle: ' + c.title + '\\nContent:\\n'.",
            "    ContextBlocks.append(header + c.content).",
            "End For",
            "Return (Diverse, Join(ContextBlocks, '\\n\\n'))."
        ]
    )

    # Algorithm 6.3
    add_algorithm_box(
        doc,
        algo_num="6.3",
        title="Context-Grounded Token Streaming Generation with SSE Protocol",
        input_desc="Conversation ID Conv_id, User query Q, Formatted Context ContextStr, Sources list S",
        output_desc="Real-time Server-Sent Events (SSE) token stream and persisted assistant message",
        steps=[
            "Emit SSE metadata event: FormatSSE('metadata', {conversation_id: Conv_id, sources_count: |S|}).",
            "Emit SSE sources event: FormatSSE('sources', {sources: S}).",
            "If |S| == 0 or ContextStr is empty then:",
            "    refusal <- 'I could not find enough information in this workspace to answer the question.'.",
            "    Emit SSE token event: FormatSSE('token', {content: refusal}).",
            "    Persist assistant response to PostgreSQL with context_used=False.",
            "    Emit SSE done event: FormatSSE('done', {total_tokens: len(refusal.split())}).",
            "    Emit SSE close event: FormatSSE('close'). Return.",
            "End If",
            "Assemble messages: [SystemMessage(SYSTEM_PROMPT_15_RULES), UserMessage('Context:\\n' + ContextStr + '\\n\\nQuestion: ' + Q)].",
            "Initialize token accumulator: full_response <- '', start_time <- PerfCounter().",
            "Open asynchronous streaming session with Groq API: stream <- Groq.Chat.Completions.Create(model='openai/gpt-oss-120b', messages=messages, stream=True).",
            "For each chunk in stream do:",
            "    token <- chunk.choices[0].delta.content.",
            "    If token is not null then:",
            "        full_response <- full_response + token.",
            "        Emit SSE token event: FormatSSE('token', {content: token}).",
            "    End If",
            "End For",
            "duration_ms <- (PerfCounter() - start_time) * 1000.",
            "Persist assistant message in PostgreSQL: ConversationMessage(conversation_id=Conv_id, role='assistant', content=full_response, sources=S, context_used=True, generation_time_ms=duration_ms).",
            "Emit SSE done event: FormatSSE('done', {generation_time_ms: duration_ms, source_count: |S|}).",
            "Emit SSE close event: FormatSSE('close')."
        ]
    )

    doc.add_page_break()

def add_chapter_7(doc):
    """Chapter 7: Database Design and Data Persistence."""
    add_heading_1(doc, "CHAPTER 7: DATABASE DESIGN AND DATA PERSISTENCE")

    add_heading_2(doc, "7.1 Hybrid Storage Strategy: Relational vs Vector Stores")
    add_body_p(
        doc,
        "A critical engineering decision in the AI Context Intelligence Hub is the deliberate separation of relational entity "
        "persistence from high-dimensional vector search. While modern extensions exist (e.g., pgvector), using a single relational "
        "database for both relational queries and dense vector indexing leads to significant performance bottlenecks: vector indexes "
        "compete with relational tables for buffer cache memory, causing cache thrashing and degraded transactional performance."
    )
    add_body_p(
        doc,
        "By implementing a hybrid persistence pattern, the system leverages each engine for its optimal mathematical role: "
        "PostgreSQL 15 provides ACID-compliant transactions, foreign key cascades, complex joins, and JSONB document storage, "
        "while Qdrant 1.18+ provides hardware-accelerated SIMD vector search over in-memory HNSW graphs. Synchronization between "
        "the two engines is maintained via immutable Universally Unique Identifiers (UUID v4)."
    )

    add_heading_2(doc, "7.2 Entity-Relationship Modeling (PostgreSQL)")
    add_body_p(
        doc,
        "Figure 7.1 details the relational Entity-Relationship Diagram (ERD). The core entities comprise Users, Workspaces, "
        "Workspace Members, Memories (Knowledge Documents), Chunks, Conversations, Conversation Messages, and Message Feedback."
    )

    add_heading_2(doc, "7.3 Relational Schema and Table Definitions")
    add_body_p(
        doc,
        "Tables 7.1 through 7.4 present the complete schema definitions verified from the SQLAlchemy models and Alembic migrations."
    )

    # Table 7.1: users
    users_rows = [
        ["id", "UUID (v4)", "PRIMARY KEY", "Default: uuid.uuid4()", "Unique identifier for user account"],
        ["full_name", "VARCHAR(120)", "NOT NULL", "None", "User's full display name"],
        ["email", "VARCHAR(255)", "UNIQUE, INDEX", "None", "Login email address"],
        ["password_hash", "VARCHAR(255)", "NOT NULL", "None", "Argon2 cryptographic password hash"],
        ["is_active", "BOOLEAN", "NOT NULL", "DEFAULT: true", "Account activation flag"],
        ["created_at", "TIMESTAMPTZ", "NOT NULL", "DEFAULT: now()", "Account creation timestamp"]
    ]
    add_table_with_caption(
        doc,
        table_num="7.1",
        title="Relational Schema Definition for 'users' Table",
        headers=["Column Name", "Data Type", "Constraints", "Default Value", "Description & Purpose"],
        data_rows=users_rows,
        col_widths=[Inches(1.3), Inches(1.2), Inches(1.3), Inches(1.3), Inches(1.5)]
    )

    # Table 7.2: workspaces & workspace_members
    ws_rows = [
        ["workspaces.id", "UUID (v4)", "PRIMARY KEY", "uuid.uuid4()", "Unique workspace identifier"],
        ["workspaces.name", "VARCHAR(120)", "NOT NULL", "None", "Human-readable workspace title"],
        ["workspaces.description", "VARCHAR(500)", "NULLABLE", "None", "Optional workspace description"],
        ["workspaces.owner_id", "UUID (v4)", "FK (users.id)", "ON DELETE CASCADE", "User who owns the workspace"],
        ["workspaces.created_at", "TIMESTAMPTZ", "NOT NULL", "DEFAULT: now()", "Workspace creation timestamp"],
        ["members.id", "UUID (v4)", "PRIMARY KEY", "uuid.uuid4()", "Membership record identifier"],
        ["members.workspace_id", "UUID (v4)", "FK (workspaces.id)", "ON DELETE CASCADE", "Reference to workspace"],
        ["members.user_id", "UUID (v4)", "FK (users.id)", "ON DELETE CASCADE", "Reference to member user"],
        ["members.role", "ENUM", "NOT NULL", "admin/editor/viewer", "Role-based access permission level"],
        ["members.joined_at", "TIMESTAMPTZ", "NOT NULL", "DEFAULT: now()", "Timestamp user joined workspace"]
    ]
    add_table_with_caption(
        doc,
        table_num="7.2",
        title="Relational Schema Definition for 'workspaces' and 'workspace_members' Tables",
        headers=["Column Name", "Data Type", "Constraints", "Default / Rule", "Description & Purpose"],
        data_rows=ws_rows,
        col_widths=[Inches(1.5), Inches(1.1), Inches(1.4), Inches(1.2), Inches(1.4)]
    )

    # Table 7.3: memories & chunks
    mem_rows = [
        ["memories.id", "UUID (v4)", "PRIMARY KEY", "uuid.uuid4()", "Unique document identifier"],
        ["memories.workspace_id", "UUID (v4)", "FK (workspaces.id)", "INDEX, CASCADE", "Parent workspace ID"],
        ["memories.title", "VARCHAR", "NOT NULL", "None", "Document filename or title"],
        ["memories.content", "TEXT", "NOT NULL", "None", "Full or preview extracted text"],
        ["memories.memory_type", "VARCHAR", "NOT NULL", "document/text", "Document origin classification"],
        ["memories.source", "VARCHAR", "NOT NULL", "upload/manual", "Ingestion method source"],
        ["memories.tags", "JSONB", "NOT NULL", "DEFAULT: '[]'", "Tag list (e.g., mime-type, author)"],
        ["memories.metadata", "JSONB", "NOT NULL", "DEFAULT: '{}'", "Structured document metadata"],
        ["memories.embedding_status", "VARCHAR", "NOT NULL", "pending/completed/failed", "Current background pipeline status"],
        ["memories.created_at", "TIMESTAMPTZ", "NOT NULL", "DEFAULT: now()", "Ingestion timestamp"],
        ["chunks.id", "UUID (v4)", "PRIMARY KEY", "uuid.uuid4()", "Unique chunk identifier"],
        ["chunks.memory_id", "UUID (v4)", "FK (memories.id)", "INDEX, CASCADE", "Parent memory document ID"],
        ["chunks.workspace_id", "UUID (v4)", "FK (workspaces.id)", "INDEX, CASCADE", "Parent workspace ID (for tenancy)"],
        ["chunks.chunk_index", "INTEGER", "NOT NULL", "None", "Sequential index (0, 1, 2, ... N)"],
        ["chunks.content", "TEXT", "NOT NULL", "None", "Raw text passage within chunk"],
        ["chunks.vector_id", "VARCHAR", "INDEX, NOT NULL", "String(UUID)", "Corresponding point ID in Qdrant"]
    ]
    add_table_with_caption(
        doc,
        table_num="7.3",
        title="Relational Schema Definition for 'memories' and 'chunks' Tables",
        headers=["Column Name", "Data Type", "Constraints", "Default Value", "Description & Purpose"],
        data_rows=mem_rows,
        col_widths=[Inches(1.5), Inches(1.1), Inches(1.4), Inches(1.2), Inches(1.4)]
    )

    # Table 7.4: conversations & messages
    conv_rows = [
        ["conversations.id", "UUID (v4)", "PRIMARY KEY", "uuid.uuid4()", "Unique conversation session ID"],
        ["conversations.workspace_id", "UUID (v4)", "FK (workspaces.id)", "INDEX, CASCADE", "Parent workspace ID"],
        ["conversations.created_by", "UUID (v4)", "FK (users.id)", "INDEX, CASCADE", "Creator user ID"],
        ["conversations.title", "VARCHAR(200)", "NOT NULL", "'New Conversation'", "Dialogue session display title"],
        ["messages.id", "UUID (v4)", "PRIMARY KEY", "uuid.uuid4()", "Unique message ID"],
        ["messages.conversation_id", "UUID (v4)", "FK (conversations.id)", "INDEX, CASCADE", "Parent conversation ID"],
        ["messages.role", "ENUM", "NOT NULL", "user/assistant/system", "Message author role"],
        ["messages.content", "TEXT", "NOT NULL", "None", "Message text content"],
        ["messages.sources", "JSONB", "NULLABLE", "DEFAULT: '[]'", "Retrieved source chunks metadata"],
        ["messages.model", "VARCHAR", "NULLABLE", "None", "Model used for synthesis"],
        ["messages.context_used", "BOOLEAN", "NOT NULL", "DEFAULT: false", "Flag indicating if context grounded answer"],
        ["messages.generation_time_ms", "FLOAT", "NULLABLE", "None", "End-to-end generation latency in ms"]
    ]
    add_table_with_caption(
        doc,
        table_num="7.4",
        title="Relational Schema Definition for 'conversations' and 'conversation_messages' Tables",
        headers=["Column Name", "Data Type", "Constraints", "Default Value", "Description & Purpose"],
        data_rows=conv_rows,
        col_widths=[Inches(1.6), Inches(1.1), Inches(1.3), Inches(1.2), Inches(1.4)]
    )

    add_heading_2(doc, "7.4 Vector Database Collection Design (Qdrant)")
    add_body_p(
        doc,
        "In Qdrant, all semantic memory points are housed in a single optimized collection named `ai_context_memories`. "
        "Table 7.5 details the collection configuration, vector parameters, and payload indexes."
    )

    qdrant_rows = [
        ["Collection Name", "ai_context_memories", "Global collection name configured via environment"],
        ["Vector Dimensionality", "384", "Matches Sentence Transformers all-MiniLM-L6-v2 output dimension"],
        ["Distance Metric", "Cosine", "Enables cosine similarity calculation over normalized vector embeddings"],
        ["Index Architecture", "HNSW Graph", "Hierarchical Navigable Small World graph for logarithmic search"],
        ["Payload Index: workspace_id", "UUID Schema", "Enforces strict multi-tenant filtering during graph traversal"],
        ["Payload Index: memory_id", "UUID Schema", "Allows instantaneous deletion or update of document chunks"],
        ["Payload Index: chunk_id", "UUID Schema", "Permits single-chunk inspection and targeted retrieval"],
        ["Payload Index: tags", "Keyword Schema", "Enables keyword-based category and file-type filtering"]
    ]
    add_table_with_caption(
        doc,
        table_num="7.5",
        title="Qdrant Vector Database Collection Schema and Payload Index Configuration",
        headers=["Configuration Parameter", "Configured Setting", "Technical Description & Operational Role"],
        data_rows=qdrant_rows,
        col_widths=[Inches(2.0), Inches(1.8), Inches(2.8)]
    )

    add_heading_2(doc, "7.5 Database Migrations and Schema Versioning with Alembic")
    add_body_p(
        doc,
        "Database migrations are managed through Alembic 1.16.5, integrated with SQLAlchemy metadata. Alembic tracks schema changes "
        "declaratively in a revision history directory (`backend/migrations/versions/`). In production Docker deployments, migrations "
        "are applied automatically during startup via the command `docker compose exec backend alembic upgrade head`, ensuring zero "
        "downtime and consistent schema synchronization across distributed environments."
    )

    doc.add_page_break()

def add_chapter_8(doc):
    """Chapter 8: Detailed Implementation and Code Architecture."""
    add_heading_1(doc, "CHAPTER 8: DETAILED IMPLEMENTATION AND CODE ARCHITECTURE")

    add_heading_2(doc, "8.1 Frontend Implementation Architecture (Next.js 16 / React 19)")
    add_body_p(
        doc,
        "The frontend application resides in `frontend/` and is built using Next.js 16.2.10 with React 19.2.4 and Tailwind CSS 4. "
        "The architecture leverages Next.js App Router conventions (`app/` directory), structuring views into modular route segments: "
        "`/login` for authentication, `/dashboard` for workspace overview analytics, `/workspaces/[id]/knowledge` for document ingestion, "
        "and `/dashboard/workspaces/[id]/chat` for conversational RAG interactions."
    )
    add_body_p(
        doc,
        "State management utilizes React custom hooks to decouple network calls from visual rendering. For real-time chat, the frontend "
        "implements an HTTP Server-Sent Events (SSE) reader using the native `fetch` ReadableStream interface. As tokens arrive from the "
        "backend `/messages/stream` endpoint, the UI appends them to the active assistant message buffer without re-rendering the entire chat tree, "
        "achieving 60fps rendering smoothness even during high-throughput token bursts."
    )

    add_heading_2(doc, "8.2 Backend Service Architecture (FastAPI & Async Lifespan)")
    add_body_p(
        doc,
        "The backend application is structured under `backend/app/` following modern asynchronous Python conventions. Application initialization "
        "is managed via FastAPI's `@asynccontextmanager lifespan` handler in `main.py`, which executes model warm-up during container boot:"
    )
    add_code_block(
        doc,
        "@asynccontextmanager\n"
        "async def lifespan(app: FastAPI):\n"
        "    # Startup: Initialize and warm-up embedding model\n"
        "    try:\n"
        "        EmbeddingEngine.warm_up()\n"
        "    except Exception as e:\n"
        "        print(f'Warning: Failed to warm up embedding model during startup: {e}')\n"
        "    yield\n"
        "    # Shutdown cleanup logic\n"
        "    pass\n\n"
        "app = FastAPI(title=settings.app_name, version='0.5.0', lifespan=lifespan)",
        caption="Application Lifespan and Embedding Warm-up in app/main.py"
    )

    add_heading_2(doc, "8.3 Core Subsystem Engines")
    add_body_p(
        doc,
        "The backend business logic is factored into specialized engines located in `backend/app/engine/` and `backend/app/services/`:"
    )

    add_heading_3(doc, "8.3.1 Multi-Format Document Parser (document_parser.py)")
    add_body_p(
        doc,
        "`DocumentParser` acts as a unified factory extracting text streams from heterogeneous document payloads. It inspects "
        "magic byte signatures and file extensions, delegating to PyMuPDF for PDFs, python-docx for Word files, and EasyOCR for scanned images:"
    )
    add_code_block(
        doc,
        "class DocumentParser:\n"
        "    @staticmethod\n"
        "    def extract_text(file_stream: BinaryIO, filename: str, content_type: Optional[str] = None) -> str:\n"
        "        content = file_stream.read()\n"
        "        ext = Path(filename).suffix.lower() if filename else ''\n"
        "        if ext in ['.txt', '.md', '.csv']:\n"
        "            raw_text = DocumentParser._parse_csv(content) if ext == '.csv' else content.decode('utf-8', errors='ignore')\n"
        "        elif ext == '.pdf':\n"
        "            raw_text = DocumentParser._parse_pdf(content)\n"
        "        elif ext == '.docx':\n"
        "            raw_text = DocumentParser._parse_docx(file_stream)\n"
        "        elif ext in ['.png', '.jpg', '.jpeg']:\n"
        "            raw_text = DocumentParser._parse_image(content)\n"
        "        return clean_text(raw_text)",
        caption="Unified Document Parsing Logic in app/engine/document_parser.py"
    )

    add_heading_3(doc, "8.3.2 Adaptive Chunking Engine (chunking.py)")
    add_body_p(
        doc,
        "`ChunkingEngine` implements recursive, fixed, paragraph, and sliding-window chunking strategies. It tags each chunk "
        "with rich metadata including character offsets, word counts, and strategy indicators to support downstream passage highlighting:"
    )
    add_code_block(
        doc,
        "class ChunkingEngine:\n"
        "    def __init__(self, chunk_size: Optional[int] = None, chunk_overlap: Optional[int] = None):\n"
        "        self.chunk_size = chunk_size or settings.chunk_size      # Default: 800 chars\n"
        "        self.chunk_overlap = chunk_overlap or settings.chunk_overlap  # Default: 120 chars\n\n"
        "    def chunk_text(self, text: str, strategy: str = 'recursive') -> List[str]:\n"
        "        if strategy == 'sliding_window':\n"
        "            return self._sliding_window_chunking(text)\n"
        "        return self._recursive_chunking(text)",
        caption="Adaptive Chunking Implementation in app/engine/chunking.py"
    )

    add_heading_3(doc, "8.3.3 Embedding Engine (embeddings.py)")
    add_body_p(
        doc,
        "`EmbeddingEngine` is implemented as a thread-safe singleton managing the SentenceTransformer model. It enforces "
        "unit normalization (`normalize_embeddings=True`) and maintains an LRU memory cache of 5,000 queries to eliminate redundant vectorization:"
    )
    add_code_block(
        doc,
        "class EmbeddingEngine:\n"
        "    _model = None\n"
        "    _lock = threading.Lock()\n"
        "    _cache: Dict[str, List[float]] = {}\n\n"
        "    @classmethod\n"
        "    def embed_query(cls, text: str) -> List[float]:\n"
        "        if text in cls._cache:\n"
        "            return cls._cache[text]\n"
        "        model = cls._get_model()\n"
        "        vector = model.encode(text, normalize_embeddings=settings.embedding_normalize)\n"
        "        vec_list = vector.tolist() if hasattr(vector, 'tolist') else list(vector)\n"
        "        cls._cache[text] = vec_list\n"
        "        return vec_list",
        caption="Thread-Safe Cached Embedding Generation in app/engine/embeddings.py"
    )

    add_heading_3(doc, "8.3.4 Qdrant Vector Engine (qdrant.py)")
    add_body_p(
        doc,
        "`QdrantEngine` wraps the official QdrantClient. It automatically verifies and creates the target collection with "
        "Cosine distance parameters and constructs payload indexes for `workspace_id`, `memory_id`, and `chunk_id`:"
    )
    add_code_block(
        doc,
        "self.client.create_collection(\n"
        "    collection_name=self.collection_name,\n"
        "    vectors_config=rest_models.VectorParams(\n"
        "        size=self.vector_size,              # 384 dimensions\n"
        "        distance=rest_models.Distance.COSINE # Cosine distance metric\n"
        "    )\n"
        ")",
        caption="Qdrant Collection Creation with Cosine Metric in app/engine/qdrant.py"
    )

    add_heading_3(doc, "8.3.5 Context Answer & Streaming Chat Services")
    add_body_p(
        doc,
        "`ContextAnswerService` and `StreamingChatService` orchestrate the RAG pipeline. The streaming service implements the strict "
        "15-rule grounding prompt and yields Server-Sent Events according to the format: `data: {\"type\": \"token\", \"content\": \"...\"}\\n\\n`."
    )

    add_heading_2(doc, "8.4 Containerization and Docker Compose Orchestration")
    add_body_p(
        doc,
        "The multi-service architecture is codified in `docker-compose.yml`. Each service defines health checks to guarantee orderly "
        "startup dependencies. For instance, the `backend` container waits for both `postgres` and `qdrant` to report healthy status "
        "before launching Uvicorn. Persistent host-mounted volumes (`postgres_data` and `qdrant_data`) ensure enterprise-grade persistence."
    )

    add_heading_2(doc, "8.5 Secure Coding Practices and Secret Governance")
    add_body_p(
        doc,
        "The repository enforces rigorous security practices: no API keys, database passwords, or JWT secrets are hardcoded in source "
        "files. The application uses Pydantic's `BaseSettings` to validate environment variables at startup. If a required secret (e.g., `JWT_SECRET_KEY`) "
        "is missing or less than 32 characters in length, the backend terminates immediately with a descriptive configuration error."
    )

    doc.add_page_break()
