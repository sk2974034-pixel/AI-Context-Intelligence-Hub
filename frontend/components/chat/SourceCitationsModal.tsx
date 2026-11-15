"use client";

import React from "react";
import { ConversationMessageSource } from "@/types/chat";

interface SourceCitationsModalProps {
  isOpen: boolean;
  onClose: () => void;
  sources: ConversationMessageSource[];
}

export function SourceCitationsModal({
  isOpen,
  onClose,
  sources,
}: SourceCitationsModalProps) {
  if (!isOpen) return null;

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-950/80 p-4 backdrop-blur-sm">
      <div className="glass relative flex max-h-[85vh] w-full max-w-2xl flex-col rounded-2xl border border-slate-700/80 bg-slate-900/90 shadow-2xl">
        <div className="flex items-center justify-between border-b border-slate-800 px-6 py-4">
          <div className="flex items-center gap-2">
            <svg
              className="h-5 w-5 text-cyan-400"
              fill="none"
              stroke="currentColor"
              viewBox="0 0 24 24"
            >
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeWidth={2}
                d="M19 11H5m14 0a2 2 0 012 2v6a2 2 0 01-2 2H5a2 2 0 01-2-2v-6a2 2 0 012-2m14 0V9a2 2 0 00-2-2M5 11V9a2 2 0 012-2m0 0V5a2 2 0 012-2h6a2 2 0 012 2v2M7 7h10"
              />
            </svg>
            <h3 className="text-lg font-semibold text-slate-100">
              Grounded Knowledge Citations ({sources.length})
            </h3>
          </div>
          <button
            type="button"
            onClick={onClose}
            className="rounded-lg p-1 text-slate-400 hover:bg-slate-800 hover:text-slate-200"
          >
            <svg className="h-5 w-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
            </svg>
          </button>
        </div>

        <div className="flex-1 overflow-y-auto p-6 space-y-4">
          {sources.length === 0 ? (
            <p className="text-center text-sm text-slate-400 py-8">
              No specific source chunks were retrieved or cited for this response.
            </p>
          ) : (
            sources.map((source, idx) => {
              const rawScore = source.similarity ?? source.score;
              const scorePercent =
                rawScore !== undefined && rawScore !== null
                  ? Math.round(rawScore > 1 ? rawScore : rawScore * 100)
                  : null;
              const docTitle = source.document_name || source.title || "Document Passage";
              const snippet = source.content_snippet || source.content || "";

              return (
                <div
                  key={idx}
                  className="rounded-xl border border-slate-800 bg-slate-950/60 p-4 transition hover:border-slate-700"
                >
                  <div className="flex flex-wrap items-center justify-between gap-2 border-b border-slate-800/80 pb-2">
                    <div className="flex items-center gap-2 min-w-0">
                      <span className="flex h-6 w-6 shrink-0 items-center justify-center rounded-full bg-cyan-500/10 text-xs font-bold text-cyan-400">
                        {idx + 1}
                      </span>
                      <h4 className="truncate font-medium text-slate-200 text-sm">
                        {docTitle}
                      </h4>
                    </div>
                    {scorePercent !== null && (
                      <span className="rounded-full bg-emerald-500/10 border border-emerald-500/20 px-2.5 py-0.5 text-xs font-semibold text-emerald-400">
                        {scorePercent}% match score
                      </span>
                    )}
                  </div>

                  {snippet && (
                    <div className="mt-3 rounded-lg bg-slate-900/80 p-3 font-mono text-xs leading-relaxed text-slate-300">
                      &ldquo;{snippet}&rdquo;
                    </div>
                  )}

                  <div className="mt-2 flex items-center justify-between text-[11px] text-slate-500">
                    <span>{source.memory_id ? `ID: ${source.memory_id}` : ""}</span>
                    {source.chunk_id && <span>Chunk: {source.chunk_id}</span>}
                  </div>
                </div>
              );
            })
          )}
        </div>

        <div className="border-t border-slate-800 px-6 py-4 text-right">
          <button
            type="button"
            onClick={onClose}
            className="secondary-button text-xs"
          >
            Close
          </button>
        </div>
      </div>
    </div>
  );
}
