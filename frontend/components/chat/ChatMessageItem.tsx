"use client";

import React, { useState } from "react";
import { ConversationMessage, MessageFeedbackValue } from "@/types/chat";
import { SourceCitationsModal } from "./SourceCitationsModal";

interface ChatMessageItemProps {
  message: ConversationMessage;
  onFeedback?: (messageId: string, value: MessageFeedbackValue, comment?: string) => void;
  onRegenerate?: (messageId: string) => void;
  onRetry?: (message: ConversationMessage) => void;
  isRegenerating?: boolean;
}

export function ChatMessageItem({
  message,
  onFeedback,
  onRegenerate,
  onRetry,
  isRegenerating = false,
}: ChatMessageItemProps) {
  const [copied, setCopied] = useState(false);
  const [showCitations, setShowCitations] = useState(false);
  const [feedbackComment, setFeedbackComment] = useState("");
  const [showCommentInput, setShowCommentInput] = useState<MessageFeedbackValue | null>(null);

  const isUser = message.role === "user";
  const isReplaced = message.error_code === "REPLACED";
  const isStreamingMsg = message.isStreaming || message.status === "streaming" || message.status === "pending";
  const isErrorMsg = message.status === "error" || (message.error_code && message.error_code !== "REPLACED");
  const isCancelledMsg = message.status === "cancelled";

  const handleCopy = async () => {
    try {
      await navigator.clipboard.writeText(message.content);
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    } catch (err) {
      console.error("Failed to copy text", err);
    }
  };

  const handleFeedbackClick = (val: MessageFeedbackValue) => {
    if (message.feedback?.value === val && !showCommentInput) {
      return;
    }
    if (onFeedback) {
      onFeedback(message.id, val);
      setShowCommentInput(val);
    }
  };

  const submitComment = (val: MessageFeedbackValue) => {
    if (onFeedback) {
      onFeedback(message.id, val, feedbackComment.trim() || undefined);
      setShowCommentInput(null);
    }
  };

  return (
    <div
      className={`group flex flex-col gap-2 py-4 transition ${
        isReplaced ? "opacity-50 grayscale" : ""
      } ${isUser ? "items-end" : "items-start"}`}
    >
      <div className="flex items-center gap-2 px-1">
        {isStreamingMsg ? (
          <span className="text-xs font-semibold uppercase tracking-wider text-cyan-400 flex items-center gap-1.5">
            <span className="inline-block h-2 w-2 rounded-full bg-cyan-400 animate-ping" />
            AI Assistant (Generating...)
          </span>
        ) : (
          <span className="text-xs font-semibold uppercase tracking-wider text-slate-400">
            {isUser ? "You" : "AI Assistant"}
          </span>
        )}
        {isReplaced && (
          <span className="rounded bg-slate-800 px-1.5 py-0.5 text-[10px] font-medium text-slate-400">
            Replaced
          </span>
        )}
        {isCancelledMsg && (
          <span className="rounded bg-amber-500/20 border border-amber-500/30 px-1.5 py-0.5 text-[10px] font-medium text-amber-300">
            Cancelled
          </span>
        )}
        {isErrorMsg && (
          <span className="rounded bg-red-500/20 border border-red-500/30 px-1.5 py-0.5 text-[10px] font-medium text-red-300">
            Error
          </span>
        )}
        {!isUser && message.model && !isStreamingMsg && (
          <span className="text-[10px] text-slate-500">{message.model}</span>
        )}
      </div>

      <div
        className={`max-w-3xl rounded-2xl p-5 text-sm leading-relaxed shadow-md ${
          isUser
            ? "bg-gradient-to-br from-cyan-600/30 to-indigo-600/30 border border-cyan-500/30 text-slate-100 rounded-tr-none"
            : isErrorMsg
              ? "glass border border-red-500/40 bg-red-950/20 text-red-200 rounded-tl-none"
              : isCancelledMsg
                ? "glass border border-amber-500/40 bg-amber-950/20 text-slate-200 rounded-tl-none"
                : isStreamingMsg
                  ? "glass border border-cyan-500/40 bg-slate-900/90 text-slate-100 rounded-tl-none shadow-lg"
                  : "glass border border-slate-700/80 bg-slate-900/80 text-slate-200 rounded-tl-none"
        }`}
      >
        <div className="whitespace-pre-wrap break-words font-sans">
          {isStreamingMsg ? (
            <>
              {message.content || (
                <span className="text-slate-500 italic">Synthesizing grounded answer...</span>
              )}
              <span className="inline-block w-2 h-4 ml-1 bg-cyan-400 animate-pulse align-middle" />
            </>
          ) : (
            message.content
          )}
        </div>

        {/* Retry Button for Error/Cancelled */}
        {!isUser && (isErrorMsg || isCancelledMsg) && onRetry && (
          <div className="mt-4 flex items-center justify-start border-t border-slate-800/80 pt-3">
            <button
              type="button"
              onClick={() => onRetry(message)}
              className="inline-flex items-center gap-1.5 rounded-lg border border-red-500/40 bg-red-500/10 px-3 py-1.5 text-xs font-medium text-red-300 hover:bg-red-500/20 transition"
            >
              <svg className="h-3.5 w-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15" />
              </svg>
              <span>Retry</span>
            </button>
          </div>
        )}

        {/* Assistant Bottom Toolbar */}
        {!isUser && !isReplaced && !message.isTemporary && !isErrorMsg && !isCancelledMsg && !isStreamingMsg && (
          <div className="mt-4 flex flex-wrap items-center justify-between gap-3 border-t border-slate-800/80 pt-3 text-xs text-slate-400">
            <div className="flex items-center gap-2">
              {message.source_count > 0 ? (
                <button
                  type="button"
                  onClick={() => setShowCitations(true)}
                  className="inline-flex items-center gap-1.5 rounded-full border border-cyan-500/30 bg-cyan-500/10 px-2.5 py-1 text-[11px] font-medium text-cyan-300 hover:bg-cyan-500/20"
                >
                  <svg className="h-3.5 w-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
                  </svg>
                  <span>{message.source_count} Grounded Citations</span>
                </button>
              ) : (
                <span className="inline-flex items-center gap-1 rounded-full border border-slate-800 bg-slate-900/60 px-2.5 py-1 text-[11px] text-slate-500">
                  No Context Used
                </span>
              )}

              {message.generation_time_ms > 0 && (
                <span className="text-[11px] text-slate-500">
                  ⚡ {Math.round(message.generation_time_ms)} ms
                </span>
              )}
            </div>

            <div className="flex items-center gap-2">
              <button
                type="button"
                onClick={handleCopy}
                title="Copy to clipboard"
                className="rounded p-1 text-slate-400 hover:bg-slate-800 hover:text-slate-200 transition"
              >
                {copied ? (
                  <span className="text-emerald-400 font-medium text-[11px] flex items-center gap-1">
                    ✓ Copied
                  </span>
                ) : (
                  <svg className="h-4 w-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M8 16H6a2 2 0 01-2-2V6a2 2 0 012-2h8a2 2 0 012 2v2m-6 12h8a2 2 0 002-2v-8a2 2 0 00-2-2h-8a2 2 0 00-2 2v8a2 2 0 002 2z" />
                  </svg>
                )}
              </button>

              {onRegenerate && (
                <button
                  type="button"
                  onClick={() => onRegenerate(message.id)}
                  disabled={isRegenerating || isStreamingMsg}
                  title="Regenerate response"
                  className="rounded p-1 text-slate-400 hover:bg-slate-800 hover:text-slate-200 transition disabled:opacity-50"
                >
                  <svg className={`h-4 w-4 ${isRegenerating ? "animate-spin" : ""}`} fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15" />
                  </svg>
                </button>
              )}

              <div className="flex items-center gap-1 border-l border-slate-800 pl-2">
                <button
                  type="button"
                  onClick={() => handleFeedbackClick("helpful")}
                  title="Helpful"
                  className={`rounded p-1 transition ${
                    message.feedback?.value === "helpful"
                      ? "text-emerald-400 bg-emerald-500/10"
                      : "text-slate-500 hover:bg-slate-800 hover:text-slate-300"
                  }`}
                >
                  👍
                </button>
                <button
                  type="button"
                  onClick={() => handleFeedbackClick("not_helpful")}
                  title="Not helpful"
                  className={`rounded p-1 transition ${
                    message.feedback?.value === "not_helpful"
                      ? "text-red-400 bg-red-500/10"
                      : "text-slate-500 hover:bg-slate-800 hover:text-slate-300"
                  }`}
                >
                  👎
                </button>
              </div>
            </div>
          </div>
        )}

        {showCommentInput && (
          <div className="mt-3 flex items-center gap-2 border-t border-slate-800 pt-3">
            <input
              type="text"
              placeholder="Optional feedback comment..."
              value={feedbackComment}
              onChange={(e) => setFeedbackComment(e.target.value)}
              className="field !py-1 !text-xs flex-1"
            />
            <button
              type="button"
              onClick={() => submitComment(showCommentInput)}
              className="primary-button !py-1 !px-3 !text-xs"
            >
              Save
            </button>
          </div>
        )}
      </div>

      <SourceCitationsModal
        isOpen={showCitations}
        onClose={() => setShowCitations(false)}
        sources={message.sources || []}
      />
    </div>
  );
}
