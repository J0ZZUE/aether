export interface User {
  id: string;
  email: string;
  full_name: string;
  is_active: boolean;
  is_super_admin: boolean;
  created_at: string;
}

export interface AuthResponse {
  user: User;
  csrf_token: string;
}

export interface Workspace {
  id: string;
  name: string;
  slug: string;
  description: string | null;
  created_by: string;
  created_at: string;
}

export interface Collection {
  id: string;
  workspace_id: string;
  folder_id: string | null;
  name: string;
  description: string | null;
  embedding_model: string;
  embedding_dim: number;
  created_at: string;
}

export interface Provider {
  id: string;
  workspace_id: string | null;
  name: string;
  kind: "ollama" | "openai_compatible" | "anthropic" | "gemini";
  base_url: string;
  api_key_masked: string | null;
  is_enabled: boolean;
  is_default_fallback: boolean;
  created_at: string;
}

export interface ModelConfig {
  id: string;
  provider_id: string;
  model_name: string;
  display_name: string;
  context_window: number;
  is_enabled: boolean;
}

export interface DocumentItem {
  id: string;
  workspace_id: string;
  collection_id: string;
  filename: string;
  content_type: string;
  size_bytes: number;
  status: string;
  active_version: number;
  error_detail: string | null;
  created_at: string;
}

export interface Citation {
  chunk_id: string;
  document_id: string;
  filename: string;
  page?: number | null;
  excerpt: string;
}

export interface Agent {
  id: string;
  workspace_id: string;
  name: string;
  description: string | null;
  system_prompt: string;
  prompt_version: number;
  allowed_tools: string[];
  memory_enabled: boolean;
  max_iterations: number;
}

export interface MemoryEntry {
  id: string;
  workspace_id: string;
  user_id: string;
  scope: string;
  key: string;
  content: string;
  is_active: boolean;
  created_at: string;
}

export interface Conversation {
  id: string;
  workspace_id: string;
  title: string;
  agent_id: string | null;
  created_at: string;
}

export interface Message {
  id: string;
  conversation_id: string;
  role: string;
  content: string;
  created_at: string;
}

export interface Quota {
  workspace_id: string;
  max_tokens_daily: number;
  max_tokens_monthly: number;
  max_cost_usd_monthly: number;
  fallback_to_local: boolean;
}

export interface UsageSummary {
  workspace_id: string;
  total_runs: number;
  tokens_in: number;
  tokens_out: number;
  total_cost_usd: number;
}

export interface RunTrace {
  id: string;
  model_name: string;
  provider_kind: string;
  status: string;
  tokens_in: number;
  tokens_out: number;
  cost_usd: number;
  latency_ms: number;
  created_at: string;
  citations: Array<{
    chunk_id: string;
    document_id: string;
    page_number: number | null;
    excerpt: string;
    score: number;
  }>;
}

export interface AuditLog {
  id: string;
  action: string;
  resource_type: string;
  resource_id: string | null;
  created_at: string;
}

export class ApiProblemError extends Error {
  status: number;
  title: string;
  requestId?: string;

  constructor(status: number, title: string, detail: string, requestId?: string) {
    super(detail);
    this.name = "ApiProblemError";
    this.status = status;
    this.title = title;
    this.requestId = requestId;
  }
}

export function readCsrfCookie(): string | null {
  const match = document.cookie.match(/(?:^|;\s*)aether_csrf=([^;]+)/);
  return match ? decodeURIComponent(match[1]) : null;
}

let inMemoryCsrf: string | null = null;
export function setCsrfToken(token: string | null): void {
  inMemoryCsrf = token;
}

export async function apiFetch<T>(path: string, options: RequestInit = {}): Promise<T> {
  const headers = new Headers(options.headers);
  const method = (options.method || "GET").toUpperCase();
  if (!(options.body instanceof FormData) && options.body && !headers.has("Content-Type")) {
    headers.set("Content-Type", "application/json");
  }
  if (["POST", "PUT", "PATCH", "DELETE"].includes(method)) {
    const csrf = inMemoryCsrf || readCsrfCookie();
    if (csrf) {
      headers.set("X-CSRF-Token", csrf);
    }
  }

  const res = await fetch(path, {
    ...options,
    headers,
    credentials: "include",
  });

  if (!res.ok) {
    let title = `Error HTTP ${res.status}`;
    let detail = "Ocurrió un error al procesar la solicitud.";
    let requestId: string | undefined;
    try {
      const data = (await res.json()) as {
        title?: string;
        detail?: string;
        request_id?: string;
      };
      if (data.title) title = data.title;
      if (data.detail) detail = data.detail;
      requestId = data.request_id;
    } catch {
      // respuesta no JSON
    }
    throw new ApiProblemError(res.status, title, detail, requestId);
  }

  if (res.status === 204) {
    return undefined as T;
  }
  return (await res.json()) as T;
}

export interface StreamCallbacks {
  onToken: (delta: string, runId: string) => void;
  onCitation: (citation: Citation) => void;
  onUsage: (usage: { tokens_in: number; tokens_out: number; latency_ms: number }) => void;
  onDone: (runId: string) => void;
  onCancelled: (runId: string) => void;
}

export async function streamRunSSE(
  workspaceId: string,
  payload: {
    conversation_id: string;
    prompt: string;
    use_rag: boolean;
    provider_id?: string | null;
    agent_id?: string | null;
  },
  callbacks: StreamCallbacks,
  signal: AbortSignal
): Promise<void> {
  const headers: Record<string, string> = { "Content-Type": "application/json" };
  const csrf = inMemoryCsrf || readCsrfCookie();
  if (csrf) headers["X-CSRF-Token"] = csrf;

  const res = await fetch(`/api/v1/workspaces/${workspaceId}/runs/stream`, {
    method: "POST",
    headers,
    credentials: "include",
    body: JSON.stringify(payload),
    signal,
  });

  if (!res.ok || !res.body) {
    let title = `Error HTTP ${res.status}`;
    let detail = "No se pudo iniciar la respuesta en streaming.";
    try {
      const data = (await res.json()) as { title?: string; detail?: string };
      if (data.title) title = data.title;
      if (data.detail) detail = data.detail;
    } catch {
      // ignore
    }
    throw new ApiProblemError(res.status, title, detail);
  }

  const reader = res.body.getReader();
  const decoder = new TextDecoder();
  let buffer = "";

  while (true) {
    const { done, value } = await reader.read();
    if (done) break;
    buffer += decoder.decode(value, { stream: true });
    const parts = buffer.split("\n\n");
    buffer = parts.pop() || "";

    for (const block of parts) {
      const eventMatch = block.match(/^event:\s*(.+)$/m);
      const dataMatch = block.match(/^data:\s*(.+)$/m);
      if (!eventMatch || !dataMatch) continue;
      const eventName = eventMatch[1].trim();
      const parsed = JSON.parse(dataMatch[1]) as Record<string, unknown>;

      if (eventName === "token") {
        callbacks.onToken(String(parsed.delta || ""), String(parsed.run_id || ""));
      } else if (eventName === "citation") {
        callbacks.onCitation(parsed as unknown as Citation);
      } else if (eventName === "usage") {
        callbacks.onUsage({
          tokens_in: Number(parsed.tokens_in || 0),
          tokens_out: Number(parsed.tokens_out || 0),
          latency_ms: Number(parsed.latency_ms || 0),
        });
      } else if (eventName === "cancelled") {
        callbacks.onCancelled(String(parsed.run_id || ""));
      } else if (eventName === "done") {
        callbacks.onDone(String(parsed.run_id || ""));
      }
    }
  }
}
