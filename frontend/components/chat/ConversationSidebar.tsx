"use client";

import React, { useState } from "react";
import { Conversation, ConversationSearchItem } from "@/types/chat";
import {
  Plus,
  Search,
  MessageSquare,
  Edit2,
  Trash2,
  Check,
  X,
  Clock,
  Sparkles,
} from "lucide-react";

interface ConversationSidebarProps {
  conversations: Conversation[];
  selectedId: string | null;
  onSelectConversation: (id: string) => void;
  onNewConversation: () => void;
  onRenameConversation: (id: string, newTitle: string) => void;
  onDeleteConversation: (id: string) => void;
  searchQuery: string;
  onSearchChange: (query: string) => void;
  searchResults: ConversationSearchItem[];
  isSearching: boolean;
  isOpen: boolean;
  onCloseMobile: () => void;
}

export function ConversationSidebar({
  conversations,
  selectedId,
  onSelectConversation,
  onNewConversation,
  onRenameConversation,
  onDeleteConversation,
  searchQuery,
  onSearchChange,
  searchResults,
  isSearching,
  isOpen,
  onCloseMobile,
}: ConversationSidebarProps) {
  const [editingId, setEditingId] = useState<string | null>(null);
  const [editTitle, setEditTitle] = useState("");
  const [deleteConfirmId, setDeleteConfirmId] = useState<string | null>(null);

  const startRename = (conv: Conversation, e: React.MouseEvent) => {
    e.stopPropagation();
    setEditingId(conv.id);
    setEditTitle(conv.title);
  };

  const saveRename = (id: string, e?: React.FormEvent) => {
    if (e) e.preventDefault();
    if (editTitle.trim()) {
      onRenameConversation(id, editTitle.trim());
    }
    setEditingId(null);
  };

  const confirmDelete = (id: string, e: React.MouseEvent) => {
    e.stopPropagation();
    onDeleteConversation(id);
    setDeleteConfirmId(null);
  };

  const isFilterActive = Boolean(searchQuery.trim());

  // Group conversations by Date (Today, Yesterday, Previous 7 Days, Older)
  const groupConversationsByDate = (items: Conversation[]) => {
    const now = new Date();
    const today = new Date(now.getFullYear(), now.getMonth(), now.getDate()).getTime();
    const yesterday = today - 86400000;
    const sevenDaysAgo = today - 7 * 86400000;

    const groups: {
      today: Conversation[];
      yesterday: Conversation[];
      previous7Days: Conversation[];
      older: Conversation[];
    } = {
      today: [],
      yesterday: [],
      previous7Days: [],
      older: [],
    };

    items.forEach((conv) => {
      const convDate = new Date(conv.updated_at || conv.created_at).getTime();
      if (convDate >= today) {
        groups.today.push(conv);
      } else if (convDate >= yesterday) {
        groups.yesterday.push(conv);
      } else if (convDate >= sevenDaysAgo) {
        groups.previous7Days.push(conv);
      } else {
        groups.older.push(conv);
      }
    });

    return groups;
  };

  const grouped = groupConversationsByDate(conversations);

  const renderGroup = (title: string, list: Conversation[]) => {
    if (list.length === 0) return null;

    return (
      <div className="space-y-1 pt-2">
        <span className="px-3 text-[10px] font-bold uppercase tracking-wider text-slate-500">
          {title}
        </span>
        {list.map((conv) => {
          const isSelected = selectedId === conv.id;
          const isEditing = editingId === conv.id;
          const isConfirmingDelete = deleteConfirmId === conv.id;

          return (
            <div
              key={conv.id}
              onClick={() => {
                onSelectConversation(conv.id);
                onCloseMobile();
              }}
              className={`group relative flex items-center justify-between rounded-xl px-3 py-2 text-left transition-colors cursor-pointer ${
                isSelected
                  ? "bg-cyan-500/15 border border-cyan-500/30 text-slate-100 shadow-sm"
                  : "hover:bg-slate-900/70 text-slate-400 hover:text-slate-200 border border-transparent"
              }`}
            >
              {isEditing ? (
                <form
                  onSubmit={(e) => saveRename(conv.id, e)}
                  className="flex flex-1 items-center gap-1"
                  onClick={(e) => e.stopPropagation()}
                >
                  <input
                    type="text"
                    value={editTitle}
                    onChange={(e) => setEditTitle(e.target.value)}
                    autoFocus
                    className="field !py-1 !px-2 !text-xs flex-1 !bg-slate-950"
                  />
                  <button
                    type="submit"
                    className="text-emerald-400 hover:text-emerald-300 p-1 text-xs font-bold"
                  >
                    <Check className="h-3.5 w-3.5" />
                  </button>
                  <button
                    type="button"
                    onClick={() => setEditingId(null)}
                    className="text-slate-400 hover:text-white p-1 text-xs"
                  >
                    <X className="h-3.5 w-3.5" />
                  </button>
                </form>
              ) : isConfirmingDelete ? (
                <div
                  className="flex flex-1 items-center justify-between text-xs text-red-300"
                  onClick={(e) => e.stopPropagation()}
                >
                  <span className="text-[11px]">Delete chat?</span>
                  <div className="flex items-center gap-1.5">
                    <button
                      type="button"
                      onClick={(e) => confirmDelete(conv.id, e)}
                      className="rounded bg-red-500/20 px-2 py-0.5 font-bold text-[10px] text-red-300 hover:bg-red-500/30"
                    >
                      Yes
                    </button>
                    <button
                      type="button"
                      onClick={() => setDeleteConfirmId(null)}
                      className="text-slate-400 hover:text-white text-[10px]"
                    >
                      No
                    </button>
                  </div>
                </div>
              ) : (
                <>
                  <div className="flex flex-1 items-center gap-2.5 min-w-0">
                    <MessageSquare
                      className={`h-3.5 w-3.5 shrink-0 ${
                        isSelected ? "text-cyan-400" : "text-slate-500"
                      }`}
                    />
                    <span className="truncate text-xs font-medium">
                      {conv.title || "New Chat"}
                    </span>
                  </div>

                  {/* Hover Actions */}
                  <div
                    className="hidden group-hover:flex items-center gap-0.5 shrink-0 pl-1.5"
                    onClick={(e) => e.stopPropagation()}
                  >
                    <button
                      type="button"
                      onClick={(e) => startRename(conv, e)}
                      title="Rename conversation"
                      className="rounded p-1 text-slate-400 hover:bg-slate-800 hover:text-slate-200 transition-colors"
                    >
                      <Edit2 className="h-3 w-3" />
                    </button>
                    <button
                      type="button"
                      onClick={() => setDeleteConfirmId(conv.id)}
                      title="Delete conversation"
                      className="rounded p-1 text-slate-400 hover:bg-slate-800 hover:text-red-400 transition-colors"
                    >
                      <Trash2 className="h-3 w-3" />
                    </button>
                  </div>
                </>
              )}
            </div>
          );
        })}
      </div>
    );
  };

  return (
    <>
      {/* Mobile Backdrop */}
      {isOpen && (
        <div
          onClick={onCloseMobile}
          className="fixed inset-0 z-30 bg-slate-950/80 backdrop-blur-sm lg:hidden"
        />
      )}

      <aside
        className={`fixed inset-y-0 left-0 z-40 flex w-64 sm:w-72 flex-col border-r border-slate-800/80 bg-slate-950/95 transition-transform duration-200 lg:static lg:translate-x-0 ${
          isOpen ? "translate-x-0" : "-translate-x-full"
        }`}
      >
        {/* Top Actions: New Chat & Search */}
        <div className="flex flex-col gap-2.5 border-b border-slate-800/80 p-3.5">
          <button
            type="button"
            onClick={() => {
              onNewConversation();
              onCloseMobile();
            }}
            className="primary-button flex items-center justify-center gap-2 w-full !py-2 text-xs font-bold shadow-lg shadow-cyan-500/10"
          >
            <Plus className="h-4 w-4" />
            <span>New Chat</span>
          </button>

          {/* Search Input */}
          <div className="relative">
            <Search className="absolute left-2.5 top-2.5 h-3.5 w-3.5 text-slate-500" />
            <input
              type="text"
              value={searchQuery}
              onChange={(e) => onSearchChange(e.target.value)}
              placeholder="Search chats & messages..."
              className="field !pl-8 !py-1.5 !text-xs !bg-slate-900/60"
            />
            {searchQuery && (
              <button
                type="button"
                onClick={() => onSearchChange("")}
                className="absolute right-2.5 top-2 text-slate-500 hover:text-white text-xs"
              >
                ✕
              </button>
            )}
          </div>
        </div>

        {/* Conversation List / Search Results */}
        <div className="flex-1 overflow-y-auto p-2 space-y-3">
          {isSearching && (
            <p className="text-center text-xs text-slate-400 py-4">Searching chats…</p>
          )}

          {isFilterActive && !isSearching && searchResults.length === 0 && (
            <p className="text-center text-xs text-slate-500 py-6">
              No matching conversations found.
            </p>
          )}

          {!isFilterActive && conversations.length === 0 && (
            <div className="p-6 text-center text-xs text-slate-500">
              No chat history yet. Click &ldquo;New Chat&rdquo; to start.
            </div>
          )}

          {/* Render Search Results */}
          {isFilterActive &&
            searchResults.map((item) => (
              <button
                key={`${item.conversation_id}-${item.matching_message_id || "title"}`}
                type="button"
                onClick={() => {
                  onSelectConversation(item.conversation_id);
                  onCloseMobile();
                }}
                className={`w-full rounded-xl p-3 text-left transition ${
                  selectedId === item.conversation_id
                    ? "bg-cyan-500/15 border border-cyan-500/30 text-slate-100"
                    : "hover:bg-slate-900/80 text-slate-300 border border-transparent"
                }`}
              >
                <div className="flex items-center justify-between gap-1">
                  <span className="truncate font-semibold text-xs text-cyan-400">
                    {item.conversation_title}
                  </span>
                  <span className="shrink-0 text-[9px] font-mono uppercase text-slate-500">
                    {item.match_type}
                  </span>
                </div>
                <p className="mt-1 line-clamp-2 text-[11px] text-slate-400 font-mono leading-relaxed bg-slate-950/40 p-1.5 rounded">
                  &ldquo;{item.matching_message_preview}&rdquo;
                </p>
              </button>
            ))}

          {/* Render Date Grouped Conversations */}
          {!isFilterActive && (
            <>
              {renderGroup("Today", grouped.today)}
              {renderGroup("Yesterday", grouped.yesterday)}
              {renderGroup("Previous 7 Days", grouped.previous7Days)}
              {renderGroup("Older", grouped.older)}
            </>
          )}
        </div>
      </aside>
    </>
  );
}
