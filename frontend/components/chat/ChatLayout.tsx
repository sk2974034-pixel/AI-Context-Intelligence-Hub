"use client";

import React, { useEffect, useState } from "react";
import { useConversations } from "@/hooks/use-conversations";
import { useConversation } from "@/hooks/use-conversation";
import { useChatStream } from "@/hooks/use-chat-stream";
import { useConversationSearch } from "@/hooks/use-conversation-search";
import { useMessageFeedback } from "@/hooks/use-message-feedback";
import { ConversationSidebar } from "./ConversationSidebar";
import { ChatHeader } from "./ChatHeader";
import { ChatMessageList } from "./ChatMessageList";
import { ChatInput } from "./ChatInput";
import { ChatContextPanel } from "./ChatContextPanel";

interface ChatLayoutProps {
  workspaceId: string;
  workspaceName?: string;
}

export function ChatLayout({ workspaceId, workspaceName }: ChatLayoutProps) {
  const [isMobileSidebarOpen, setIsMobileSidebarOpen] = useState(false);
  const [isContextPanelOpen, setIsContextPanelOpen] = useState(false);

  // 1. Conversations List Hook
  const {
    conversations,
    loading: listLoading,
    selectedId,
    setSelectedId,
    createNewConversation,
    renameExistingConversation,
    deleteExistingConversation,
  } = useConversations(workspaceId);

  // 2. Active Conversation Details & Messages Hook
  const {
    messages,
    loading: messagesLoading,
    title,
    setTitle,
    addMessageToState,
    updateMessageInState,
    triggerRegenerate,
  } = useConversation(workspaceId, selectedId);

  // 3. Streaming Hook
  const {
    isStreaming,
    streamingContent,
    streamingSources,
    sendMessage: executeSendStream,
    retryMessage,
    cancelStream,
  } = useChatStream(workspaceId, selectedId, (newMsg) => {
    addMessageToState(newMsg);
  }, (msgId, updater) => {
    updateMessageInState(msgId, updater);
  });

  // Automatically open context panel if sources are streamed
  useEffect(() => {
    if (isStreaming && streamingSources.length > 0) {
      setIsContextPanelOpen(true);
    }
  }, [isStreaming, streamingSources]);

  // 4. Search Hook
  const {
    query: searchQuery,
    results: searchResults,
    loading: searchLoading,
    executeSearch,
  } = useConversationSearch(workspaceId);

  // 5. Message Feedback Hook
  const { submitFeedback } = useMessageFeedback(workspaceId, selectedId, (msgId, fb) => {
    updateMessageInState(msgId, (m) => ({ ...m, feedback: fb }));
  });

  // Handle Send Message (creating conversation on the fly if none selected)
  const handleSendMessage = async (text: string, topK: number, scoreThreshold: number) => {
    let targetConvId = selectedId;
    if (!targetConvId) {
      // Create new conversation titled with first few words of prompt
      const previewTitle = text.slice(0, 40) + (text.length > 40 ? "..." : "");
      try {
        const newConv = await createNewConversation(previewTitle);
        targetConvId = newConv.id;
      } catch (err) {
        console.error("Failed to create conversation:", err);
        return;
      }
    }
    // Execute streaming send with explicit targetConvId
    void executeSendStream(text, topK, scoreThreshold, targetConvId);
  };

  const handleNewChat = async () => {
    try {
      await createNewConversation("New Conversation");
    } catch (err) {
      console.error("Failed to create conversation", err);
    }
  };

  // Find the latest completed assistant message with sources for context panel
  const latestAssistantMessageWithSources = [...messages]
    .reverse()
    .find((m) => m.role === "assistant" && m.sources && m.sources.length > 0);

  return (
    <div className="flex h-full w-full overflow-hidden bg-slate-950 text-slate-100">
      {/* Left: Conversation Sidebar */}
      <ConversationSidebar
        conversations={conversations}
        selectedId={selectedId}
        onSelectConversation={(id) => setSelectedId(id)}
        onNewConversation={handleNewChat}
        onRenameConversation={(id, newTitle) => {
          void renameExistingConversation(id, newTitle);
          if (id === selectedId) setTitle(newTitle);
        }}
        onDeleteConversation={(id) => void deleteExistingConversation(id)}
        searchQuery={searchQuery}
        onSearchChange={(q) => void executeSearch(q)}
        searchResults={searchResults}
        isSearching={searchLoading}
        isOpen={isMobileSidebarOpen}
        onCloseMobile={() => setIsMobileSidebarOpen(false)}
      />

      {/* Center: Main Chat Area */}
      <div className="flex flex-1 flex-col overflow-hidden min-w-0">
        <ChatHeader
          workspaceId={workspaceId}
          workspaceName={workspaceName}
          conversationId={selectedId}
          conversationTitle={title || (conversations.find((c) => c.id === selectedId)?.title ?? "New Chat")}
          onRenameConversation={(id, newTitle) => {
            void renameExistingConversation(id, newTitle);
            setTitle(newTitle);
          }}
          onToggleMobileSidebar={() => setIsMobileSidebarOpen(!isMobileSidebarOpen)}
          onToggleContextPanel={() => setIsContextPanelOpen(!isContextPanelOpen)}
          isContextPanelOpen={isContextPanelOpen}
        />

        {messagesLoading ? (
          <div className="flex flex-1 items-center justify-center text-sm text-slate-400">
            <div className="flex flex-col items-center gap-2">
              <div className="h-6 w-6 rounded-full border-2 border-cyan-400 border-t-transparent animate-spin" />
              <span>Loading conversation history…</span>
            </div>
          </div>
        ) : (
          <ChatMessageList
            messages={messages}
            isStreaming={isStreaming}
            streamingContent={streamingContent}
            streamingSources={streamingSources}
            onSelectPrompt={(promptText) => void handleSendMessage(promptText, 5, 0.20)}
            onFeedback={(msgId, val, comment) => void submitFeedback(msgId, val, comment)}
            onRegenerate={(msgId) => void triggerRegenerate(msgId)}
            onRetry={(msg) => void retryMessage(msg)}
            isRegenerating={isStreaming}
            workspaceName={workspaceName}
          />
        )}

        <ChatInput
          onSendMessage={handleSendMessage}
          onCancelStream={cancelStream}
          onToggleContextPanel={() => setIsContextPanelOpen(!isContextPanelOpen)}
          isContextPanelOpen={isContextPanelOpen}
          isStreaming={isStreaming}
          disabled={false}
        />
      </div>

      {/* Right: Context & Knowledge Drawer */}
      <ChatContextPanel
        workspaceId={workspaceId}
        isOpen={isContextPanelOpen}
        onClose={() => setIsContextPanelOpen(false)}
        activeMessage={latestAssistantMessageWithSources}
        streamingSources={streamingSources}
        isStreaming={isStreaming}
      />
    </div>
  );
}
