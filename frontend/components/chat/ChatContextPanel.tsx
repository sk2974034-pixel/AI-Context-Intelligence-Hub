"use client";

import React, { useState, useEffect, useRef } from "react";
import {
  ConversationMessage,
  ConversationMessageSource,
} from "@/types/chat";
import {
  getMemories,
  uploadDocument,
  searchSemantic,
  Memory,
  SearchMemoryResult,
} from "@/lib/api";
import {
  BookOpen,
  FileText,
  Search,
  Sparkles,
  UploadCloud,
  ChevronRight,
  Database,
  Layers,
  X,
  CheckCircle2,
  AlertCircle,
  Loader2,
  ExternalLink,
} from "lucide-react";

interface ChatContextPanelProps {
  workspaceId: string;
  isOpen: boolean;
  onClose: () => void;
  activeMessage?: ConversationMessage | null;
  streamingSources?: ConversationMessageSource[];
  isStreaming?: boolean;
}

export function ChatContextPanel({
  workspaceId,
  isOpen,
  onClose,
  activeMessage,
  streamingSources = [],
  isStreaming = false,
}: ChatContextPanelProps) {
  const [activeTab, setActiveTab] = useState<"sources" | "documents" | "search">("sources");
  
  // Documents state
  const [documents, setDocuments] = useState<Memory[]>([]);
  const [docsLoading, setDocsLoading] = useState(false);
  const [uploading, setUploading] = useState(false);
  const [uploadSuccess, setUploadSuccess] = useState("");
  const [uploadError, setUploadError] = useState("");
  const fileInputRef = useRef<HTMLInputElement>(null);

  // Semantic search state
  const [searchQuery, setSearchQuery] = useState("");
  const [searchResults, setSearchResults] = useState<SearchMemoryResult[]>([]);
  const [searching, setSearching] = useState(false);
  const [similarityThreshold, setSimilarityThreshold] = useState(0.20);

  // Load documents when tab becomes active or workspace changes
  useEffect(() => {
    if (!isOpen || !workspaceId) return;
    
    async function loadDocs() {
      setDocsLoading(true);
      try {
        const res = await getMemories(workspaceId, 1, 50);
        setDocuments(res.items || []);
      } catch (err) {
        console.error("Failed to load workspace documents", err);
      } finally {
        setDocsLoading(false);
      }
    }

    loadDocs();
  }, [workspaceId, isOpen, activeTab]);

  const handleFileUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;

    setUploading(true);
    setUploadError("");
    setUploadSuccess("");

    try {
      const res = await uploadDocument(workspaceId, file);
      setUploadSuccess(`"${file.name}" uploaded and indexed into Qdrant (${res.chunks_created} chunks).`);
      const docsRes = await getMemories(workspaceId, 1, 50);
      setDocuments(docsRes.items || []);
    } catch (err) {
      setUploadError(err instanceof Error ? err.message : "Failed to upload document");
    } finally {
      setUploading(false);
      if (fileInputRef.current) fileInputRef.current.value = "";
    }
  };

  const handleSemanticSearch = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!searchQuery.trim()) return;

    setSearching(true);
    try {
      const results = await searchSemantic(workspaceId, {
        query: searchQuery.trim(),
        similarity_threshold: similarityThreshold,
        limit: 5,
      });
      setSearchResults(results);
    } catch (err) {
      console.error("Semantic search failed", err);
    } finally {
      setSearching(false);
    }
  };

  // Determine which sources to display (streaming sources or active message sources)
  const displaySources: ConversationMessageSource[] =
    isStreaming && streamingSources.length > 0
      ? streamingSources
      : activeMessage?.sources && activeMessage.sources.length > 0
      ? activeMessage.sources
      : [];

  if (!isOpen) return null;

  return (
    <aside className="w-80 sm:w-96 border-l border-slate-800/80 bg-slate-950/95 flex flex-col h-full shrink-0 z-20 backdrop-blur-xl transition-all">
      {/* Panel Header */}
      <div className="flex items-center justify-between px-4 py-3.5 border-b border-slate-800/80">
        <div className="flex items-center gap-2">
          <Database className="h-4 w-4 text-cyan-400" />
          <h3 className="text-xs font-bold uppercase tracking-wider text-slate-200">
            Context & Knowledge
          </h3>
        </div>
        <button
          onClick={onClose}
          className="p-1 rounded-lg text-slate-400 hover:text-white hover:bg-slate-800/60 transition-colors"
          title="Close panel"
        >
          <X className="h-4 w-4" />
        </button>
      </div>

      {/* Panel Navigation Tabs */}
      <div className="flex border-b border-slate-800/80 bg-slate-900/40 p-1 gap-1 text-[11px] font-medium">
        <button
          onClick={() => setActiveTab("sources")}
          className={`flex-1 py-1.5 px-2 rounded-lg transition-colors flex items-center justify-center gap-1.5 ${
            activeTab === "sources"
              ? "bg-cyan-500/10 text-cyan-300 border border-cyan-500/20 font-semibold"
              : "text-slate-400 hover:text-slate-200"
          }`}
        >
          <Sparkles className="h-3 w-3" />
          <span>Cited Sources</span>
          {displaySources.length > 0 && (
            <span className="ml-0.5 rounded-full bg-cyan-500/20 px-1.5 py-0.2 text-[9px] text-cyan-300 font-bold">
              {displaySources.length}
            </span>
          )}
        </button>

        <button
          onClick={() => setActiveTab("documents")}
          className={`flex-1 py-1.5 px-2 rounded-lg transition-colors flex items-center justify-center gap-1.5 ${
            activeTab === "documents"
              ? "bg-cyan-500/10 text-cyan-300 border border-cyan-500/20 font-semibold"
              : "text-slate-400 hover:text-slate-200"
          }`}
        >
          <BookOpen className="h-3 w-3" />
          <span>Knowledge</span>
        </button>

        <button
          onClick={() => setActiveTab("search")}
          className={`flex-1 py-1.5 px-2 rounded-lg transition-colors flex items-center justify-center gap-1.5 ${
            activeTab === "search"
              ? "bg-cyan-500/10 text-cyan-300 border border-cyan-500/20 font-semibold"
              : "text-slate-400 hover:text-slate-200"
          }`}
        >
          <Search className="h-3 w-3" />
          <span>Vector Search</span>
        </button>
      </div>

      {/* Tab 1: CITED SOURCES */}
      {activeTab === "sources" && (
        <div className="flex-1 overflow-y-auto p-4 space-y-3">
          {displaySources.length === 0 ? (
            <div className="py-12 text-center text-slate-500">
              <Sparkles className="h-8 w-8 mx-auto mb-2 opacity-30 text-cyan-400" />
              <p className="text-xs font-medium text-slate-400">No context cited yet</p>
              <p className="text-[11px] text-slate-500 mt-1 max-w-[220px] mx-auto">
                Ask a question about your documents to see grounded semantic citations from Qdrant.
              </p>
            </div>
          ) : (
            <div className="space-y-3">
              <div className="flex items-center justify-between text-[11px] text-slate-400 pb-1 border-b border-slate-800">
                <span>Retrieved Context ({displaySources.length} chunks)</span>
                <span className="text-cyan-400 font-semibold">Qdrant Vector DB</span>
              </div>

              {displaySources.map((source, index) => {
                const rawScore = source.similarity ?? source.score;
                const simScore =
                  rawScore !== undefined && rawScore !== null
                    ? Math.round(rawScore > 1 ? rawScore : rawScore * 100)
                    : null;
                const docTitle = source.document_name || source.title || "Document Passage";
                const snippet = source.content_snippet || source.content || "";

                return (
                  <div
                    key={index}
                    className="rounded-xl border border-slate-800/90 bg-slate-900/60 p-3 text-xs transition-colors hover:border-slate-700"
                  >
                    <div className="flex items-start justify-between gap-2">
                      <div className="flex items-center gap-1.5 font-semibold text-slate-200 truncate">
                        <FileText className="h-3.5 w-3.5 text-cyan-400 shrink-0" />
                        <span className="truncate">{docTitle}</span>
                      </div>
                      {simScore !== null && (
                        <span className="shrink-0 rounded-md bg-cyan-500/10 border border-cyan-500/20 px-1.5 py-0.5 text-[10px] font-bold text-cyan-300">
                          {simScore}% match
                        </span>
                      )}
                    </div>

                    {snippet && (
                      <p className="mt-2 text-[11px] text-slate-300 leading-relaxed bg-slate-950/60 p-2.5 rounded-lg border border-slate-800/60 whitespace-pre-wrap font-mono">
                        {snippet}
                      </p>
                    )}

                    <div className="mt-2 flex items-center justify-between text-[10px] text-slate-500">
                      <span>Chunk {source.chunk_index !== undefined ? `#${source.chunk_index}` : ""}</span>
                      {source.chunk_id && (
                        <span className="font-mono text-[9px] truncate max-w-[120px]">
                          ID: {source.chunk_id.slice(0, 8)}…
                        </span>
                      )}
                    </div>
                  </div>
                );
              })}
            </div>
          )}
        </div>
      )}

      {/* Tab 2: WORKSPACE DOCUMENTS */}
      {activeTab === "documents" && (
        <div className="flex-1 overflow-y-auto p-4 space-y-4 flex flex-col">
          {/* Quick Upload Drop Area */}
          <div className="rounded-xl border border-dashed border-slate-700/80 bg-slate-900/30 p-3 text-center">
            <input
              ref={fileInputRef}
              type="file"
              onChange={handleFileUpload}
              accept=".txt,.pdf,.md,.csv,.docx"
              className="hidden"
            />
            <button
              type="button"
              disabled={uploading}
              onClick={() => fileInputRef.current?.click()}
              className="w-full flex flex-col items-center justify-center gap-1.5 py-2 text-slate-300 hover:text-white transition group cursor-pointer"
            >
              {uploading ? (
                <>
                  <Loader2 className="h-5 w-5 text-cyan-400 animate-spin" />
                  <span className="text-[11px] font-medium text-cyan-300">
                    Chunking & Generating Embeddings…
                  </span>
                </>
              ) : (
                <>
                  <UploadCloud className="h-5 w-5 text-slate-400 group-hover:text-cyan-400 transition-colors" />
                  <span className="text-xs font-semibold text-slate-200">
                    + Upload New Document
                  </span>
                  <span className="text-[10px] text-slate-500">
                    PDF, TXT, MD, CSV, DOCX (up to 10MB)
                  </span>
                </>
              )}
            </button>
          </div>

          {/* Feedback Messages */}
          {uploadSuccess && (
            <div className="p-2.5 rounded-lg bg-emerald-500/10 border border-emerald-500/20 text-emerald-300 text-[11px] flex gap-2 items-center">
              <CheckCircle2 className="h-4 w-4 shrink-0 text-emerald-400" />
              <span>{uploadSuccess}</span>
            </div>
          )}
          {uploadError && (
            <div className="p-2.5 rounded-lg bg-red-500/10 border border-red-500/20 text-red-300 text-[11px] flex gap-2 items-center">
              <AlertCircle className="h-4 w-4 shrink-0 text-red-400" />
              <span>{uploadError}</span>
            </div>
          )}

          {/* Document List */}
          <div className="space-y-2 flex-1">
            <div className="flex items-center justify-between text-[11px] font-semibold text-slate-400 pb-1">
              <span>Indexed Documents</span>
              <span>{documents.length}</span>
            </div>

            {docsLoading ? (
              <div className="py-8 flex justify-center">
                <Loader2 className="h-5 w-5 text-cyan-400 animate-spin" />
              </div>
            ) : documents.length === 0 ? (
              <div className="py-8 text-center text-slate-500 text-xs">
                No documents uploaded yet.
              </div>
            ) : (
              documents.map((doc) => (
                <div
                  key={doc.id}
                  className="rounded-lg border border-slate-800 bg-slate-900/50 p-2.5 text-xs transition-colors hover:border-slate-700"
                >
                  <div className="flex items-start justify-between gap-2">
                    <div className="flex items-center gap-1.5 font-medium text-slate-200 truncate">
                      <FileText className="h-3.5 w-3.5 text-cyan-400 shrink-0" />
                      <span className="truncate">{doc.title}</span>
                    </div>
                    <span
                      className={`shrink-0 rounded-full px-1.5 py-0.2 text-[9px] font-bold border capitalize ${
                        doc.embedding_status === "completed"
                          ? "border-emerald-500/30 bg-emerald-500/10 text-emerald-300"
                          : doc.embedding_status === "failed"
                          ? "border-red-500/30 bg-red-500/10 text-red-300"
                          : "border-amber-500/30 bg-amber-500/10 text-amber-300"
                      }`}
                    >
                      {doc.embedding_status === "completed" ? "Ready" : doc.embedding_status}
                    </span>
                  </div>
                  <div className="mt-1 flex items-center justify-between text-[10px] text-slate-500">
                    <span>Source: {doc.source}</span>
                    <span>{new Date(doc.created_at).toLocaleDateString()}</span>
                  </div>
                </div>
              ))
            )}
          </div>
        </div>
      )}

      {/* Tab 3: VECTOR SEARCH TESTER */}
      {activeTab === "search" && (
        <div className="flex-1 overflow-y-auto p-4 space-y-4">
          <form onSubmit={handleSemanticSearch} className="space-y-3">
            <div>
              <label className="block text-[11px] font-semibold text-slate-300 mb-1">
                Query Semantic Index
              </label>
              <div className="relative">
                <input
                  type="text"
                  value={searchQuery}
                  onChange={(e) => setSearchQuery(e.target.value)}
                  placeholder="e.g. vector database architecture..."
                  className="w-full rounded-lg border border-slate-700 bg-slate-900 py-1.5 pl-3 pr-8 text-xs text-slate-100 placeholder-slate-500 focus:border-cyan-500 focus:outline-none"
                />
                <button
                  type="submit"
                  disabled={searching || !searchQuery.trim()}
                  className="absolute right-1.5 top-1.5 text-slate-400 hover:text-cyan-300 disabled:opacity-30"
                >
                  {searching ? (
                    <Loader2 className="h-4 w-4 animate-spin text-cyan-400" />
                  ) : (
                    <Search className="h-4 w-4" />
                  )}
                </button>
              </div>
            </div>

            <div>
              <div className="flex justify-between text-[10px] text-slate-400">
                <span>Threshold:</span>
                <span className="text-cyan-400 font-bold">{similarityThreshold.toFixed(2)}</span>
              </div>
              <input
                type="range"
                min="0"
                max="0.80"
                step="0.05"
                value={similarityThreshold}
                onChange={(e) => setSimilarityThreshold(Number(e.target.value))}
                className="w-full accent-cyan-400 cursor-pointer"
              />
            </div>
          </form>

          {/* Search Results */}
          <div className="space-y-2">
            <div className="text-[11px] font-semibold text-slate-400 pb-1 border-b border-slate-800">
              Search Matches ({searchResults.length})
            </div>

            {searchResults.length === 0 ? (
              <div className="py-6 text-center text-slate-500 text-xs">
                {searchQuery ? "No matches found above threshold." : "Enter a search query."}
              </div>
            ) : (
              searchResults.map((result) => (
                <div
                  key={result.memory_id}
                  className="rounded-lg border border-slate-800 bg-slate-900/50 p-2.5 text-xs space-y-2"
                >
                  <div className="flex items-center justify-between">
                    <span className="font-semibold text-slate-200 truncate">{result.title}</span>
                    <span className="rounded bg-cyan-500/10 border border-cyan-500/20 px-1.5 py-0.5 text-[10px] font-bold text-cyan-300">
                      {Math.round(result.best_score * 100)}% match
                    </span>
                  </div>

                  {result.matched_chunks?.map((chunk, cIdx) => (
                    <p
                      key={cIdx}
                      className="text-[11px] text-slate-300 bg-slate-950/60 p-2 rounded border border-slate-800/60 line-clamp-3 font-mono"
                    >
                      {chunk.content}
                    </p>
                  ))}
                </div>
              ))
            )}
          </div>
        </div>
      )}
    </aside>
  );
}
