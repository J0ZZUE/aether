import { useRef, useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import {
  Activity,
  BookOpen,
  Download,
  MessageSquare,
  Plus,
  Send,
  Sparkles,
  Square,
  Trash2,
} from "lucide-react";
import {
  apiFetch,
  ApiProblemError,
  streamRunSSE,
  type Agent,
  type Citation,
  type Conversation,
  type Message,
  type Provider,
  type RunTrace,
} from "../lib/api";
import { useAppStore } from "../store/useAppStore";
import { AetherLogo } from "../components/AetherLogo";
import { MarkdownMessage } from "../components/MarkdownMessage";
import { StatusState } from "../components/StatusState";

const PROMPT_STARTERS = [
  "Resume la arquitectura de seguridad del espacio",
  "¿Cómo se configura Valkey 8 y pgvector?",
];

export function ChatPage() {
  const wsId = useAppStore((s) => s.activeWorkspaceId);
  const queryClient = useQueryClient();
  const [selectedConvId, setSelectedConvId] = useState<string | null>(null);
  const [selectedProviderId, setSelectedProviderId] = useState<string>("");
  const [selectedAgentId, setSelectedAgentId] = useState<string>("");
  const [sideTab, setSideTab] = useState<"citations" | "traces">("citations");
  const [highlightedIdx, setHighlightedIdx] = useState<number | null>(null);
  const [prompt, setPrompt] = useState("");
  const [useRag, setUseRag] = useState(true);
  const [streamingText, setStreamingText] = useState("");
  const [activeRunId, setActiveRunId] = useState<string | null>(null);
  const [citations, setCitations] = useState<Citation[]>([]);
  const [lastUsage, setLastUsage] = useState<{
    tokens_in: number;
    tokens_out: number;
    latency_ms: number;
  } | null>(null);
  const [error, setError] = useState<string | null>(null);
  const abortRef = useRef<AbortController | null>(null);

  const convsQuery = useQuery<Conversation[]>({
    queryKey: ["conversations", wsId],
    enabled: Boolean(wsId),
    queryFn: () => apiFetch<Conversation[]>(`/api/v1/workspaces/${wsId}/conversations`),
  });

  const providersQuery = useQuery<Provider[]>({
    queryKey: ["providers", wsId],
    enabled: Boolean(wsId),
    queryFn: () => apiFetch<Provider[]>(`/api/v1/workspaces/${wsId}/providers`),
  });

  const agentsQuery = useQuery<Agent[]>({
    queryKey: ["agents", wsId],
    enabled: Boolean(wsId),
    queryFn: () => apiFetch<Agent[]>(`/api/v1/workspaces/${wsId}/agents`),
  });

  const convs = convsQuery.data || [];
  const convId = selectedConvId || convs[0]?.id || null;

  const messagesQuery = useQuery<Message[]>({
    queryKey: ["messages", wsId, convId],
    enabled: Boolean(wsId && convId),
    queryFn: () =>
      apiFetch<Message[]>(`/api/v1/workspaces/${wsId}/conversations/${convId}/messages`),
  });

  const runsQuery = useQuery<RunTrace[]>({
    queryKey: ["runs", wsId, convId],
    enabled: Boolean(wsId && convId),
    queryFn: () => apiFetch<RunTrace[]>(`/api/v1/workspaces/${wsId}/conversations/${convId}/runs`),
  });

  const createConv = useMutation({
    mutationFn: () =>
      apiFetch<Conversation>(`/api/v1/workspaces/${wsId}/conversations`, {
        method: "POST",
        body: JSON.stringify({ title: `Conversación ${convs.length + 1}` }),
      }),
    onSuccess: (c) => {
      queryClient.invalidateQueries({ queryKey: ["conversations", wsId] });
      setSelectedConvId(c.id);
    },
  });

  const deleteConv = useMutation({
    mutationFn: (id: string) =>
      apiFetch<void>(`/api/v1/workspaces/${wsId}/conversations/${id}`, { method: "DELETE" }),
    onSuccess: () => {
      setSelectedConvId(null);
      queryClient.invalidateQueries({ queryKey: ["conversations", wsId] });
    },
  });

  const handleExportMd = () => {
    const title = convs.find((c) => c.id === convId)?.title || "conversacion";
    const md = [
      `# ${title}`,
      "",
      ...(messagesQuery.data || []).map(
        (m) => `### ${m.role === "user" ? "Usuario" : "Aether"}\n\n${m.content}\n`
      ),
    ].join("\n");
    const blob = new Blob([md], { type: "text/markdown;charset=utf-8" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `${title.toLowerCase().replace(/\s+/g, "-")}.md`;
    a.click();
    URL.revokeObjectURL(url);
  };

  const handleSend = async (customPrompt?: string) => {
    const textToSend = (customPrompt ?? prompt).trim();
    if (!wsId || !convId || !textToSend) return;
    setError(null);
    setStreamingText("");
    setCitations([]);
    setHighlightedIdx(null);
    setLastUsage(null);
    const controller = new AbortController();
    abortRef.current = controller;
    setPrompt("");

    try {
      await streamRunSSE(
        wsId,
        {
          conversation_id: convId,
          prompt: textToSend,
          use_rag: useRag,
          provider_id: selectedProviderId || null,
          agent_id: selectedAgentId || null,
        },
        {
          onToken: (delta, runId) => {
            setActiveRunId(runId);
            setStreamingText((prev) => prev + delta);
          },
          onCitation: (cit) => setCitations((prev) => [...prev, cit]),
          onUsage: (u) => setLastUsage(u),
          onCancelled: () => setActiveRunId(null),
          onDone: () => {
            setActiveRunId(null);
            setStreamingText("");
            queryClient.invalidateQueries({ queryKey: ["messages", wsId, convId] });
            queryClient.invalidateQueries({ queryKey: ["runs", wsId, convId] });
          },
        },
        controller.signal
      );
    } catch (err) {
      setActiveRunId(null);
      if (err instanceof ApiProblemError) {
        setError(`${err.title}: ${err.message}`);
      } else if ((err as Error).name !== "AbortError") {
        setError("Error durante el streaming de respuesta.");
      }
    } finally {
      abortRef.current = null;
    }
  };

  const handleCancel = async () => {
    abortRef.current?.abort();
    if (wsId && activeRunId) {
      await apiFetch(`/api/v1/workspaces/${wsId}/runs/${activeRunId}/cancel`, {
        method: "POST",
      }).catch(() => {});
    }
    setActiveRunId(null);
  };

  if (!wsId) {
    return <StatusState kind="loading" title="Cargando espacio de trabajo…" />;
  }

  return (
    <div className="grid grid-cols-1 lg:grid-cols-12 gap-5">
      <section className="lg:col-span-3 space-y-3">
        <div className="flex items-center justify-between">
          <h2 className="text-xs font-semibold uppercase tracking-wider" style={{ color: "var(--text-secondary)" }}>
            Conversaciones ({convs.length})
          </h2>
          <button
            type="button"
            onClick={() => createConv.mutate()}
            className="aether-btn-primary inline-flex items-center gap-1 px-2.5 py-1 rounded-lg text-xs font-semibold cursor-pointer"
          >
            <Plus size={13} /> Nueva
          </button>
        </div>

        {convsQuery.isLoading && <StatusState kind="loading" title="Cargando chats…" />}
        {!convsQuery.isLoading && convs.length === 0 && (
          <StatusState
            kind="empty"
            title="Sin conversaciones"
            description="Crea tu primer chat para consultar tus documentos con RAG."
            actionLabel="Crear chat"
            onAction={() => createConv.mutate()}
          />
        )}
        <div className="space-y-1.5">
          {convs.map((c) => (
            <div key={c.id} className="flex items-center gap-1">
              <button
                type="button"
                onClick={() => setSelectedConvId(c.id)}
                className="aether-card flex-1 text-left px-3 py-2.5 rounded-xl text-xs font-medium cursor-pointer flex items-center gap-2 min-w-0"
                style={{
                  borderColor: c.id === convId ? "var(--accent)" : "var(--border-subtle)",
                  backgroundColor: c.id === convId ? "var(--accent-soft)" : "var(--bg-surface)",
                  color: c.id === convId ? "var(--accent)" : "var(--text-primary)",
                }}
              >
                <MessageSquare size={13} className="shrink-0" />
                <span className="truncate">{c.title}</span>
              </button>
              {c.id === convId && (
                <button
                  type="button"
                  aria-label="Eliminar conversación"
                  onClick={() => deleteConv.mutate(c.id)}
                  className="p-2 rounded-lg cursor-pointer hover:opacity-80"
                  style={{ color: "var(--text-secondary)" }}
                >
                  <Trash2 size={13} />
                </button>
              )}
            </div>
          ))}
        </div>
      </section>

      <section className="lg:col-span-6 aether-card flex flex-col rounded-2xl p-4 min-h-[540px]">
        <div className="flex flex-wrap items-center justify-between gap-2 pb-3 mb-3 border-b" style={{ borderColor: "var(--border-subtle)" }}>
          <div className="flex items-center gap-2 min-w-0">
            <Sparkles size={14} style={{ color: "var(--accent)" }} />
            <span className="text-xs font-semibold truncate">
              {convs.find((c) => c.id === convId)?.title || "Canal RAG"}
            </span>
          </div>
          <div className="flex items-center gap-1.5">
            <select
              aria-label="Seleccionar proveedor"
              value={selectedProviderId}
              onChange={(e) => setSelectedProviderId(e.target.value)}
              className="aether-input rounded-lg px-2 py-1 text-[11px]"
            >
              <option value="">Motor local</option>
              {(providersQuery.data || []).map((p) => (
                <option key={p.id} value={p.id}>
                  {p.name}
                </option>
              ))}
            </select>
            <select
              aria-label="Seleccionar agente"
              value={selectedAgentId}
              onChange={(e) => setSelectedAgentId(e.target.value)}
              className="aether-input rounded-lg px-2 py-1 text-[11px]"
            >
              <option value="">Sin agente</option>
              {(agentsQuery.data || []).map((a) => (
                <option key={a.id} value={a.id}>
                  {a.name}
                </option>
              ))}
            </select>
            {convId && (
              <button
                type="button"
                aria-label="Exportar Markdown"
                onClick={handleExportMd}
                className="aether-btn-ghost p-1.5 rounded-lg cursor-pointer"
              >
                <Download size={12} />
              </button>
            )}
          </div>
        </div>

        <div className="flex-1 space-y-3 overflow-y-auto mb-4">
          {!convId && (
            <StatusState
              kind="empty"
              title="Selecciona o crea una conversación"
              description="Las respuestas generadas incluyen referencias verificables del espacio."
            />
          )}
          {messagesQuery.data?.map((m) => (
            <div
              key={m.id}
              className="rounded-2xl px-4 py-3 text-sm"
              style={{
                backgroundColor: m.role === "user" ? "var(--bg-subtle)" : "var(--bg-elevated)",
                border: `1px solid ${m.role === "assistant" ? "var(--border-subtle)" : "transparent"}`,
              }}
            >
              <div className="flex items-center gap-2 mb-1.5">
                {m.role === "assistant" && <AetherLogo size={16} />}
                <span className="text-[11px] font-semibold" style={{ color: m.role === "assistant" ? "var(--accent)" : "var(--text-secondary)" }}>
                  {m.role === "user" ? "Tú" : "Aether"}
                </span>
              </div>
              {m.role === "assistant" ? (
                <MarkdownMessage
                  content={m.content}
                  onCiteClick={(idx) => {
                    setSideTab("citations");
                    setHighlightedIdx(idx);
                  }}
                />
              ) : (
                <p className="whitespace-pre-wrap leading-relaxed">{m.content}</p>
              )}
            </div>
          ))}
          {streamingText && (
            <div className="rounded-2xl px-4 py-3 text-sm border" style={{ borderColor: "var(--accent)", backgroundColor: "var(--accent-soft)" }}>
              <div className="flex items-center gap-2 mb-1">
                <span className="w-2 h-2 rounded-full aether-pulse" style={{ backgroundColor: "var(--accent)" }} />
                <span className="text-[11px] font-semibold" style={{ color: "var(--accent)" }}>
                  Transmitiendo en vivo…
                </span>
              </div>
              <MarkdownMessage content={streamingText} />
            </div>
          )}
          {error && <StatusState kind="error" title="Error en la ejecución" description={error} />}
        </div>

        {convId && (
          <div className="flex flex-wrap gap-1.5 mb-2.5">
            {PROMPT_STARTERS.map((starter) => (
              <button
                key={starter}
                type="button"
                onClick={() => handleSend(starter)}
                className="aether-btn-ghost px-2.5 py-1 rounded-full text-[11px] cursor-pointer"
              >
                {starter}
              </button>
            ))}
          </div>
        )}

        <div className="space-y-2">
          <div className="flex items-center justify-between text-xs" style={{ color: "var(--text-secondary)" }}>
            <label className="inline-flex items-center gap-2 cursor-pointer">
              <input type="checkbox" checked={useRag} onChange={(e) => setUseRag(e.target.checked)} />
              Usar RAG híbrido (RRF)
            </label>
            <span className="text-[11px] font-mono tabular-nums">
              {lastUsage ? `${lastUsage.tokens_in + lastUsage.tokens_out} tok · ${lastUsage.latency_ms} ms` : "Verifica siempre las citas fuente."}
            </span>
          </div>
          <div className="flex gap-2">
            <input
              type="text"
              value={prompt}
              disabled={!convId}
              onChange={(e) => setPrompt(e.target.value)}
              onKeyDown={(e) => {
                if (e.key === "Enter" && !e.shiftKey) {
                  e.preventDefault();
                  handleSend();
                }
              }}
              placeholder="Escribe tu consulta…"
              className="aether-input flex-1 rounded-xl px-3.5 py-2 text-sm"
            />
            {activeRunId ? (
              <button
                type="button"
                onClick={handleCancel}
                className="inline-flex items-center gap-1.5 px-4 py-2 rounded-xl text-xs font-semibold cursor-pointer"
                style={{ backgroundColor: "var(--status-error)", color: "#fff" }}
              >
                <Square size={12} /> Cancelar
              </button>
            ) : (
              <button
                type="button"
                disabled={!convId || !prompt.trim()}
                onClick={() => handleSend()}
                className="aether-btn-primary inline-flex items-center gap-1.5 px-4 py-2 rounded-xl text-xs font-semibold cursor-pointer disabled:opacity-50"
              >
                <Send size={13} /> Enviar
              </button>
            )}
          </div>
        </div>
      </section>

      <aside className="lg:col-span-3 space-y-3">
        <div
          role="tablist"
          className="grid grid-cols-2 p-1 rounded-xl"
          style={{ backgroundColor: "var(--bg-subtle)" }}
        >
          <button
            type="button"
            role="tab"
            aria-selected={sideTab === "citations"}
            onClick={() => setSideTab("citations")}
            className="flex items-center justify-center gap-1.5 py-1.5 rounded-lg text-[11px] font-semibold cursor-pointer"
            style={{
              backgroundColor: sideTab === "citations" ? "var(--bg-surface)" : "transparent",
              color: sideTab === "citations" ? "var(--accent)" : "var(--text-secondary)",
            }}
          >
            <BookOpen size={12} /> Citas ({citations.length})
          </button>
          <button
            type="button"
            role="tab"
            aria-selected={sideTab === "traces"}
            onClick={() => setSideTab("traces")}
            className="flex items-center justify-center gap-1.5 py-1.5 rounded-lg text-[11px] font-semibold cursor-pointer"
            style={{
              backgroundColor: sideTab === "traces" ? "var(--bg-surface)" : "transparent",
              color: sideTab === "traces" ? "var(--accent)" : "var(--text-secondary)",
            }}
          >
            <Activity size={12} /> Trazas ({runsQuery.data?.length || 0})
          </button>
        </div>

        {sideTab === "citations" ? (
          citations.length === 0 ? (
            <StatusState
              kind="empty"
              title="Sin citas en este turno"
              description="Envía una consulta con RAG activo para ver las fuentes verificadas."
            />
          ) : (
            <div className="space-y-2.5">
              {citations.map((c, idx) => (
                <div
                  key={c.chunk_id}
                  className="aether-card aether-enter rounded-xl p-3.5 text-xs space-y-1.5"
                  style={{
                    borderColor: highlightedIdx === idx ? "var(--accent)" : "var(--border-subtle)",
                    backgroundColor: highlightedIdx === idx ? "var(--accent-soft)" : "var(--bg-surface)",
                  }}
                >
                  <div className="flex items-center justify-between gap-2">
                    <p className="font-semibold font-mono truncate" style={{ color: "var(--accent)" }}>
                      [{idx + 1}] {c.filename}
                    </p>
                    {c.page && (
                      <span
                        className="px-1.5 py-0.5 rounded text-[10px] font-mono shrink-0"
                        style={{ backgroundColor: "var(--bg-subtle)", color: "var(--text-secondary)" }}
                      >
                        p.{c.page}
                      </span>
                    )}
                  </div>
                  <p className="leading-relaxed" style={{ color: "var(--text-secondary)" }}>
                    {c.excerpt}
                  </p>
                </div>
              ))}
            </div>
          )
        ) : (runsQuery.data || []).length === 0 ? (
          <StatusState kind="empty" title="Sin trazas todavía" description="Cada ejecución registra latencia, tokens y citas." />
        ) : (
          <div className="space-y-2.5">
            {(runsQuery.data || []).map((run) => (
              <div key={run.id} className="aether-card rounded-xl p-3 text-xs space-y-1.5">
                <div className="flex items-center justify-between">
                  <span className="font-mono font-semibold" style={{ color: "var(--accent)" }}>
                    {run.provider_kind}
                  </span>
                  <span
                    className="px-2 py-0.5 rounded-full text-[10px] font-semibold"
                    style={{
                      backgroundColor:
                        run.status === "completed" ? "var(--status-ok-soft)" : "var(--status-warn-soft)",
                      color: run.status === "completed" ? "var(--status-ok)" : "var(--status-warn)",
                    }}
                  >
                    {run.status}
                  </span>
                </div>
                <p className="font-mono text-[11px] tabular-nums" style={{ color: "var(--text-secondary)" }}>
                  {run.tokens_in + run.tokens_out} tok · {run.latency_ms} ms · {run.citations.length} cita(s)
                </p>
                <p className="text-[10px]" style={{ color: "var(--text-secondary)" }}>
                  {run.model_name}
                </p>
              </div>
            ))}
          </div>
        )}
      </aside>
    </div>
  );
}
