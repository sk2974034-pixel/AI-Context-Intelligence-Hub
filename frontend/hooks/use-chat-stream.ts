"use client";

import { useCallback, useRef, useState } from "react";
import { streamChatMessage } from "@/services/chat-api";
import {
  ConversationMessage,
  ConversationMessageSource,
} from "@/types/chat";

export function useChatStream(
  workspaceId: string,
  conversationId: string | null,
  onMessageCreated?: (msg: ConversationMessage) => void,
  onMessageUpdated?: (
    msgId: string,
    updater: (msg: ConversationMessage) => ConversationMessage,
  ) => void,
) {
  const [isStreaming, setIsStreaming] = useState(false);
  const [streamingContent, setStreamingContent] = useState("");
  const [streamingSources, setStreamingSources] = useState<
    ConversationMessageSource[]
  >([]);
  const [contextUsed, setContextUsed] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const abortControllerRef = useRef<AbortController | null>(null);
  const cancelReasonRef = useRef<"user" | "timeout" | null>(null);
  const currentAssistantMsgIdRef = useRef<string | null>(null);

  const cancelStream = useCallback(() => {
    if (abortControllerRef.current) {
      cancelReasonRef.current = "user";
      abortControllerRef.current.abort();
      abortControllerRef.current = null;
      setIsStreaming(false);

      if (currentAssistantMsgIdRef.current && onMessageUpdated) {
        onMessageUpdated(
          currentAssistantMsgIdRef.current,
          (prev) => ({
            ...prev,
            content: prev.content
              ? `${prev.content}\n\n[Generation stopped.]`
              : "Generation stopped.",
            status: "cancelled",
            isStreaming: false,
            isTemporary: true,
          }),
        );
      }
    }
  }, [onMessageUpdated]);

  const sendMessage = useCallback(
    async (
      messageText: string,
      topK: number = 5,
      scoreThreshold: number = 0.2,
      targetConversationId?: string,
      retryClientMsgId?: string,
      retryAssistantMsgId?: string,
    ) => {
      // Use the explicitly supplied conversation ID when available.
      // This fixes the React state timing issue when creating a new chat.
      const activeConversationId =
        targetConversationId || conversationId;

      if (!workspaceId || !activeConversationId) {
        return;
      }

      setIsStreaming(true);
      setStreamingContent("");
      setStreamingSources([]);
      setContextUsed(false);
      setError(null);
      cancelReasonRef.current = null;

      const controller = new AbortController();
      abortControllerRef.current = controller;

      const timeoutId = window.setTimeout(() => {
        cancelReasonRef.current = "timeout";
        controller.abort();
      }, 60000);

      const clientMsgId =
        retryClientMsgId || crypto.randomUUID();

      if (!retryClientMsgId) {
        const userMsgId = clientMsgId;

        const userMessage: ConversationMessage = {
          id: userMsgId,
          client_message_id: clientMsgId,
          conversation_id: activeConversationId,
          role: "user",
          content: messageText,
          context_used: false,
          source_count: 0,
          sources: [],
          generation_time_ms: 0,
          created_at: new Date().toISOString(),
          status: "completed",
        };

        onMessageCreated?.(userMessage);

        const tempAssistantId = crypto.randomUUID();

        currentAssistantMsgIdRef.current = tempAssistantId;

        const assistantMessage: ConversationMessage = {
          id: tempAssistantId,
          client_message_id: clientMsgId,
          conversation_id: activeConversationId,
          role: "assistant",
          content: "",
          context_used: false,
          source_count: 0,
          sources: [],
          generation_time_ms: 0,
          created_at: new Date().toISOString(),
          status: "pending",
          isStreaming: true,
          isTemporary: true,
          promptText: messageText,
        };

        onMessageCreated?.(assistantMessage);
      } else if (retryAssistantMsgId) {
        currentAssistantMsgIdRef.current = retryAssistantMsgId;

        if (onMessageUpdated) {
          onMessageUpdated(
            retryAssistantMsgId,
            (prev) => ({
              ...prev,
              content: "",
              status: "pending",
              isStreaming: true,
              isTemporary: true,
              errorCode: null,
              sources: [],
              source_count: 0,
            }),
          );
        }
      }

      let accumulatedContent = "";
      let currentSources: ConversationMessageSource[] = [];
      let isContextUsed = false;

      let receivedToken = false;
      let receivedDone = false;
      let receivedError = false;

      try {
        await streamChatMessage(
          workspaceId,
          activeConversationId,
          {
            message: messageText,
            top_k: topK,
            score_threshold: scoreThreshold,
            client_message_id: clientMsgId,
          },
          {
            onMetadata: () => { },

            onSources: (ev) => {
              currentSources = ev.sources;
              isContextUsed = ev.context_used;

              setStreamingSources(ev.sources);
              setContextUsed(ev.context_used);

              if (
                currentAssistantMsgIdRef.current &&
                onMessageUpdated
              ) {
                onMessageUpdated(
                  currentAssistantMsgIdRef.current,
                  (prev) => ({
                    ...prev,
                    sources: ev.sources,
                    source_count: ev.source_count,
                    context_used: ev.context_used,
                  }),
                );
              }
            },

            onToken: (ev) => {
              receivedToken = true;

              accumulatedContent += ev.content;

              setStreamingContent(accumulatedContent);

              if (
                currentAssistantMsgIdRef.current &&
                onMessageUpdated
              ) {
                onMessageUpdated(
                  currentAssistantMsgIdRef.current,
                  (prev) => ({
                    ...prev,
                    content: accumulatedContent,
                    status: "streaming",
                  }),
                );
              }
            },

            onDone: (ev) => {
              receivedDone = true;

              setIsStreaming(false);
              abortControllerRef.current = null;

              setStreamingContent("");
              setStreamingSources([]);

              if (
                currentAssistantMsgIdRef.current &&
                onMessageUpdated
              ) {
                onMessageUpdated(
                  currentAssistantMsgIdRef.current,
                  (prev) => ({
                    ...prev,
                    id:
                      ev.assistant_message_id ||
                      prev.id,
                    content: accumulatedContent,
                    context_used: isContextUsed,
                    model: ev.model || "openai/gpt-oss-120b",
                    source_count: currentSources.length,
                    sources: currentSources,
                    generation_time_ms:
                      ev.generation_time_ms,
                    status: "completed",
                    isStreaming: false,
                    isTemporary: false,
                  }),
                );
              } else if (!onMessageUpdated) {
                const finalAssistantMsg: ConversationMessage = {
                  id:
                    ev.assistant_message_id ||
                    crypto.randomUUID(),
                  conversation_id: activeConversationId,
                  role: "assistant",
                  content: accumulatedContent,
                  context_used: isContextUsed,
                  model:
                    ev.model ||
                    "openai/gpt-oss-120b",
                  source_count: currentSources.length,
                  sources: currentSources,
                  generation_time_ms:
                    ev.generation_time_ms,
                  created_at:
                    new Date().toISOString(),
                  status: "completed",
                };

                onMessageCreated?.(
                  finalAssistantMsg,
                );
              }
            },

            onError: (err) => {
              receivedError = true;

              setIsStreaming(false);
              abortControllerRef.current = null;

              let code = "GENERATION_FAILED";

              let msgText =
                "The AI service could not generate a response. Please try again.";

              if (
                "code" in err &&
                typeof err.code === "string"
              ) {
                code = err.code;

                if (
                  code === "AI_RATE_LIMITED" ||
                  code === "429"
                ) {
                  msgText =
                    "The AI service quota is currently exhausted. Please try again later.";
                } else if (
                  code === "AI_TIMEOUT"
                ) {
                  msgText =
                    "The AI service took too long to respond.";
                } else if (
                  code === "AI_UNAVAILABLE"
                ) {
                  msgText =
                    "The AI service is temporarily unavailable.";
                } else if (err.error) {
                  msgText = err.error;
                } else if (err.message) {
                  msgText = err.message;
                }
              } else if (err instanceof Error) {
                const lower =
                  err.message.toLowerCase();

                if (
                  lower.includes("quota") ||
                  lower.includes("rate limit") ||
                  lower.includes("429") ||
                  lower.includes("exhausted")
                ) {
                  code = "AI_RATE_LIMITED";
                  msgText =
                    "The AI service quota is currently exhausted. Please try again later.";
                } else if (
                  lower.includes("timeout") ||
                  lower.includes("timed out") ||
                  lower.includes("too long")
                ) {
                  code = "AI_TIMEOUT";
                  msgText =
                    "The AI service took too long to respond.";
                } else if (
                  lower.includes("unavailable")
                ) {
                  code = "AI_UNAVAILABLE";
                  msgText =
                    "The AI service is temporarily unavailable.";
                } else {
                  msgText =
                    "The AI service could not generate a response. Please try again.";
                }
              }

              setError(msgText);

              if (
                currentAssistantMsgIdRef.current &&
                onMessageUpdated
              ) {
                onMessageUpdated(
                  currentAssistantMsgIdRef.current,
                  (prev) => ({
                    ...prev,
                    content: msgText,
                    status: "error",
                    errorCode: code,
                    isStreaming: false,
                    isTemporary: true,
                  }),
                );
              }
            },

            onClose: () => {
              setIsStreaming(false);
              abortControllerRef.current = null;

              if (
                cancelReasonRef.current ===
                "timeout"
              ) {
                receivedError = true;

                const msgText =
                  "The request took too long. Please try again.";

                setError(msgText);

                if (
                  currentAssistantMsgIdRef.current &&
                  onMessageUpdated
                ) {
                  onMessageUpdated(
                    currentAssistantMsgIdRef.current,
                    (prev) => ({
                      ...prev,
                      content: msgText,
                      status: "error",
                      errorCode: "AI_TIMEOUT",
                      isStreaming: false,
                      isTemporary: true,
                    }),
                  );
                }
              } else if (
                cancelReasonRef.current ===
                "user"
              ) {
                if (
                  currentAssistantMsgIdRef.current &&
                  onMessageUpdated
                ) {
                  onMessageUpdated(
                    currentAssistantMsgIdRef.current,
                    (prev) => ({
                      ...prev,
                      content: accumulatedContent
                        ? `${accumulatedContent}\n\n[Generation stopped.]`
                        : "Generation stopped.",
                      status: "cancelled",
                      isStreaming: false,
                      isTemporary: true,
                    }),
                  );
                }
              }
            },
          },
          controller.signal,
        );
      } finally {
        clearTimeout(timeoutId);

        setIsStreaming(false);
        abortControllerRef.current = null;

        if (
          !receivedDone &&
          !receivedError &&
          !receivedToken &&
          !cancelReasonRef.current
        ) {
          const msgText =
            "The response ended unexpectedly. Please try again.";

          setError(msgText);

          if (
            currentAssistantMsgIdRef.current &&
            onMessageUpdated
          ) {
            onMessageUpdated(
              currentAssistantMsgIdRef.current,
              (prev) => ({
                ...prev,
                content: msgText,
                status: "error",
                errorCode: "UNEXPECTED_END",
                isStreaming: false,
                isTemporary: true,
              }),
            );
          }
        }
      }
    },
    [
      workspaceId,
      conversationId,
      onMessageCreated,
      onMessageUpdated,
    ],
  );

  const retryMessage = useCallback(
    async (
      failedMsg: ConversationMessage,
      topK: number = 5,
      scoreThreshold: number = 0.2,
    ) => {
      const prompt =
        failedMsg.promptText || failedMsg.content;

      if (!prompt) return;

      await sendMessage(
        prompt,
        topK,
        scoreThreshold,
        undefined,
        failedMsg.client_message_id,
        failedMsg.id,
      );
    },
    [sendMessage],
  );

  return {
    isStreaming,
    streamingContent,
    streamingSources,
    contextUsed,
    error,
    sendMessage,
    retryMessage,
    cancelStream,
  };
}