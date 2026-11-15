export function getApiBaseUrl(): string {
  if (typeof window !== "undefined") {
    // Running in the browser
    return process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000/api/v1";
  }
  // Running on the server inside Docker
  return process.env.INTERNAL_API_URL || process.env.API_URL || "http://backend:8000/api/v1";
}

export const API_URL = "http://localhost:8000/api/v1";

export interface User {
  id: string;
  full_name: string;
  email: string;
  is_active: boolean;
  created_at: string;
}

export type WorkspaceRole = "admin" | "editor" | "viewer";

export interface Workspace {
  id: string;
  name: string;
  description: string | null;
  owner_id: string;
  created_at: string;
  role: WorkspaceRole;
}

export interface WorkspaceMember {
  id: string;
  user: User;
  role: WorkspaceRole;
  joined_at: string;
}

export interface HealthResponse {
  status: string;
  database: string;
  qdrant: string;
  embeddings?: {
    model: string;
    dimension: number;
    warmed_up: boolean;
  };
  timestamp: string;
}

export interface AIHealthResponse {
  status: string;
  provider: string;
  model: string;
  latency_ms?: number;
  error_code?: string;
  message?: string;
}

interface AuthResponse {
  message: string;
  user: User;
}

interface ErrorPayload {
  detail?: string | Array<{ msg: string }>;
}

export class ApiError extends Error {
  constructor(
    message: string,
    public readonly status: number,
  ) {
    super(message);
  }
}

export async function apiFetch<T>(
  path: string,
  options: RequestInit = {},
): Promise<T> {
  const headers = new Headers(options.headers);
  if (options.body && !(options.body instanceof FormData)) {
    headers.set("Content-Type", "application/json");
  }

  const baseUrl = getApiBaseUrl();
  let response: Response;
  try {
    response = await fetch(`${baseUrl}${path}`, {
      ...options,
      headers,
      credentials: "include",
      cache: "no-store",
    });
  } catch {
    throw new ApiError(
      "Unable to reach the API server. Please check your network connection or verify that the backend is running.",
      0,
    );
  }

  if (!response.ok) {
    const payload = (await response.json().catch(() => ({}))) as ErrorPayload;
    let message = "";
    if (Array.isArray(payload.detail)) {
      message = payload.detail.map((issue) => issue.msg).join(". ");
    } else if (typeof payload.detail === "string") {
      message = payload.detail;
    }

    if (!message) {
      if (response.status === 401) message = "Unable to sign in. Please check your email and password.";
      else if (response.status === 403) message = "You do not have permission to perform this action.";
      else if (response.status === 404) message = "The requested resource was not found.";
      else if (response.status === 409) message = "A conflict occurred with an existing resource.";
      else if (response.status === 422) message = "Validation error. Please check your input fields.";
      else if (response.status >= 500) message = "Something went wrong on the server. Please try again.";
      else message = `Request failed (${response.status})`;
    }

    throw new ApiError(message, response.status);
  }

  if (response.status === 204) return undefined as T;
  return response.json() as Promise<T>;
}

// -------------------------------------------------------------
// System Health
// -------------------------------------------------------------
export const getSystemHealth = () => apiFetch<HealthResponse>("/health");
export const getAIHealth = () => apiFetch<AIHealthResponse>("/health/ai");

// -------------------------------------------------------------
// Authentication
// -------------------------------------------------------------
export const register = (data: {
  full_name: string;
  email: string;
  password: string;
}) =>
  apiFetch<AuthResponse>("/auth/register", {
    method: "POST",
    body: JSON.stringify(data),
  });

export const login = (data: { email: string; password: string }) =>
  apiFetch<AuthResponse>("/auth/login", {
    method: "POST",
    body: JSON.stringify(data),
  });

export const logout = () =>
  apiFetch<{ message: string }>("/auth/logout", { method: "POST" });

export const getCurrentUser = () => apiFetch<User>("/auth/me");

// -------------------------------------------------------------
// Workspaces
// -------------------------------------------------------------
export const createWorkspace = (data: {
  name: string;
  description?: string;
}) =>
  apiFetch<Workspace>("/workspaces", {
    method: "POST",
    body: JSON.stringify(data),
  });

export const getWorkspaces = () => apiFetch<Workspace[]>("/workspaces");

export const getWorkspace = (workspaceId: string) =>
  apiFetch<Workspace>(`/workspaces/${workspaceId}`);

export const updateWorkspace = (
  workspaceId: string,
  data: { name?: string; description?: string },
) =>
  apiFetch<Workspace>(`/workspaces/${workspaceId}`, {
    method: "PATCH",
    body: JSON.stringify(data),
  });

export const deleteWorkspace = (workspaceId: string) =>
  apiFetch<void>(`/workspaces/${workspaceId}`, {
    method: "DELETE",
  });

export const getWorkspaceMembers = (workspaceId: string) =>
  apiFetch<WorkspaceMember[]>(`/workspaces/${workspaceId}/members`);

export const addWorkspaceMember = (
  workspaceId: string,
  data: { email: string; role: WorkspaceRole },
) =>
  apiFetch<WorkspaceMember>(`/workspaces/${workspaceId}/members`, {
    method: "POST",
    body: JSON.stringify(data),
  });

export const updateWorkspaceMemberRole = (
  workspaceId: string,
  userId: string,
  role: WorkspaceRole,
) =>
  apiFetch<WorkspaceMember>(`/workspaces/${workspaceId}/members/${userId}`, {
    method: "PATCH",
    body: JSON.stringify({ role }),
  });

