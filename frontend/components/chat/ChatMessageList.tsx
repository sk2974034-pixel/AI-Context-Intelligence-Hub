"use client";

import React from "react";
import { ConversationMessage, ConversationMessageSource, MessageFeedbackValue } from "@/types/chat";
import { useAutoScroll } from "@/hooks/use-auto-scroll";
import { ChatMessageItem } from "./ChatMessageItem";
import { ChatEmptyState } from "./ChatEmptyState";

interface ChatMessageListProps {
  messages: ConversationMessage[];
  isStreaming: boolean;
  streamingContent?: string;
  streamingSources?: ConversationMessageSource[];
  onSelectPrompt: (promptText: string) => void;
  onFeedback?: (messageId: string, value: MessageFeedbackValue, comment?: string) => void;
  onRegenerate?: (messageId: string) => void;
  onRetry?: (message: ConversationMessage) => void;
  isRegenerating?: boolean;
  workspaceName?: string;
  summary?: string | null;
}

export function ChatMessageList({
  messages,
  isStreaming,
  streamingContent = "",
  streamingSources = [],
  onSelectPrompt,
  onFeedback,
  onRegenerate,
  onRetry,
  isRegenerating = false,
  workspaceName,
  summary,
}: ChatMessageListProps) {
  const { containerRef, scrollToBottom, handleScroll, shouldAutoScroll } =
    useAutoScroll<HTMLDivElement>([messages, streamingContent, isStreaming]);

  const hasMessages = messages.length > 0 || isStreaming;

  return (
    <div className="relative flex flex-1 flex-col overflow-hidden">
      <div
        ref={containerRef}
        onScroll={handleScroll}
        className="flex-1 overflow-y-auto px-4 py-6 sm:px-8 space-y-4 scroll-smooth"
      >
        {!hasMessages ? (
          <ChatEmptyState onSelectPrompt={onSelectPrompt} workspaceName={workspaceName} />
        ) : (
          <div className="mx-auto max-w-4xl space-y-4">
            {summary && (
              <div className="mx-auto mb-6 flex max-w-lg items-center justify-center gap-2 rounded-full border border-cyan-500/30 bg-cyan-500/10 px-4 py-1.5 text-xs text-cyan-300 shadow-sm backdrop-blur-md">
                <span>✨ Earlier conversation summarized: &ldquo;{summary}&rdquo;</span>
              </div>
            )}

            {messages.map((msg) => (
              <ChatMessageItem
                key={msg.id}
                message={msg}
                onFeedback={onFeedback}
                onRegenerate={onRegenerate}
                onRetry={onRetry}
                isRegenerating={isRegenerating}
              />
            ))}
          </div>
        )}
      </div>

      {!shouldAutoScroll && hasMessages && (
        <button
          type="button"
          onClick={() => scrollToBottom(true)}
          className="absolute bottom-4 right-6 z-20 flex items-center gap-1.5 rounded-full border border-slate-700 bg-slate-900/90 px-4 py-2 text-xs font-medium text-slate-200 shadow-xl backdrop-blur-md transition hover:bg-slate-800 hover:text-white"
        >
          <span>New messages</span>
          <svg className="h-4 w-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 14l-7 7m0 0l-7-7m7 7V3" />
          </svg>
        </button>
      )}
    </div>
  );
}
