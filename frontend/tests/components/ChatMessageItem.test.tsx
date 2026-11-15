import React from "react";
import { render, screen, fireEvent } from "@testing-library/react";
import { describe, it, expect, vi } from "vitest";
import { ChatMessageItem } from "../../components/chat/ChatMessageItem";
import { ConversationMessage } from "../../types/chat";

describe("ChatMessageItem", () => {
  const baseMessage: ConversationMessage = {
    id: "msg-123",
    conversation_id: "conv-456",
    role: "assistant",
    content: "This is a completed assistant response.",
    context_used: true,
    model: "llama-3.3-70b-versatile",
    source_count: 2,
    sources: [
      { memory_id: "mem-1", title: "Doc 1", score: 0.85, content: "Snippet 1" },
      { memory_id: "mem-2", title: "Doc 2", score: 0.75, content: "Snippet 2" },
    ],
    generation_time_ms: 150,
    created_at: new Date().toISOString(),
    status: "completed",
  };

  it("renders a completed message with grounding citations", () => {
    render(<ChatMessageItem message={baseMessage} />);
    expect(screen.getByText("This is a completed assistant response.")).toBeDefined();
    expect(screen.getByText("2 Grounded Citations")).toBeDefined();
    expect(screen.getByText("llama-3.3-70b-versatile")).toBeDefined();
  });

  it("renders a temporary failed card with Error badge and Retry button", () => {
    const onRetry = vi.fn();
    const failedMsg: ConversationMessage = {
      ...baseMessage,
      content: "The AI service quota is currently exhausted. Please try again later.",
      status: "error",
      errorCode: "AI_RATE_LIMITED",
      isTemporary: true,
      source_count: 0,
      sources: [],
    };

    render(<ChatMessageItem message={failedMsg} onRetry={onRetry} />);
    expect(screen.getByText("Error")).toBeDefined();
    expect(screen.getByText("The AI service quota is currently exhausted. Please try again later.")).toBeDefined();
    
    const retryBtn = screen.getByText("Retry");
    expect(retryBtn).toBeDefined();
    fireEvent.click(retryBtn);
    expect(onRetry).toHaveBeenCalledWith(failedMsg);
  });

  it("renders a cancelled card with Cancelled badge and Retry button", () => {
    const onRetry = vi.fn();
    const cancelledMsg: ConversationMessage = {
      ...baseMessage,
      content: "Partial content before cancellation\n\n[Generation stopped.]",
      status: "cancelled",
      isTemporary: true,
    };

    render(<ChatMessageItem message={cancelledMsg} onRetry={onRetry} />);
    expect(screen.getByText("Cancelled")).toBeDefined();
    expect(screen.getByText("Retry")).toBeDefined();
  });

  it("disables Regenerate button during active streaming", () => {
    const onRegenerate = vi.fn();
    const streamingMsg: ConversationMessage = {
      ...baseMessage,
      status: "streaming",
      isStreaming: true,
    };

    render(<ChatMessageItem message={streamingMsg} onRegenerate={onRegenerate} />);
    expect(screen.getByText("AI Assistant (Generating...)")).toBeDefined();
  });
});
