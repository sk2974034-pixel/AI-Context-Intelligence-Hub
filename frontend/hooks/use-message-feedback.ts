"use client";

import { useCallback, useState } from "react";
import { submitMessageFeedback } from "@/services/chat-api";
import { MessageFeedback, MessageFeedbackValue } from "@/types/chat";

export function useMessageFeedback(
  workspaceId: string,
  conversationId: string | null,
  onFeedbackUpdated?: (messageId: string, feedback: MessageFeedback) => void,
) {
  const [loadingMessageId, setLoadingMessageId] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  const submitFeedback = useCallback(
    async (messageId: string, value: MessageFeedbackValue, comment?: string) => {
      if (!workspaceId || !conversationId) return;
      setLoadingMessageId(messageId);
      setError(null);
      try {
        const resp = await submitMessageFeedback(
          workspaceId,
          conversationId,
          messageId,
          value,
          comment,
        );
        const feedbackObj: MessageFeedback = {
          id: resp.id,
          message_id: resp.message_id,
          user_id: resp.user_id,
          value: resp.value,
          comment: resp.comment,
          created_at: new Date().toISOString(),
          updated_at: new Date().toISOString(),
        };
        onFeedbackUpdated?.(messageId, feedbackObj);
        return feedbackObj;
      } catch (err: unknown) {
        const msg = err instanceof Error ? err.message : "Failed to submit feedback";
        setError(msg);
        throw new Error(msg);
      } finally {
        setLoadingMessageId(null);
      }
    },
    [workspaceId, conversationId, onFeedbackUpdated],
  );

  return {
    loadingMessageId,
    error,
    submitFeedback,
  };
}