export const removeWorkspaceMember = (workspaceId: string, userId: string) =>
  apiFetch<void>(`/workspaces/${workspaceId}/members/${userId}`, {
    method: "DELETE",
  });

// -------------------------------------------------------------
// Knowledge & Memory Management
// -------------------------------------------------------------
export interface Memory {
  id: string;
  workspace_id: string;
  title: string;
  content: string;
  memory_type: string;
  source: string;
  tags: string[];
  embedding_status: "pending" | "processing" | "completed" | "failed" | string;
  file_path?: string | null;
  metadata?: Record<string, unknown>;
  created_at: string;
  updated_at?: string;
  created_by?: string;
}

export interface MemoryListResponse {
  items: Memory[];
  total: number;
  page: number;
  page_size: number;
  total_pages: number;
}

export interface UploadResponse {
  memory_id: string;
  filename: string;
  content_type: string;
  size_bytes: number;
  chunks_created: number;
  chunk_count: number;
  embedding_status: string;
}

export interface ChunkItem {
  id: string;
  memory_id: string;
  workspace_id: string;
  chunk_index: number;
  content: string;
  created_at: string;
  vector_id?: string | null;
  vector_dimensions?: number | null;
}

export const getMemories = (workspaceId: string, page = 1, pageSize = 50) =>
  apiFetch<MemoryListResponse>(
    `/workspaces/${workspaceId}/memories?page=${page}&page_size=${pageSize}`,
  );

export const uploadDocument = async (
  workspaceId: string,
  file: File,
): Promise<UploadResponse> => {
  const formData = new FormData();
  formData.append("file", file);
  const baseUrl = getApiBaseUrl();
  const response = await fetch(`${baseUrl}/workspaces/${workspaceId}/ai/upload`, {
    method: "POST",
    body: formData,
    credentials: "include",
  });
  if (!response.ok) {
    const err = await response.json().catch(() => ({}));
    let msg = err.detail || "Upload failed";
    if (typeof msg !== "string") msg = JSON.stringify(msg);
    throw new ApiError(msg, response.status);
  }
  return response.json();
};

export const uploadText = (
  workspaceId: string,
  data: {
    title: string;
    content: string;
    source?: string;
    tags?: string[];
  },
) =>
  apiFetch<UploadResponse>(`/workspaces/${workspaceId}/ai/upload/text`, {
    method: "POST",
    body: JSON.stringify({
      title: data.title,
      text: data.content,
      content: data.content,
      source: data.source || "manual",
      tags: data.tags || [],
    }),
  });

export const deleteMemory = (workspaceId: string, memoryId: string) =>
  apiFetch<void>(`/workspaces/${workspaceId}/memories/${memoryId}`, {
    method: "DELETE",
  });

export const rebuildEmbeddings = (workspaceId: string) =>
  apiFetch<{ message: string; queued_count: number }>(
    `/workspaces/${workspaceId}/ai/embeddings/rebuild`,
    { method: "POST" },
  );

export const listChunks = (
  workspaceId: string,
  memoryId?: string,
  limit = 200,
) =>
  apiFetch<ChunkItem[]>(
    `/workspaces/${workspaceId}/ai/chunks?${memoryId ? `memory_id=${memoryId}&` : ""}limit=${limit}`,
  );

export const getChunkDetail = (workspaceId: string, chunkId: string) =>
  apiFetch<ChunkItem>(`/workspaces/${workspaceId}/ai/chunks/${chunkId}`);

export const deleteChunk = (workspaceId: string, chunkId: string) =>
  apiFetch<void>(`/workspaces/${workspaceId}/ai/chunks/${chunkId}`, {
    method: "DELETE",
  });

// -------------------------------------------------------------
// Semantic Search
// -------------------------------------------------------------
export interface SearchResultChunk {
  chunk_id: string;
  memory_id: string;
  content: string;
  score: number;
  highlighted_text?: string;
}

export interface SearchMemoryResult {
  memory_id: string;
  title: string;
  source: string;
  best_score: number;
  matched_chunks: SearchResultChunk[];
}

export const searchSemantic = (
  workspaceId: string,
  data: {
    query: string;
    limit?: number;
    similarity_threshold?: number;
    hybrid?: boolean;
  },
) =>
  apiFetch<SearchMemoryResult[]>(
    `/workspaces/${workspaceId}/ai/semantic-search`,
    {
      method: "POST",
      body: JSON.stringify({
        query: data.query,
        limit: data.limit ?? 10,
        similarity_threshold: data.similarity_threshold ?? 0.2,
        hybrid: data.hybrid ?? true,
      }),
    },
  );

// -------------------------------------------------------------
// Conversations & Analytics
// -------------------------------------------------------------
export interface ConversationItem {
  id: string;
  workspace_id: string;
  created_by: string;
  title: string;
  created_at: string;
  updated_at: string;
  last_message_at?: string | null;
  message_count?: number;
}

export interface ConversationListPayload {
  items: ConversationItem[];
  total: number;
  limit: number;
  offset: number;
}

export const getConversationsList = (
  workspaceId: string,
  limit = 50,
  offset = 0,
) =>
  apiFetch<ConversationListPayload>(
    `/workspaces/${workspaceId}/conversations?limit=${limit}&offset=${offset}`,
  );

export interface TopDocumentStat {
  memory_id: string;
  title: string;
  citation_count: number;
}

export interface WorkspaceChatAnalytics {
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
  top_documents: TopDocumentStat[];
}

export const getWorkspaceChatAnalytics = (workspaceId: string) =>
  apiFetch<WorkspaceChatAnalytics>(
    `/workspaces/${workspaceId}/analytics/chat?all=true`,
  );
