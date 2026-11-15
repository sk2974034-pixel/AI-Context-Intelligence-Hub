"use client";

import { useCallback, useEffect, useState } from "react";
import { getConversation, regenerateMessage } from "@/services/chat-api";
import { ConversationMessage } from "@/types/chat";

export function useConversation(workspaceId: string, conversationId: string | null) {
  const [messages, setMessages] = useState<ConversationMessage[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [title, setTitle] = useState<string>("");

  const loadConversationData = useCallback(async () => {
    if (!workspaceId || !conversationId) {
      setMessages([]);
      setTitle("");
      return;
    }
    setLoading(true);
    setError(null);
    try {
      const data = await getConversation(workspaceId, conversationId);
      setTitle(data.title);
      setMessages((prev) => {
        // If current state has an active streaming message, don't overwrite with stale server array
        const hasActiveStreaming = prev.some(
          (m) => m.isStreaming || m.status === "pending" || m.status === "streaming" || m.isTemporary
        );
        if (hasActiveStreaming && prev.length > (data.messages?.length ?? 0)) {
          return prev;
        }
        return data.messages ?? [];
      });
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : "Failed to load conversation details");
    } finally {
      setLoading(false);
    }
  }, [workspaceId, conversationId]);

  useEffect(() => {
    void loadConversationData();
  }, [loadConversationData]);

  const addMessageToState = useCallback((message: ConversationMessage) => {
    setMessages((prev) => {
      // Avoid duplicate messages with same id
      const exists = prev.some((m) => m.id === message.id || (message.client_message_id && m.client_message_id === message.client_message_id && m.role === message.role));
      if (exists) {
        return prev.map((m) => (m.id === message.id ? message : m));
      }
      return [...prev, message];
    });
  }, []);

  const updateMessageInState = useCallback(
    (messageId: string, updater: (msg: ConversationMessage) => ConversationMessage) => {
      setMessages((prev) => prev.map((m) => (m.id === messageId ? updater(m) : m)));
    },
    [],
  );

  const triggerRegenerate = useCallback(
    async (messageId: string, promptText?: string) => {
      if (!workspaceId || !conversationId) return;
      setError(null);
      try {
        const resp = await regenerateMessage(workspaceId, conversationId, messageId, promptText);
        // Mark old message as replaced and add new message to state
        setMessages((prev) => {
          const updatedOld = prev.map((m) =>
            m.id === messageId
              ? { ...m, error_code: "REPLACED", replaces_message_id: resp.assistant_message_id }
              : m,
          );
          const newAssistantMsg: ConversationMessage = {
            id: resp.assistant_message_id,
            conversation_id: conversationId,
            role: "assistant",
            content: resp.answer,
            context_used: resp.context_used,
            model: resp.model || "openai/gpt-oss-120b",
            source_count: resp.source_count,
            sources: resp.sources,
            generation_time_ms: resp.generation_time_ms,
            replaces_message_id: messageId,
            created_at: new Date().toISOString(),
          };
          return [...updatedOld, newAssistantMsg];
        });
        return resp;
      } catch (err: unknown) {
        const msg = err instanceof Error ? err.message : "Failed to regenerate message";
        setError(msg);
        throw new Error(msg);
      }
    },
    [workspaceId, conversationId],
  );

  return {
    messages,
    loading,
    error,
    title,
    setTitle,
    setMessages,
    loadConversationData,
    addMessageToState,
    updateMessageInState,
    triggerRegenerate,
  };
}
