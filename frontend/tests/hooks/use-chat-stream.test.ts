import { renderHook, act } from "@testing-library/react";
import { describe, it, expect, vi, beforeEach } from "vitest";
import { useChatStream } from "../../hooks/use-chat-stream";
import * as chatApi from "../../services/chat-api";
import { ConversationMessage } from "../../types/chat";

vi.mock("../../services/chat-api", () => ({
  streamChatMessage: vi.fn(),
}));

describe("useChatStream", () => {
  const workspaceId = "ws-1";
  const conversationId = "conv-1";

  beforeEach(() => {
    vi.clearAllMocks();
  });

  it("handles successful stream: pending -> streaming -> completed", async () => {
    const createdMsgs: ConversationMessage[] = [];
    const updatedMsgs: Record<string, ConversationMessage> = {};

    const onMessageCreated = vi.fn((msg: ConversationMessage) => {
      createdMsgs.push(msg);
      updatedMsgs[msg.id] = msg;
    });

    const onMessageUpdated = vi.fn((id: string, updater: (prev: ConversationMessage) => ConversationMessage) => {
      if (updatedMsgs[id]) {
        updatedMsgs[id] = updater(updatedMsgs[id]);
      }
    });

    vi.mocked(chatApi.streamChatMessage).mockImplementation(async (wsId, convId, params, callbacks) => {
      callbacks.onMetadata?.({ type: "metadata", conversation_id: convId, user_message_id: "u-1" });
      callbacks.onSources?.({ type: "sources", sources: [], context_used: false, source_count: 0 });
      callbacks.onToken?.({ type: "token", content: "Hello" });
      callbacks.onToken?.({ type: "token", content: " World" });
      callbacks.onDone?.({ type: "done", assistant_message_id: "asst-1", generation_time_ms: 100 });
      callbacks.onClose?.({ type: "close" });
    });

    const { result } = renderHook(() =>
      useChatStream(workspaceId, conversationId, onMessageCreated, onMessageUpdated)
    );

    await act(async () => {
      await result.current.sendMessage("Hi there");
    });

    expect(onMessageCreated).toHaveBeenCalledTimes(2); // user msg + temp assistant msg
    const userMsg = createdMsgs[0];
    const asstMsg = createdMsgs[1];

    expect(userMsg.role).toBe("user");
    expect(userMsg.content).toBe("Hi there");
    expect(userMsg.status).toBe("completed");

    expect(asstMsg.role).toBe("assistant");
    expect(asstMsg.status).toBe("pending");

    const finalAsstMsg = updatedMsgs[asstMsg.id];
    expect(finalAsstMsg.content).toBe("Hello World");
    expect(finalAsstMsg.status).toBe("completed");
    expect(finalAsstMsg.isStreaming).toBe(false);
  });

  it("handles error SSE event and sets error status on message", async () => {
    const createdMsgs: ConversationMessage[] = [];
    const updatedMsgs: Record<string, ConversationMessage> = {};

    const onMessageCreated = vi.fn((msg: ConversationMessage) => {
      createdMsgs.push(msg);
      updatedMsgs[msg.id] = msg;
    });

    const onMessageUpdated = vi.fn((id: string, updater: (prev: ConversationMessage) => ConversationMessage) => {
      if (updatedMsgs[id]) {
        updatedMsgs[id] = updater(updatedMsgs[id]);
      }
    });

    vi.mocked(chatApi.streamChatMessage).mockImplementation(async (wsId, convId, params, callbacks) => {
      callbacks.onError?.({ type: "error", code: "AI_RATE_LIMITED", message: "Rate limit exceeded" });
      callbacks.onClose?.({ type: "close" });
    });

    const { result } = renderHook(() =>
      useChatStream(workspaceId, conversationId, onMessageCreated, onMessageUpdated)
    );

    await act(async () => {
      await result.current.sendMessage("Hi");
    });

    const asstMsg = createdMsgs[1];
    const finalAsstMsg = updatedMsgs[asstMsg.id];

    expect(finalAsstMsg.status).toBe("error");
    expect(finalAsstMsg.content).toContain("quota is currently exhausted");
    expect(result.current.error).toContain("quota is currently exhausted");
  });

  it("handles retryMessage by reusing client_message_id and resetting state", async () => {
    const createdMsgs: ConversationMessage[] = [];
    const updatedMsgs: Record<string, ConversationMessage> = {};

    const onMessageCreated = vi.fn((msg: ConversationMessage) => {
      createdMsgs.push(msg);
      updatedMsgs[msg.id] = msg;
    });

    const onMessageUpdated = vi.fn((id: string, updater: (prev: ConversationMessage) => ConversationMessage) => {
      if (updatedMsgs[id]) {
        updatedMsgs[id] = updater(updatedMsgs[id]);
      }
    });

    // eslint-disable-next-line @typescript-eslint/no-explicit-any
    let passedParams: any = null;
    vi.mocked(chatApi.streamChatMessage).mockImplementation(async (wsId, convId, params, callbacks) => {
      passedParams = params;
      callbacks.onToken?.({ type: "token", content: "Success on retry" });
      callbacks.onDone?.({ type: "done", assistant_message_id: "asst-2", generation_time_ms: 50 });
      callbacks.onClose?.({ type: "close" });
    });

    const { result } = renderHook(() =>
      useChatStream(workspaceId, conversationId, onMessageCreated, onMessageUpdated)
    );

    const failedMsg: ConversationMessage = {
      id: "failed-asst-id",
      client_message_id: "original-client-id",
      conversation_id: conversationId,
      role: "assistant",
      content: "Error occurred",
      context_used: false,
      source_count: 0,
      sources: [],
      generation_time_ms: 0,
      created_at: new Date().toISOString(),
      status: "error",
      promptText: "Original question",
    };

    updatedMsgs[failedMsg.id] = failedMsg;

    await act(async () => {
      await result.current.retryMessage(failedMsg);
    });

    // When retrying, onMessageCreated should NOT be called again
    expect(onMessageCreated).not.toHaveBeenCalled();
    expect(passedParams.client_message_id).toBe("original-client-id");
    expect(passedParams.message).toBe("Original question");

    const retriedMsg = updatedMsgs[failedMsg.id];
    expect(retriedMsg.status).toBe("completed");
    expect(retriedMsg.content).toBe("Success on retry");
  });
});
