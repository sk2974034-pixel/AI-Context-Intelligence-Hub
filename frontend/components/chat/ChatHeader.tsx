"use client";

import React, { useEffect, useState } from "react";
import { getExportUrl } from "@/services/chat-api";
import { getAIHealth, AIHealthResponse } from "@/lib/api";
import { ChatAnalyticsModal } from "./ChatAnalyticsModal";
import {
  Cpu,
  BarChart,
  Download,
  Menu,
  Edit2,
  Check,
  Sparkles,
  Database,
} from "lucide-react";

interface ChatHeaderProps {
  workspaceId: string;
  workspaceName?: string;
  conversationId: string | null;
  conversationTitle: string;
  onRenameConversation: (id: string, newTitle: string) => void;
  onToggleMobileSidebar: () => void;
  onToggleContextPanel?: () => void;
  isContextPanelOpen?: boolean;
}

export function ChatHeader({
  workspaceId,
  workspaceName,
  conversationId,
  conversationTitle,
  onRenameConversation,
  onToggleMobileSidebar,
  onToggleContextPanel,
  isContextPanelOpen = false,
}: ChatHeaderProps) {
  const [isEditing, setIsEditing] = useState(false);
  const [editTitle, setEditTitle] = useState(conversationTitle);
  const [showExportMenu, setShowExportMenu] = useState(false);
  const [showAnalyticsModal, setShowAnalyticsModal] = useState(false);
  const [aiInfo, setAiInfo] = useState<AIHealthResponse | null>(null);

  useEffect(() => {
    getAIHealth()
      .then(setAiInfo)
      .catch(() => null);
  }, []);

  const startEdit = () => {
    if (!conversationId) return;
    setEditTitle(conversationTitle);
    setIsEditing(true);
  };

  const saveEdit = (e?: React.FormEvent) => {
    if (e) e.preventDefault();
    if (conversationId && editTitle.trim()) {
      onRenameConversation(conversationId, editTitle.trim());
    }
    setIsEditing(false);
  };

  const handleExport = (format: "markdown" | "json" | "txt") => {
    if (!workspaceId || !conversationId) return;
    const url = getExportUrl(workspaceId, conversationId, format);
    window.open(url, "_blank");
    setShowExportMenu(false);
  };

  const modelName = aiInfo?.model || "openai/gpt-oss-120b";
  const providerName = aiInfo?.provider ? aiInfo.provider.toUpperCase() : "GROQ";

  return (
    <header className="flex h-16 shrink-0 items-center justify-between border-b border-slate-800/80 bg-slate-950/80 px-4 sm:px-6 backdrop-blur-xl z-20">
      {/* Left: Mobile menu toggle & Conversation Title */}
      <div className="flex items-center gap-3 min-w-0">
        <button
          type="button"
          onClick={onToggleMobileSidebar}
          className="rounded-lg border border-slate-800 bg-slate-900 p-2 text-slate-300 hover:bg-slate-800 lg:hidden"
          title="Toggle conversation list"
        >
          <Menu className="h-4 w-4" />
        </button>

        <div className="flex flex-col min-w-0">
          {workspaceName && (
            <span className="text-[10px] font-bold uppercase tracking-wider text-slate-500 truncate">
              {workspaceName} / Grounded RAG
            </span>
          )}

          {isEditing ? (
            <form onSubmit={saveEdit} className="flex items-center gap-2 mt-0.5">
              <input
                type="text"
                value={editTitle}
                onChange={(e) => setEditTitle(e.target.value)}
                autoFocus
                onBlur={() => saveEdit()}
                className="field !py-0.5 !px-2 !text-xs font-semibold max-w-xs"
              />
              <button type="submit" className="text-emerald-400 font-bold text-xs p-1">
                <Check className="h-3.5 w-3.5" />
              </button>
            </form>
          ) : (
            <div
              className="flex items-center gap-2 min-w-0 group cursor-pointer"
              onClick={startEdit}
            >
              <h1 className="truncate text-sm sm:text-base font-bold text-slate-100">
                {conversationTitle || "New Conversation"}
              </h1>
              {conversationId && (
                <Edit2 className="h-3 w-3 text-slate-500 opacity-0 group-hover:opacity-100 transition-opacity" />
              )}
            </div>
          )}
        </div>
      </div>

      {/* Right: AI Model Indicator & Actions */}
      <div className="flex items-center gap-2 sm:gap-3">
        {/* AI Model Pill */}
        <div className="hidden sm:flex items-center gap-2 px-2.5 py-1 rounded-full bg-slate-900 border border-slate-800 text-[11px]">
          <span className="flex h-2 w-2 rounded-full bg-emerald-400 animate-pulse" />
          <span className="font-semibold text-slate-300">{providerName}</span>
          <span className="text-slate-600">•</span>
          <span className="font-mono text-cyan-400 truncate max-w-[150px]">{modelName}</span>
        </div>

        {/* Toggle Context Panel Button */}
        {onToggleContextPanel && (
          <button
            type="button"
            onClick={onToggleContextPanel}
            className={`inline-flex items-center gap-1.5 rounded-xl border px-3 py-1.5 text-xs font-medium transition ${
              isContextPanelOpen
                ? "border-cyan-500/40 bg-cyan-500/15 text-cyan-300 shadow-sm"
                : "border-slate-800 bg-slate-900/80 text-slate-200 hover:border-cyan-500/40 hover:bg-slate-800"
            }`}
            title="Inspect context and sources"
          >
            <Database className="h-3.5 w-3.5 text-cyan-400" />
            <span className="hidden md:inline">Context & Sources</span>
          </button>
        )}

        {/* Analytics Modal Button */}
        <button
          type="button"
          onClick={() => setShowAnalyticsModal(true)}
          className="inline-flex items-center gap-1.5 rounded-xl border border-slate-800 bg-slate-900/80 px-3 py-1.5 text-xs font-medium text-slate-200 transition hover:border-cyan-500/40 hover:bg-slate-800"
          title="Workspace Chat Analytics"
        >
          <BarChart className="h-3.5 w-3.5 text-cyan-400" />
          <span className="hidden md:inline">Analytics</span>
        </button>

        {/* Export Dropdown */}
        {conversationId && (
          <div className="relative">
            <button
              type="button"
              onClick={() => setShowExportMenu(!showExportMenu)}
              className="inline-flex items-center gap-1.5 rounded-xl border border-slate-800 bg-slate-900/80 px-3 py-1.5 text-xs font-medium text-slate-200 transition hover:border-slate-700 hover:bg-slate-800"
              title="Export conversation"
            >
              <Download className="h-3.5 w-3.5 text-slate-400" />
              <span className="hidden md:inline">Export</span>
            </button>

            {showExportMenu && (
              <div className="absolute right-0 mt-2 w-48 rounded-2xl border border-slate-700/80 bg-slate-900/95 p-1.5 shadow-2xl backdrop-blur-xl z-50">
                <button
                  type="button"
                  onClick={() => handleExport("markdown")}
                  className="flex w-full items-center gap-2 rounded-xl px-3 py-2 text-left text-xs text-slate-200 hover:bg-cyan-500/15 hover:text-cyan-300 transition-colors"
                >
                  📄 Markdown (.md)
                </button>
                <button
                  type="button"
                  onClick={() => handleExport("txt")}
                  className="flex w-full items-center gap-2 rounded-xl px-3 py-2 text-left text-xs text-slate-200 hover:bg-cyan-500/15 hover:text-cyan-300 transition-colors"
                >
                  📝 Plain Text (.txt)
                </button>
                <button
                  type="button"
                  onClick={() => handleExport("json")}
                  className="flex w-full items-center gap-2 rounded-xl px-3 py-2 text-left text-xs text-slate-200 hover:bg-cyan-500/15 hover:text-cyan-300 transition-colors"
                >
                  📊 Structured JSON (.json)
                </button>
              </div>
            )}
          </div>
        )}
      </div>

      <ChatAnalyticsModal
        isOpen={showAnalyticsModal}
        onClose={() => setShowAnalyticsModal(false)}
        workspaceId={workspaceId}
      />
    </header>
  );
}
