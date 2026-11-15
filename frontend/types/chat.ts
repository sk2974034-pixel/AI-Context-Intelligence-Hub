export type ConversationRole = "user" | "assistant" | "system";

export type MessageFeedbackValue = "helpful" | "not_helpful";

export interface MessageFeedback {
  id: string;
  message_id: string;
  user_id: string;
  value: MessageFeedbackValue;
  comment?: string | null;
  created_at: string;
  updated_at: string;
}

export interface ConversationMessageSource {
  memory_id?: string;
  title?: string;
  document_name?: string;
  chunk_id?: string;
  chunk_index?: number;
  score?: number;
  similarity?: number;
  content?: string;
  content_snippet?: string;
}

export type MessageStatus =
  | "pending"
  | "streaming"
  | "completed"
  | "error"
  | "cancelled";

export interface ConversationMessage {
  id: string;
  conversation_id: string;
  role: ConversationRole;
  content: string;
  context_used: boolean;
  model?: string | null;
  source_count: number;
  sources: ConversationMessageSource[];
  generation_time_ms: number;
  replaces_message_id?: string | null;
  error_code?: string | null;
  errorCode?: string | null;
  created_at: string;
  feedback?: MessageFeedback | null;
  status?: MessageStatus;
  isStreaming?: boolean;
  isTemporary?: boolean;
  client_message_id?: string;
  promptText?: string;
}

export interface Conversation {
  id: string;
  workspace_id: string;
  title: string;
  user_id: string;
  is_active: boolean;
  message_count: number;
  created_at: string;
  updated_at: string;
}

export interface ConversationListResponse {
  items: Conversation[];
  total: number;
  limit: number;
  offset: number;
}

export interface ConversationSummary {
  id: string;
  conversation_id: string;
  summary: string;
  covered_message_count: number;
  created_at: string;
}

export interface ConversationSearchItem {
  conversation_id: string;
  conversation_title: string;
  matching_message_id?: string | null;
  matching_message_preview: string;
  message_role?: string | null;
  match_type: "title" | "message";
  created_at: string;
}

export interface ConversationSearchResponse {
  items: ConversationSearchItem[];
  total: number;
}

export interface DocumentCitationStat {
  memory_id: string;
  title: string;
  citation_count: number;
}

export interface ChatAnalytics {
  conversation_count: number;
  message_count: number;
  user_message_count: number;
  assistant_message_count: number;
  average_generation_time_ms: number;
  context_used_rate: number;
  no_context_rate: number;
  average_source_count: number;
  helpful_feedback_count: number;
  not_helpful_feedback_count: number;
  top_documents: DocumentCitationStat[];
}

export interface StreamMetadataEvent {
  type: "metadata";
  conversation_id: string;
  user_message_id: string;
  title?: string;
}

export interface StreamSourcesEvent {
  type: "sources";
  sources: ConversationMessageSource[];
  context_used: boolean;
  source_count: number;
}

export interface StreamTokenEvent {
  type: "token";
  content: string;
}

export interface StreamDoneEvent {
  type: "done";
  assistant_message_id: string;
  generation_time_ms: number;
  model?: string;
}

export interface StreamErrorEvent {
  type: "error";
  code: string;
  message?: string;
  error?: string;
}

export interface StreamCloseEvent {
  type: "close";
}

export type ChatStreamEvent =
  | StreamMetadataEvent
  | StreamSourcesEvent
  | StreamTokenEvent
  | StreamDoneEvent
  | StreamErrorEvent
  | StreamCloseEvent;
