import { apiFetch, getApiBaseUrl } from "@/lib/api";
import {
  ChatAnalytics,
  ChatStreamEvent,
  Conversation,
  ConversationListResponse,
  ConversationMessage,
  ConversationMessageSource,
  ConversationSearchResponse,
  MessageFeedbackValue,
  StreamCloseEvent,
  StreamDoneEvent,
  StreamErrorEvent,
  StreamMetadataEvent,
  StreamSourcesEvent,
  StreamTokenEvent,
} from "@/types/chat";

export interface CreateConversationParams {
  title?: string;
}

export interface SendMessageParams {
  message: string;
  top_k?: number;
  score_threshold?: number;
  client_message_id?: string;
}

export interface StreamCallbacks {
  onMetadata?: (event: StreamMetadataEvent) => void;
  onSources?: (event: StreamSourcesEvent) => void;
  onToken?: (event: StreamTokenEvent) => void;
  onDone?: (event: StreamDoneEvent) => void;
  onError?: (event: StreamErrorEvent | Error) => void;
  onClose?: (event: StreamCloseEvent) => void;
}

export async function createConversation(
  workspaceId: string,
  title: string = "New Conversation",
): Promise<Conversation> {
  return apiFetch<Conversation>(`/workspaces/${workspaceId}/conversations`, {
    method: "POST",
    body: JSON.stringify({ title }),
  });
}

export async function listConversations(
  workspaceId: string,
  limit: number = 50,
  offset: number = 0,
): Promise<ConversationListResponse> {
  return apiFetch<ConversationListResponse>(
    `/workspaces/${workspaceId}/conversations?limit=${limit}&offset=${offset}`,
  );
}

export async function getConversation(
  workspaceId: string,
  conversationId: string,
): Promise<{ id: string; title: string; messages: ConversationMessage[] }> {
  return apiFetch(
    `/workspaces/${workspaceId}/conversations/${conversationId}`,
  );
}

export async function renameConversation(
  workspaceId: string,
  conversationId: string,
  title: string,
): Promise<Conversation> {
  return apiFetch<Conversation>(
    `/workspaces/${workspaceId}/conversations/${conversationId}`,
    {
      method: "PATCH",
      body: JSON.stringify({ title }),
    },
  );
}

export async function deleteConversation(
  workspaceId: string,
  conversationId: string,
): Promise<void> {
  return apiFetch<void>(
    `/workspaces/${workspaceId}/conversations/${conversationId}`,
    {
      method: "DELETE",
    },
  );
}

export async function listMessages(
  workspaceId: string,
  conversationId: string,
  limit: number = 100,
  offset: number = 0,
): Promise<ConversationMessage[]> {
  return apiFetch<ConversationMessage[]>(
    `/workspaces/${workspaceId}/conversations/${conversationId}/messages?limit=${limit}&offset=${offset}`,
  );
}

export async function regenerateMessage(
  workspaceId: string,
  conversationId: string,
  messageId: string,
  message?: string,
): Promise<{
  conversation_id: string;
  user_message_id: string;
  assistant_message_id: string;
  question: string;
  answer: string;
  context_used: boolean;
  source_count: number;
  sources: ConversationMessageSource[];
  generation_time_ms: number;
  model?: string;
}> {
  return apiFetch(
    `/workspaces/${workspaceId}/conversations/${conversationId}/messages/${messageId}/regenerate`,
    {
      method: "POST",
      body: JSON.stringify(message ? { message } : {}),
    },
  );
}

export async function submitMessageFeedback(
  workspaceId: string,
  conversationId: string,
  messageId: string,
  value: MessageFeedbackValue,
  comment?: string,
): Promise<{
  id: string;
  message_id: string;
  user_id: string;
  value: MessageFeedbackValue;
  comment?: string | null;
}> {
  return apiFetch(
    `/workspaces/${workspaceId}/conversations/${conversationId}/messages/${messageId}/feedback`,
    {
      method: "POST",
      body: JSON.stringify({ value, comment }),
    },
  );
}

export async function searchConversations(
  workspaceId: string,
  query: string,
  limit: number = 20,
  offset: number = 0,
): Promise<ConversationSearchResponse> {
  const encodedQuery = encodeURIComponent(query);
  return apiFetch<ConversationSearchResponse>(
    `/workspaces/${workspaceId}/conversations/search?q=${encodedQuery}&limit=${limit}&offset=${offset}`,
  );
}

