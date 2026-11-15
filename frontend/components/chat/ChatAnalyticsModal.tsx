"use client";

import React, { useEffect, useState } from "react";
import { getChatAnalytics } from "@/services/chat-api";
import { ChatAnalytics } from "@/types/chat";

interface ChatAnalyticsModalProps {
  isOpen: boolean;
  onClose: () => void;
  workspaceId: string;
}

export function ChatAnalyticsModal({
  isOpen,
  onClose,
  workspaceId,
}: ChatAnalyticsModalProps) {
  const [analytics, setAnalytics] = useState<ChatAnalytics | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!isOpen || !workspaceId) return;
     
    setLoading(true);
    setError(null);
    getChatAnalytics(workspaceId)
      .then(setAnalytics)
      .catch((err) =>
        setError(err instanceof Error ? err.message : "Failed to load analytics"),
      )
      .finally(() => setLoading(false));
  }, [isOpen, workspaceId]);

  if (!isOpen) return null;

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-950/80 p-4 backdrop-blur-sm">
      <div className="glass relative flex max-h-[85vh] w-full max-w-3xl flex-col rounded-2xl border border-slate-700/80 bg-slate-900/90 shadow-2xl">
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
                d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z"
              />
            </svg>
            <h3 className="text-lg font-semibold text-slate-100">
              Workspace Chat Analytics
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

        <div className="flex-1 overflow-y-auto p-6">
          {loading && (
            <div className="flex h-48 items-center justify-center text-slate-400">
              Loading workspace metrics…
            </div>
          )}

          {error && (
            <div className="rounded-xl bg-red-500/10 border border-red-500/20 p-4 text-sm text-red-300">
              {error}
            </div>
          )}

          {!loading && analytics && (
            <div className="space-y-6">
              {/* Stat Grid */}
              <div className="grid grid-cols-2 gap-4 sm:grid-cols-4">
                <div className="rounded-xl border border-slate-800 bg-slate-950/50 p-4 text-center">
                  <p className="text-xs text-slate-400">Conversations</p>
                  <p className="mt-1 text-2xl font-bold text-slate-100">
                    {analytics.conversation_count}
                  </p>
                </div>
                <div className="rounded-xl border border-slate-800 bg-slate-950/50 p-4 text-center">
                  <p className="text-xs text-slate-400">Total Messages</p>
                  <p className="mt-1 text-2xl font-bold text-slate-100">
                    {analytics.message_count}
                  </p>
                  <p className="mt-0.5 text-[10px] text-slate-500">
                    {analytics.user_message_count} user / {analytics.assistant_message_count} AI
                  </p>
                </div>
                <div className="rounded-xl border border-slate-800 bg-slate-950/50 p-4 text-center">
                  <p className="text-xs text-slate-400">Avg Generation Time</p>
                  <p className="mt-1 text-2xl font-bold text-cyan-400">
                    {Math.round(analytics.average_generation_time_ms)} ms
                  </p>
                </div>
                <div className="rounded-xl border border-slate-800 bg-slate-950/50 p-4 text-center">
                  <p className="text-xs text-slate-400">Context Grounding Rate</p>
                  <p className="mt-1 text-2xl font-bold text-emerald-400">
                    {Math.round(analytics.context_used_rate * 100)}%
                  </p>
                </div>
              </div>

              {/* Feedback Summary */}
              <div className="rounded-xl border border-slate-800 bg-slate-950/50 p-4">
                <h4 className="text-sm font-semibold text-slate-200">Quality & Feedback</h4>
                <div className="mt-3 flex items-center gap-6 text-xs">
                  <div className="flex items-center gap-2">
                    <span className="flex h-2 w-2 rounded-full bg-emerald-400" />
                    <span className="text-slate-300">Helpful ratings:</span>
                    <span className="font-bold text-emerald-400">{analytics.helpful_feedback_count}</span>
                  </div>
                  <div className="flex items-center gap-2">
                    <span className="flex h-2 w-2 rounded-full bg-red-400" />
                    <span className="text-slate-300">Not Helpful ratings:</span>
                    <span className="font-bold text-red-400">{analytics.not_helpful_feedback_count}</span>
                  </div>
                  <div className="flex items-center gap-2">
                    <span className="text-slate-400">Avg citations per answer:</span>
                    <span className="font-bold text-slate-200">{analytics.average_source_count.toFixed(1)}</span>
                  </div>
                </div>
              </div>

              {/* Top Documents */}
              <div>
                <h4 className="text-sm font-semibold text-slate-200 mb-3">
                  Top Cited Knowledge Base Documents
                </h4>
                {analytics.top_documents && analytics.top_documents.length > 0 ? (
                  <div className="space-y-2">
                    {analytics.top_documents.map((doc, idx) => (
                      <div
                        key={doc.memory_id || idx}
                        className="flex items-center justify-between rounded-xl border border-slate-800/80 bg-slate-950/30 px-4 py-3 text-sm"
                      >
                        <div className="flex items-center gap-3 min-w-0">
                          <span className="flex h-6 w-6 shrink-0 items-center justify-center rounded-full bg-slate-800 text-xs font-semibold text-slate-300">
                            {idx + 1}
                          </span>
                          <span className="truncate font-medium text-slate-200">
                            {doc.title || "Untitled Document"}
                          </span>
                        </div>
                        <span className="shrink-0 rounded-full bg-cyan-500/10 border border-cyan-500/20 px-3 py-1 text-xs font-semibold text-cyan-300">
                          {doc.citation_count} {doc.citation_count === 1 ? "citation" : "citations"}
                        </span>
                      </div>
                    ))}
                  </div>
                ) : (
                  <p className="text-xs text-slate-500 italic">
                    No document citation data recorded yet for this workspace.
                  </p>
                )}
              </div>
            </div>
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
