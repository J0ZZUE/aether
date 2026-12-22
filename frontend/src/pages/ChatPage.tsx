import { useRef, useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { BookOpen, Plus, Send, Square } from "lucide-react";
import {
  apiFetch,
  ApiProblemError,
  streamRunSSE,
  type Citation,
  type Conversation,
  type Message,
} from "../lib/api";
import { useAppStore } from "../store/useAppStore";
import { StatusState } from "../components/StatusState";

export function ChatPage() {
  const wsId = useAppStore((s) => s.activeWorkspaceId);
  const queryClient = useQueryClient();
  const [selectedConvId, setSelectedConvId] = useState<string | null>(null);
  const [prompt, setPrompt] = useState("");
  const [useRag, setUseRag] = useState(true);
  const [streamingText, setStreamingText] = useState("");
  const [activeRunId, setActiveRunId] = useState<string | null>(null);
  const [citations, setCitations] = useState<Citation[]>([]);
  const [error, setError] = useState<string | null>(null);
  const abortRef = useRef<AbortController | null>(null);

  const convsQuery = useQuery<Conversation[]>({
    queryKey: ["conversations", wsId],
    enabled: Boolean(wsId),
    queryFn: () => apiFetch<Conversation[]>(`/api/v1/workspaces/${wsId}/conversations`),
  });

  const convs = convsQuery.data || [];
  const convId = selectedConvId || convs[0]?.id || null;

  const messagesQuery = useQuery<Message[]>({
    queryKey: ["messages", wsId, convId],
    enabled: Boolean(wsId && convId),
    queryFn: () =>
      apiFetch<Message[]>(`/api/v1/workspaces/${wsId}/conversations/${convId}/messages`),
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

  const handleSend = async () => {
    if (!wsId || !convId || !prompt.trim()) return;
    setError(null);
    setStreamingText("");
    setCitations([]);
    const controller = new AbortController();
    abortRef.current = controller;
    const textToSend = prompt.trim();
    setPrompt("");

    try {
      await streamRunSSE(
        wsId,
        { conversation_id: convId, prompt: textToSend, use_rag: useRag },
        {
          onToken: (delta, runId) => {
            setActiveRunId(runId);
            setStreamingText((prev) => prev + delta);
          },
          onCitation: (cit) => setCitations((prev) => [...prev, cit]),
          onUsage: () => {},
          onCancelled: () => setActiveRunId(null),
          onDone: () => {
            setActiveRunId(null);
            setStreamingText("");
            queryClient.invalidateQueries({ queryKey: ["messages", wsId, convId] });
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
          <h2 className="text-sm font-semibold">Conversaciones</h2>
          <button
            type="button"
            onClick={() => createConv.mutate()}
            className="inline-flex items-center gap-1 px-2.5 py-1 rounded-lg text-xs font-medium cursor-pointer"
            style={{ backgroundColor: "var(--accent)", color: "var(--accent-contrast)" }}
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
            <button
              key={c.id}
              type="button"
              onClick={() => setSelectedConvId(c.id)}
              className="w-full text-left px-3 py-2 rounded-xl border text-xs font-medium cursor-pointer"
              style={{
                backgroundColor: c.id === convId ? "var(--bg-subtle)" : "var(--bg-surface)",
                borderColor: c.id === convId ? "var(--accent)" : "var(--border-subtle)",
              }}
            >
              {c.title}
            </button>
          ))}
        </div>
      </section>

      <section className="lg:col-span-6 flex flex-col rounded-2xl border p-4 min-h-[480px]" style={{ backgroundColor: "var(--bg-surface)", borderColor: "var(--border-subtle)" }}>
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
              className="rounded-xl px-4 py-2.5 text-sm"
              style={{
                backgroundColor: m.role === "user" ? "var(--bg-subtle)" : "transparent",
                border: m.role === "assistant" ? "1px solid var(--border-subtle)" : "none",
              }}
            >
              <span className="block text-[11px] font-medium mb-1" style={{ color: "var(--text-secondary)" }}>
                {m.role === "user" ? "Tú" : "Aether"}
              </span>
              <p className="whitespace-pre-wrap leading-relaxed">{m.content}</p>
            </div>
          ))}
          {streamingText && (
            <div className="rounded-xl px-4 py-2.5 text-sm border" style={{ borderColor: "var(--accent)" }}>
              <span className="block text-[11px] font-medium mb-1" style={{ color: "var(--accent)" }}>
                Aether (transmitiendo…)
              </span>
              <p>{streamingText}</p>
            </div>
          )}
          {error && <StatusState kind="error" title="Error en la ejecución" description={error} />}
        </div>

        <div className="space-y-2">
          <div className="flex items-center justify-between text-xs" style={{ color: "var(--text-secondary)" }}>
            <label className="inline-flex items-center gap-2 cursor-pointer">
              <input type="checkbox" checked={useRag} onChange={(e) => setUseRag(e.target.checked)} />
              Usar RAG del espacio
            </label>
            <span className="text-[11px]">Verifica siempre las respuestas con sus citas.</span>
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
              className="flex-1 rounded-xl border px-3 py-2 text-sm"
              style={{ backgroundColor: "var(--bg-canvas)", borderColor: "var(--border-subtle)" }}
            />
            {activeRunId ? (
              <button
                type="button"
                onClick={handleCancel}
                className="inline-flex items-center gap-1.5 px-4 py-2 rounded-xl text-xs font-medium cursor-pointer"
                style={{ backgroundColor: "var(--status-error)", color: "#fff" }}
              >
                <Square size={12} /> Cancelar
              </button>
            ) : (
              <button
                type="button"
                disabled={!convId || !prompt.trim()}
                onClick={handleSend}
                className="inline-flex items-center gap-1.5 px-4 py-2 rounded-xl text-xs font-medium cursor-pointer disabled:opacity-50"
                style={{ backgroundColor: "var(--accent)", color: "var(--accent-contrast)" }}
              >
                <Send size={13} /> Enviar
              </button>
            )}
          </div>
        </div>
      </section>

      <aside className="lg:col-span-3 space-y-3">
        <div className="flex items-center gap-2 text-sm font-semibold">
          <BookOpen size={15} style={{ color: "var(--accent)" }} />
          Citas RAG verificables
        </div>
        {citations.length === 0 ? (
          <StatusState
            kind="empty"
            title="Sin citas en este turno"
            description="Cuando el RAG recupere fragmentos, aparecerán aquí."
          />
        ) : (
          <div className="space-y-2">
            {citations.map((c) => (
              <div
                key={c.chunk_id}
                className="rounded-xl border p-3 text-xs space-y-1"
                style={{ backgroundColor: "var(--bg-surface)", borderColor: "var(--border-subtle)" }}
              >
                <p className="font-semibold" style={{ color: "var(--accent)" }}>
                  {c.filename} {c.page ? `· p.${c.page}` : ""}
                </p>
                <p style={{ color: "var(--text-secondary)" }}>{c.excerpt}</p>
              </div>
            ))}
          </div>
        )}
      </aside>
    </div>
  );
}