export async function getChatAnalytics(
  workspaceId: string,
): Promise<ChatAnalytics> {
  return apiFetch<ChatAnalytics>(`/workspaces/${workspaceId}/analytics/chat`);
}

export function getExportUrl(
  workspaceId: string,
  conversationId: string,
  format: "markdown" | "json" | "txt",
): string {
  const baseUrl = getApiBaseUrl();
  return `${baseUrl}/workspaces/${workspaceId}/conversations/${conversationId}/export?format=${format}`;
}

/**
 * Stream an assistant message token-by-token using SSE over fetch.
 */
export async function streamChatMessage(
  workspaceId: string,
  conversationId: string,
  params: SendMessageParams,
  callbacks: StreamCallbacks,
  signal?: AbortSignal,
): Promise<void> {
  const baseUrl = getApiBaseUrl();
  let response: Response;
  try {
    response = await fetch(
      `${baseUrl}/workspaces/${workspaceId}/conversations/${conversationId}/messages/stream`,
      {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        credentials: "include",
        body: JSON.stringify(params),
        signal,
        cache: "no-store",
      },
    );
  } catch (err: unknown) {
    if ((err as { name?: string })?.name === "AbortError") {
      callbacks.onClose?.({ type: "close" });
      return;
    }
    const error =
      err instanceof Error ? err : new Error("Failed to connect to stream.");
    callbacks.onError?.(error);
    return;
  }

  if (!response.ok) {
    const errorText = await response.text().catch(() => "");
    let errorMsg = `Streaming failed with status ${response.status}`;
    try {
      const parsed = JSON.parse(errorText);
      if (parsed.detail) {
        errorMsg = typeof parsed.detail === "string" ? parsed.detail : JSON.stringify(parsed.detail);
      }
    } catch {
      if (errorText) errorMsg = errorText;
    }
    callbacks.onError?.(new Error(errorMsg));
    return;
  }

  if (!response.body) {
    callbacks.onError?.(new Error("Response body is empty or not readable."));
    return;
  }

  const reader = response.body.getReader();
  const decoder = new TextDecoder("utf-8");
  let buffer = "";

  try {
    while (true) {
      const { done, value } = await reader.read();
      if (done) break;
      buffer += decoder.decode(value, { stream: true });

      const parts = buffer.split(/\r?\n\r?\n/);
      buffer = parts.pop() ?? "";

      for (const part of parts) {
        const lines = part.split(/\r?\n/);
        let jsonStr = "";
        for (const line of lines) {
          const trimmed = line.trim();
          if (trimmed.startsWith("data: ")) {
            jsonStr += trimmed.slice(6).trim();
          }
        }
        if (!jsonStr) continue;

        try {
          const event: ChatStreamEvent = JSON.parse(jsonStr);
          switch (event.type) {
            case "metadata":
              callbacks.onMetadata?.(event);
              break;
            case "sources":
              callbacks.onSources?.(event);
              break;
            case "token":
              callbacks.onToken?.(event);
              break;
            case "done":
              callbacks.onDone?.(event);
              break;
            case "error":
              callbacks.onError?.(event);
              return;
            case "close":
              callbacks.onClose?.(event);
              return;
            }
        } catch (e) {
          console.warn("Malformed SSE event ignored:", jsonStr, e);
        }
      }
    }

    if (buffer.trim()) {
      const lines = buffer.split(/\r?\n/);
      let jsonStr = "";
      for (const line of lines) {
        const trimmed = line.trim();
        if (trimmed.startsWith("data: ")) {
          jsonStr += trimmed.slice(6).trim();
        }
      }
      if (jsonStr) {
        try {
          const event: ChatStreamEvent = JSON.parse(jsonStr);
          switch (event.type) {
            case "metadata":
              callbacks.onMetadata?.(event);
              break;
            case "sources":
              callbacks.onSources?.(event);
              break;
            case "token":
              callbacks.onToken?.(event);
              break;
            case "done":
              callbacks.onDone?.(event);
              break;
            case "error":
              callbacks.onError?.(event);
              return;
            case "close":
              callbacks.onClose?.(event);
              return;
          }
        } catch (e) {
          console.warn("Malformed SSE event ignored:", jsonStr, e);
        }
      }
    }
  } catch (err: unknown) {
    if ((err as { name?: string })?.name === "AbortError") {
      callbacks.onClose?.({ type: "close" });
      return;
    }
    callbacks.onError?.(err instanceof Error ? err : new Error(String(err)));
  } finally {
    reader.releaseLock();
    callbacks.onClose?.({ type: "close" });
  }
}
