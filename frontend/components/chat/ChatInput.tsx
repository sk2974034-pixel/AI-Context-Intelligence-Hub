"use client";

import React, { KeyboardEvent, useEffect, useRef, useState } from "react";
import { Sliders, Send, Square, Database, Sparkles } from "lucide-react";

interface ChatInputProps {
  onSendMessage: (messageText: string, topK: number, scoreThreshold: number) => void;
  onCancelStream?: () => void;
  onToggleContextPanel?: () => void;
  isContextPanelOpen?: boolean;
  isStreaming: boolean;
  disabled?: boolean;
}

export function ChatInput({
  onSendMessage,
  onCancelStream,
  onToggleContextPanel,
  isContextPanelOpen = false,
  isStreaming,
  disabled = false,
}: ChatInputProps) {
  const [message, setMessage] = useState("");
  const [topK, setTopK] = useState<number>(5);
  const [scoreThreshold, setScoreThreshold] = useState<number>(0.20);
  const [showSettings, setShowSettings] = useState(false);

  const textareaRef = useRef<HTMLTextAreaElement | null>(null);

  // Auto-resize textarea height
  useEffect(() => {
    if (textareaRef.current) {
      textareaRef.current.style.height = "auto";
      const nextHeight = Math.min(textareaRef.current.scrollHeight, 180);
      textareaRef.current.style.height = `${nextHeight}px`;
    }
  }, [message]);

  const handleSend = () => {
    const trimmed = message.trim();
    if (!trimmed || isStreaming) return;
    onSendMessage(trimmed, topK, scoreThreshold);
    setMessage("");
    if (textareaRef.current) {
      textareaRef.current.style.height = "auto";
    }
  };

  const handleKeyDown = (e: KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  return (
    <div className="border-t border-slate-800/80 bg-slate-950/80 p-3 sm:p-5 backdrop-blur-xl">
      <div className="mx-auto max-w-4xl space-y-2.5">
        {/* Grounding Settings Popover */}
        {showSettings && (
          <div className="animate-in fade-in slide-in-from-bottom-2 duration-150 rounded-2xl border border-slate-700/80 bg-slate-900/95 p-4 text-xs shadow-2xl backdrop-blur-xl">
            <div className="flex items-center justify-between border-b border-slate-800 pb-2.5">
              <div className="flex items-center gap-1.5 font-semibold text-slate-200">
                <Sparkles className="h-3.5 w-3.5 text-cyan-400" />
                <span>RAG Retrieval & Grounding Controls</span>
              </div>
              <button
                type="button"
                onClick={() => setShowSettings(false)}
                className="text-slate-400 hover:text-white p-1 rounded-md"
              >
                ✕
              </button>
            </div>

            <div className="mt-4 grid gap-6 sm:grid-cols-2">
              <div>
                <div className="flex justify-between font-medium text-slate-300">
                  <span>Top K Document Chunks:</span>
                  <span className="text-cyan-400 font-bold">{topK}</span>
                </div>
                <input
                  type="range"
                  min="1"
                  max="15"
                  value={topK}
                  onChange={(e) => setTopK(Number(e.target.value))}
                  className="mt-2 w-full accent-cyan-400 cursor-pointer"
                />
                <p className="mt-1 text-[11px] text-slate-500">
                  Maximum number of most relevant chunks retrieved from Qdrant.
                </p>
              </div>

              <div>
                <div className="flex justify-between font-medium text-slate-300">
                  <span>Similarity Score Threshold:</span>
                  <span className="text-cyan-400 font-bold">{scoreThreshold.toFixed(2)}</span>
                </div>
                <input
                  type="range"
                  min="0"
                  max="0.80"
                  step="0.05"
                  value={scoreThreshold}
                  onChange={(e) => setScoreThreshold(Number(e.target.value))}
                  className="mt-2 w-full accent-cyan-400 cursor-pointer"
                />
                <p className="mt-1 text-[11px] text-slate-500">
                  Minimum cosine similarity score required for context inclusion.
                </p>
              </div>
            </div>
          </div>
        )}

        {/* Text Input Composer */}
        <div className="relative flex items-end rounded-2xl border border-slate-700/80 bg-slate-900/90 p-2 shadow-2xl transition-all duration-150 focus-within:border-cyan-500/70 focus-within:ring-1 focus-within:ring-cyan-500/20">
          <textarea
            ref={textareaRef}
            rows={1}
            value={message}
            onChange={(e) => setMessage(e.target.value)}
            onKeyDown={handleKeyDown}
            disabled={isStreaming}
            placeholder={
              isStreaming
                ? "AI Assistant is generating an answer..."
                : "Ask anything about your workspace documents (Shift + Enter for new line)..."
            }
            className="w-full resize-none bg-transparent py-2 pl-3 pr-2 text-sm text-slate-100 placeholder-slate-500 focus:outline-none disabled:cursor-not-allowed disabled:opacity-60 max-h-[180px]"
          />

          <div className="flex items-center gap-1 pb-1 pr-1 shrink-0">
            {/* Context / Knowledge Panel Toggle Button */}
            {onToggleContextPanel && (
              <button
                type="button"
                onClick={onToggleContextPanel}
                title={isContextPanelOpen ? "Hide Context & Knowledge Panel" : "Show Context & Knowledge Panel"}
                className={`rounded-xl p-2 transition ${
                  isContextPanelOpen
                    ? "bg-cyan-500/20 text-cyan-300 border border-cyan-500/30"
                    : "text-slate-400 hover:bg-slate-800 hover:text-slate-200"
                }`}
              >
                <Database className="h-4 w-4" />
              </button>
            )}

            {/* Grounding Settings Toggle Button */}
            <button
              type="button"
              onClick={() => setShowSettings(!showSettings)}
              title="Grounded retrieval settings"
              className={`rounded-xl p-2 transition ${
                showSettings
                  ? "bg-cyan-500/20 text-cyan-300 border border-cyan-500/30"
                  : "text-slate-400 hover:bg-slate-800 hover:text-slate-200"
              }`}
            >
              <Sliders className="h-4 w-4" />
            </button>

            {/* Send / Stop Button */}
            {isStreaming ? (
              <button
                type="button"
                onClick={onCancelStream}
                className="inline-flex h-9 items-center justify-center gap-1.5 rounded-xl bg-red-500/20 border border-red-500/30 px-3 text-xs font-semibold text-red-300 hover:bg-red-500/30 transition cursor-pointer"
                title="Stop generating"
              >
                <Square className="h-3 w-3 fill-red-400 text-red-400" />
                <span>Stop</span>
              </button>
            ) : (
              <button
                type="button"
                onClick={handleSend}
                disabled={!message.trim() || disabled}
                className="inline-flex h-9 w-9 items-center justify-center rounded-xl bg-gradient-to-r from-cyan-500 to-indigo-500 text-slate-950 font-bold shadow-md shadow-cyan-500/20 transition hover:opacity-90 active:scale-95 disabled:cursor-not-allowed disabled:opacity-40 cursor-pointer"
                title="Send message (Enter)"
              >
                <Send className="h-4 w-4 translate-x-0.5 text-slate-950" />
              </button>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
