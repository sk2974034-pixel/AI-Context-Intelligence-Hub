"use client";

import { useEffect, useState, useRef, ChangeEvent, FormEvent } from "react";
import { useParams } from "next/navigation";
import {
  getMemories,
  uploadDocument,
  uploadText,
  deleteMemory,
  rebuildEmbeddings,
  listChunks,
  searchSemantic,
  Memory,
  ChunkItem,
  SearchMemoryResult,
} from "@/lib/api";
import {
  UploadCloud,
  File,
  Trash2,
  CheckCircle2,
  AlertCircle,
  Loader2,
  Database,
  Search,
  Plus,
  FileText,
  Layers,
  Sparkles,
  RefreshCw,
  X,
  Code2,
  ExternalLink,
  ChevronRight,
  Filter,
  Clock,
} from "lucide-react";

export default function KnowledgePage() {
  const params = useParams();
  const workspaceId = params.workspaceId as string;

  const [activeTab, setActiveTab] = useState<"library" | "search" | "text-upload">("library");
  const [memories, setMemories] = useState<Memory[]>([]);
  const [loading, setLoading] = useState(true);
  const [uploading, setUploading] = useState(false);
  const [rebuilding, setRebuilding] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");
  const [filterQuery, setFilterQuery] = useState("");

  // Inspect Chunks Modal
  const [selectedMemoryForChunks, setSelectedMemoryForChunks] = useState<Memory | null>(null);
  const [chunks, setChunks] = useState<ChunkItem[]>([]);
  const [chunksLoading, setChunksLoading] = useState(false);

  // Semantic Search State
  const [searchQuery, setSearchQuery] = useState("");
  const [similarityThreshold, setSimilarityThreshold] = useState(0.25);
  const [searchResults, setSearchResults] = useState<SearchMemoryResult[]>([]);
  const [searching, setSearching] = useState(false);
  const [hasSearched, setHasSearched] = useState(false);

  // Manual Text Upload State
  const [textTitle, setTextTitle] = useState("");
  const [textContent, setTextContent] = useState("");
  const [textTags, setTextTags] = useState("");

  const fileInputRef = useRef<HTMLInputElement>(null);
  const pollingRef = useRef<NodeJS.Timeout | null>(null);

  const fetchKnowledge = async () => {
    try {
      const res = await getMemories(workspaceId, 1, 100);
      const items = res.items || [];
      setMemories(items);

      // Check if any items are still pending or processing
      const hasActive = items.some((m) => {
        const s = (m.embedding_status || "").toLowerCase().trim();
        return s === "processing" || s === "pending";
      });

      if (hasActive) {
        if (pollingRef.current) clearTimeout(pollingRef.current);
        pollingRef.current = setTimeout(() => {
          fetchKnowledge();
        }, 3000);
      } else {
        if (pollingRef.current) {
          clearTimeout(pollingRef.current);
          pollingRef.current = null;
        }
      }
    } catch (err) {
      console.error("Failed to load knowledge memories:", err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchKnowledge();

    return () => {
      if (pollingRef.current) {
        clearTimeout(pollingRef.current);
        pollingRef.current = null;
      }
    };
  }, [workspaceId]);

  const handleFileUpload = async (e: ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;

    setUploading(true);
    setError("");
    setSuccess("");

    try {
      const res = await uploadDocument(workspaceId, file);
      setSuccess(`Document "${file.name}" uploaded. Embedding processing started (${res.chunks_created} estimated chunks).`);
      await fetchKnowledge();
    } catch (err) {
      if (err instanceof Error) {
        setError(err.message);
      } else {
        setError("Failed to upload document.");
      }
    } finally {
      setUploading(false);
      if (fileInputRef.current) fileInputRef.current.value = "";
    }
  };

  const handleTextUpload = async (e: FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    if (!textTitle.trim() || !textContent.trim()) return;

    setUploading(true);
    setError("");
    setSuccess("");

    const tagsArray = textTags
      .split(",")
      .map((t) => t.trim())
      .filter(Boolean);

    try {
      const res = await uploadText(workspaceId, {
        title: textTitle.trim(),
        content: textContent.trim(),
        tags: tagsArray,
        source: "manual",
      });
      setSuccess(`Knowledge snippet "${textTitle}" saved and queued for embedding generation.`);
      setTextTitle("");
      setTextContent("");
      setTextTags("");
      setActiveTab("library");
      await fetchKnowledge();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to save text snippet.");
    } finally {
      setUploading(false);
    }
  };

  const handleDelete = async (memoryId: string, title: string) => {
    if (!confirm(`Are you sure you want to delete "${title}"? This will also remove all its vector chunks from Qdrant.`)) {
      return;
    }

    try {
      await deleteMemory(workspaceId, memoryId);
      setMemories((prev) => prev.filter((m) => m.id !== memoryId));
      setSuccess(`Document "${title}" deleted.`);
    } catch {
      setError("Failed to delete document.");
    }
  };

  const handleRebuildEmbeddings = async () => {
    if (!confirm("Rebuild all vector embeddings for this workspace?")) return;

    setRebuilding(true);
    setError("");
    setSuccess("");

    try {
      const res = await rebuildEmbeddings(workspaceId);
      setSuccess(`Rebuilding vector embeddings for ${res.queued_count} knowledge items.`);
      await fetchKnowledge();
    } catch {
      setError("Failed to trigger embedding rebuild.");
    } finally {
      setRebuilding(false);
    }
  };

  const handleInspectChunks = async (mem: Memory) => {
    setSelectedMemoryForChunks(mem);
    setChunksLoading(true);
    try {
      const items = await listChunks(workspaceId, mem.id, 200);
      setChunks(items);
    } catch (err) {
      console.error("Failed to load chunks", err);
    } finally {
      setChunksLoading(false);
    }
  };

  const handleSemanticSearch = async (e?: FormEvent) => {
    if (e) e.preventDefault();
    if (!searchQuery.trim()) return;

    setSearching(true);
    setError("");
    setHasSearched(true);

    try {
      const results = await searchSemantic(workspaceId, {
        query: searchQuery.trim(),
        limit: 10,
        similarity_threshold: similarityThreshold,
        hybrid: true,
      });
      setSearchResults(results);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Semantic search failed.");
    } finally {
      setSearching(false);
    }
  };

  const filteredMemories = memories.filter((m) =>
    m.title.toLowerCase().includes(filterQuery.toLowerCase()) ||
    m.source.toLowerCase().includes(filterQuery.toLowerCase()),
  );

  return (
    <div className="p-6 sm:p-8 max-w-7xl mx-auto space-y-8">
      {/* Page Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pb-4 border-b border-slate-800">
        <div>
          <div className="flex items-center gap-2.5">
            <div className="p-2 rounded-xl bg-cyan-500/10 border border-cyan-500/20 text-cyan-400">
              <Database className="h-5 w-5" />
            </div>
            <div>
              <h1 className="text-2xl sm:text-3xl font-extrabold tracking-tight text-white">
                Knowledge Management
              </h1>
              <p className="text-slate-400 text-xs sm:text-sm mt-0.5">
                Ingest, chunk, and index team documents into 384-dimensional Qdrant vector memory.
              </p>
            </div>
          </div>
        </div>

        <div className="flex items-center gap-3">
          <button
            onClick={handleRebuildEmbeddings}
            disabled={rebuilding || memories.length === 0}
            className="secondary-button text-xs !py-2 !px-3 flex items-center gap-1.5"
            title="Rebuild all Qdrant embeddings"
          >
            <RefreshCw className={`h-3.5 w-3.5 ${rebuilding ? "animate-spin text-cyan-400" : ""}`} />
            <span>Re-Index Vectors</span>
          </button>

          <button
            onClick={() => fileInputRef.current?.click()}
            disabled={uploading}
            className="primary-button text-xs !py-2 !px-4 flex items-center gap-1.5 font-bold shadow-lg shadow-cyan-500/10"
          >
            {uploading ? (
              <>
                <Loader2 className="h-3.5 w-3.5 animate-spin" />
                <span>Uploading…</span>
              </>
            ) : (
              <>
                <UploadCloud className="h-4 w-4" />
                <span>Upload Document</span>
              </>
            )}
          </button>
        </div>
      </div>

      {/* Notifications */}
      {error && (
        <div className="p-4 rounded-xl bg-red-500/10 border border-red-500/30 flex gap-3 text-red-300 text-xs sm:text-sm">
          <AlertCircle className="h-5 w-5 shrink-0 text-red-400" />
          <p>{error}</p>
        </div>
      )}
      {success && (
        <div className="p-4 rounded-xl bg-emerald-500/10 border border-emerald-500/30 flex gap-3 text-emerald-300 text-xs sm:text-sm">
          <CheckCircle2 className="h-5 w-5 shrink-0 text-emerald-400" />
          <p>{success}</p>
        </div>
      )}

      {/* Hidden File Input */}
      <input
        type="file"
        ref={fileInputRef}
        className="hidden"
        onChange={handleFileUpload}
        accept=".pdf,.txt,.md,.csv,.docx,.png,.jpg,.jpeg"
      />

      {/* Navigation Tabs */}
      <div className="flex items-center gap-2 border-b border-slate-800 pb-2">
        <button
          onClick={() => setActiveTab("library")}
          className={`flex items-center gap-2 px-4 py-2 rounded-xl text-xs font-semibold transition-colors ${
            activeTab === "library"
              ? "bg-cyan-500/15 text-cyan-300 border border-cyan-500/30 shadow-sm"
              : "text-slate-400 hover:text-slate-200 hover:bg-slate-900/60"
          }`}
        >
          <FileText className="h-4 w-4" />
          <span>Knowledge Documents ({memories.length})</span>
        </button>

        <button
          onClick={() => setActiveTab("search")}
          className={`flex items-center gap-2 px-4 py-2 rounded-xl text-xs font-semibold transition-colors ${
            activeTab === "search"
              ? "bg-cyan-500/15 text-cyan-300 border border-cyan-500/30 shadow-sm"
              : "text-slate-400 hover:text-slate-200 hover:bg-slate-900/60"
          }`}
        >
          <Search className="h-4 w-4" />
          <span>Semantic Vector Search</span>
        </button>

        <button
          onClick={() => setActiveTab("text-upload")}
          className={`flex items-center gap-2 px-4 py-2 rounded-xl text-xs font-semibold transition-colors ${
            activeTab === "text-upload"
              ? "bg-cyan-500/15 text-cyan-300 border border-cyan-500/30 shadow-sm"
              : "text-slate-400 hover:text-slate-200 hover:bg-slate-900/60"
          }`}
        >
          <Plus className="h-4 w-4" />
          <span>Paste Raw Text</span>
        </button>
      </div>

      {/* TAB 1: KNOWLEDGE LIBRARY */}
      {activeTab === "library" && (
        <div className="space-y-6">
          {/* Drag & Drop Hero Box */}
          <div
            onClick={() => fileInputRef.current?.click()}
            className="glass rounded-2xl border-2 border-dashed border-slate-700/80 bg-slate-900/40 p-8 sm:p-10 text-center hover:bg-slate-900/60 hover:border-cyan-500/50 transition-all cursor-pointer group"
          >
            <div className="flex flex-col items-center">
              <div className="h-14 w-14 rounded-2xl bg-cyan-500/10 border border-cyan-500/20 flex items-center justify-center mb-4 group-hover:scale-105 transition-transform text-cyan-400">
                <UploadCloud className="h-7 w-7" />
              </div>
              <p className="text-base font-bold text-white">
                Drop documents here or click to browse
              </p>
              <p className="text-xs text-slate-400 mt-1.5 max-w-md">
                Supported formats: <strong>PDF, TXT, Markdown (.md), CSV, DOCX</strong>. Files are automatically extracted, chunked, and embedded into Qdrant.
              </p>
              <div className="mt-4 flex items-center gap-2">
                <span className="inline-flex items-center px-2.5 py-1 rounded-full text-[10px] font-mono font-semibold bg-slate-800 text-slate-300 border border-slate-700">
                  Max size: 10 MB
                </span>
                <span className="inline-flex items-center px-2.5 py-1 rounded-full text-[10px] font-mono font-semibold bg-cyan-950/60 text-cyan-300 border border-cyan-800/60">
                  384-dim all-MiniLM-L6-v2
                </span>
              </div>
            </div>
          </div>

          {/* Filter Bar & Document Count */}
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 pt-2">
            <div className="relative flex-1 max-w-md">
              <Search className="absolute left-3 top-2.5 h-4 w-4 text-slate-500" />
              <input
                type="text"
                value={filterQuery}
                onChange={(e) => setFilterQuery(e.target.value)}
                placeholder="Filter documents by name or source..."
                className="field !pl-9 !py-1.5 !text-xs !bg-slate-900/60"
              />
            </div>
            <span className="text-xs text-slate-500 font-medium">
              Showing {filteredMemories.length} of {memories.length} documents
            </span>
          </div>

          {/* Document Table / List */}
          {loading ? (
            <div className="py-12 flex justify-center">
              <Loader2 className="h-6 w-6 text-cyan-400 animate-spin" />
            </div>
          ) : filteredMemories.length === 0 ? (
            <div className="glass rounded-2xl bg-slate-900/30 border border-slate-800 p-12 text-center">
              <File className="h-10 w-10 text-slate-600 mx-auto mb-3" />
              <h3 className="text-sm font-semibold text-white">
                {memories.length === 0 ? "No knowledge uploaded yet" : "No matching documents"}
              </h3>
              <p className="text-xs text-slate-400 mt-1 max-w-sm mx-auto">
                {memories.length === 0
                  ? "Upload your first file above to build your team's searchable context base."
                  : "Try clearing your search filter to view all documents."}
              </p>
            </div>
          ) : (
            <div className="grid gap-3">
              {filteredMemories.map((mem) => {
                const status = (mem.embedding_status || "").toLowerCase().trim();
                const isReady = status === "completed" || status === "ready";
                const isProcessing = status === "processing" || status === "pending";
                const isFailed = status === "failed";

                return (
                  <div
                    key={mem.id}
                    className="glass rounded-xl p-4 flex flex-col sm:flex-row sm:items-center justify-between gap-4 border border-slate-800/80 bg-slate-900/40 hover:border-slate-700 transition"
                  >
                    <div className="flex items-center gap-3.5 min-w-0">
                      <div className="h-10 w-10 rounded-xl bg-indigo-500/10 border border-indigo-500/20 flex items-center justify-center text-indigo-400 shrink-0">
                        <FileText className="h-5 w-5" />
                      </div>
                      <div className="min-w-0">
                        <p className="text-sm font-bold text-slate-100 truncate">
                          {mem.title}
                        </p>
                        <div className="flex flex-wrap items-center gap-2 mt-1 text-[11px] text-slate-500">
                          <span className="font-mono uppercase">{mem.source}</span>
                          <span>•</span>
                          <span>{new Date(mem.created_at).toLocaleDateString()}</span>
                          {mem.tags && mem.tags.length > 0 && (
                            <>
                              <span>•</span>
                              <span className="text-cyan-400 font-mono">
                                {mem.tags.join(", ")}
                              </span>
                            </>
                          )}
                        </div>
                      </div>
                    </div>

                    {/* Status & Actions */}
                    <div className="flex items-center gap-4 shrink-0">
                      {/* Status Badge */}
                      <div className="flex items-center gap-1.5">
                        {isReady ? (
                          <span className="inline-flex items-center gap-1 px-2.5 py-1 rounded-full text-xs font-semibold bg-emerald-500/10 text-emerald-400 border border-emerald-500/20">
                            <CheckCircle2 className="h-3.5 w-3.5" />
                            Ready
                          </span>
                        ) : isProcessing ? (
                          <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full text-xs font-semibold bg-amber-500/10 text-amber-400 border border-amber-500/20">
                            <Loader2 className="h-3.5 w-3.5 animate-spin" />
                            {status === "processing" ? "Processing…" : "Pending…"}
                          </span>
                        ) : isFailed ? (
                          <span
                            className="inline-flex items-center gap-1 px-2.5 py-1 rounded-full text-xs font-semibold bg-red-500/10 text-red-400 border border-red-500/20"
                            title={(mem as unknown as { metadata?: { error?: string } }).metadata?.error || "Document embedding processing failed"}
                          >
                            <AlertCircle className="h-3.5 w-3.5" />
                            Failed
                          </span>
                        ) : (
                          <span className="inline-flex items-center gap-1 px-2.5 py-1 rounded-full text-xs font-semibold bg-slate-800 text-slate-400 border border-slate-700">
                            <Clock className="h-3.5 w-3.5" />
                            {mem.embedding_status || "Queued"}
                          </span>
                        )}
                      </div>

                      {/* Inspect Chunks Button */}
                      <button
                        type="button"
                        onClick={() => handleInspectChunks(mem)}
                        className="px-2.5 py-1 rounded-lg bg-slate-950 border border-slate-800 text-xs font-semibold text-slate-300 hover:border-cyan-500/40 hover:text-cyan-300 transition-colors"
                      >
                        Inspect Chunks
                      </button>

                      {/* Delete Button */}
                      <button
                        type="button"
                        onClick={() => handleDelete(mem.id, mem.title)}
                        className="p-1.5 rounded-lg text-slate-500 hover:text-red-400 hover:bg-red-500/10 transition-colors"
                        title="Delete Document & Chunks"
                      >
                        <Trash2 className="h-4 w-4" />
                      </button>
                    </div>
                  </div>
                );
              })}
            </div>
          )}
        </div>
      )}

      {/* TAB 2: SEMANTIC VECTOR SEARCH */}
      {activeTab === "search" && (
        <div className="space-y-6">
          <div className="glass rounded-2xl p-6 bg-slate-900/40 border border-slate-800/80 space-y-4">
            <h2 className="text-base font-bold text-white flex items-center gap-2">
              <Search className="h-4 w-4 text-cyan-400" />
              Live Semantic Retrieval Test
            </h2>
            <p className="text-xs text-slate-400">
              Test how Qdrant vector retrieval matches user queries against your workspace knowledge chunks using dense cosine similarity.
            </p>

            <form onSubmit={handleSemanticSearch} className="space-y-4">
              <div className="flex gap-3">
                <input
                  type="text"
                  value={searchQuery}
                  onChange={(e) => setSearchQuery(e.target.value)}
                  placeholder="e.g. What database and embeddings are used in our platform?"
                  className="field flex-1 !text-sm"
                  autoFocus
                />
                <button
                  type="submit"
                  disabled={searching || !searchQuery.trim()}
                  className="primary-button text-xs !py-2 !px-6 font-bold flex items-center gap-2 shrink-0"
                >
                  {searching ? (
                    <>
                      <Loader2 className="h-4 w-4 animate-spin" />
                      <span>Searching…</span>
                    </>
                  ) : (
                    <>
                      <Search className="h-4 w-4" />
                      <span>Search Vector Index</span>
                    </>
                  )}
                </button>
              </div>

              {/* Threshold Slider */}
              <div className="flex items-center gap-4 pt-1">
                <span className="text-xs text-slate-400 font-medium shrink-0">
                  Similarity Threshold:
                </span>
                <input
                  type="range"
                  min="0.1"
                  max="0.8"
                  step="0.05"
                  value={similarityThreshold}
                  onChange={(e) => setSimilarityThreshold(parseFloat(e.target.value))}
                  className="flex-1 max-w-xs accent-cyan-400"
                />
                <span className="text-xs font-mono font-bold text-cyan-400">
                  {(similarityThreshold * 100).toFixed(0)}%
                </span>
              </div>
            </form>
          </div>

          {/* Search Results Display */}
          {hasSearched && (
            <div className="space-y-4">
              <div className="flex items-center justify-between">
                <h3 className="text-sm font-bold text-slate-200">
                  Retrieved Results ({searchResults.length})
                </h3>
              </div>

              {searchResults.length === 0 ? (
                <div className="glass rounded-2xl bg-slate-900/30 border border-slate-800 p-8 text-center text-xs text-slate-500">
                  No matching context chunks found above the {(similarityThreshold * 100).toFixed(0)}% similarity threshold. Try lowering the threshold or uploading relevant documents.
                </div>
              ) : (
                <div className="grid gap-4">
                  {searchResults.map((result) => (
                    <div
                      key={result.memory_id}
                      className="glass rounded-xl p-5 bg-slate-900/40 border border-slate-800/90 space-y-3"
                    >
                      <div className="flex items-center justify-between pb-2 border-b border-slate-800">
                        <div className="flex items-center gap-2 min-w-0">
                          <FileText className="h-4 w-4 text-cyan-400 shrink-0" />
                          <h4 className="font-bold text-sm text-slate-200 truncate">
                            {result.title}
                          </h4>
                        </div>
                        <span className="px-2.5 py-0.5 rounded-full text-xs font-mono font-bold bg-emerald-500/10 text-emerald-400 border border-emerald-500/20">
                          {(result.best_score * 100).toFixed(1)}% match
                        </span>
                      </div>

                      <div className="space-y-2">
                        {result.matched_chunks.map((chunk) => (
                          <div
                            key={chunk.chunk_id}
                            className="p-3 rounded-lg bg-slate-950/70 border border-slate-800 text-xs text-slate-300 font-mono leading-relaxed"
                          >
                            <p className="line-clamp-4">
                              {chunk.content}
                            </p>
                            <div className="mt-2 flex items-center justify-between text-[10px] text-slate-500">
                              <span>Score: {(chunk.score * 100).toFixed(1)}%</span>
                              <span>chunk_id: {chunk.chunk_id.substring(0, 8)}...</span>
                            </div>
                          </div>
                        ))}
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </div>
          )}
        </div>
      )}

      {/* TAB 3: PASTE RAW TEXT */}
      {activeTab === "text-upload" && (
        <div className="glass rounded-2xl p-6 sm:p-8 bg-slate-900/40 border border-slate-800/80 max-w-3xl space-y-5">
          <div>
            <h2 className="text-base font-bold text-white">
              Add Text Knowledge Directly
            </h2>
            <p className="text-xs text-slate-400 mt-0.5">
              Paste procedures, API docs, release notes, or meeting summaries directly into the workspace vector store.
            </p>
          </div>

          <form onSubmit={handleTextUpload} className="space-y-4">
            <div className="space-y-1">
              <label className="text-xs font-semibold text-slate-300">
                Knowledge Title
              </label>
              <input
                type="text"
                required
                className="field !text-sm"
                placeholder="e.g., Q3 Architecture Roadmap & Database Decisions"
                value={textTitle}
                onChange={(e) => setTextTitle(e.target.value)}
                disabled={uploading}
              />
            </div>

            <div className="space-y-1">
              <label className="text-xs font-semibold text-slate-300">
                Tags (Comma separated)
              </label>
              <input
                type="text"
                className="field !text-xs"
                placeholder="engineering, architecture, onboarding"
                value={textTags}
                onChange={(e) => setTextTags(e.target.value)}
                disabled={uploading}
              />
            </div>

            <div className="space-y-1">
              <label className="text-xs font-semibold text-slate-300">
                Text Content
              </label>
              <textarea
                required
                className="field min-h-[180px] !text-xs font-mono leading-relaxed"
                placeholder="Paste knowledge text here. It will be cleaned, split into 500-token chunks, and indexed into Qdrant..."
                value={textContent}
                onChange={(e) => setTextContent(e.target.value)}
                disabled={uploading}
              />
            </div>

            <div className="flex justify-end pt-2">
              <button
                type="submit"
                disabled={uploading || !textTitle.trim() || !textContent.trim()}
                className="primary-button text-xs !py-2.5 !px-6 font-bold"
              >
                {uploading ? "Indexing Text…" : "Save & Generate Vectors"}
              </button>
            </div>
          </form>
        </div>
      )}

      {/* INSPECT CHUNKS MODAL */}
      {selectedMemoryForChunks && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-950/80 p-4 backdrop-blur-sm">
          <div className="glass relative flex max-h-[85vh] w-full max-w-3xl flex-col rounded-2xl border border-slate-700 bg-slate-900/95 shadow-2xl">
            <div className="flex items-center justify-between border-b border-slate-800 px-6 py-4">
              <div className="flex items-center gap-2.5 min-w-0">
                <Database className="h-5 w-5 text-cyan-400 shrink-0" />
                <div>
                  <h3 className="text-sm font-bold text-white truncate max-w-md">
                    Chunks for: {selectedMemoryForChunks.title}
                  </h3>
                  <p className="text-[11px] text-slate-500">
                    Vectorized into Qdrant with 384 dimensions
                  </p>
                </div>
              </div>
              <button
                type="button"
                onClick={() => setSelectedMemoryForChunks(null)}
                className="rounded-lg p-1.5 text-slate-400 hover:bg-slate-800 hover:text-white"
              >
                <X className="h-5 w-5" />
              </button>
            </div>

            <div className="flex-1 overflow-y-auto p-6 space-y-3">
              {chunksLoading ? (
                <div className="py-12 flex justify-center">
                  <Loader2 className="h-6 w-6 text-cyan-400 animate-spin" />
                </div>
              ) : chunks.length === 0 ? (
                <p className="text-center text-xs text-slate-400 py-8">
                  No individual chunks found. Document may still be processing.
                </p>
              ) : (
                chunks.map((chk, i) => (
                  <div
                    key={chk.id || i}
                    className="rounded-xl border border-slate-800/90 bg-slate-950/70 p-4 text-xs font-mono space-y-2"
                  >
                    <div className="flex items-center justify-between text-[11px] text-slate-400 border-b border-slate-800/80 pb-1.5">
                      <span className="font-bold text-cyan-400">
                        Chunk #{chk.chunk_index + 1}
                      </span>
                      <span className="text-slate-500">
                        Vector ID: {chk.vector_id ? chk.vector_id.substring(0, 16) : chk.id.substring(0, 16)}…
                      </span>
                    </div>
                    <p className="text-slate-300 leading-relaxed whitespace-pre-wrap">
                      {chk.content}
                    </p>
                  </div>
                ))
              )}
            </div>

            <div className="border-t border-slate-800 px-6 py-3 text-right">
              <button
                type="button"
                onClick={() => setSelectedMemoryForChunks(null)}
                className="secondary-button text-xs !py-1.5 !px-4"
              >
                Close
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
