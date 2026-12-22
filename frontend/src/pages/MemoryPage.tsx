import { useState, type FormEvent } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Brain, Search, Trash2 } from "lucide-react";
import { apiFetch, type MemoryEntry } from "../lib/api";
import { useAppStore } from "../store/useAppStore";
import { StatusState } from "../components/StatusState";

export function MemoryPage() {
  const wsId = useAppStore((s) => s.activeWorkspaceId);
  const queryClient = useQueryClient();
  const [key, setKey] = useState("");
  const [content, setContent] = useState("");
  const [search, setSearch] = useState("");

  const memoriesQuery = useQuery<MemoryEntry[]>({
    queryKey: ["memories", wsId],
    enabled: Boolean(wsId),
    queryFn: () => apiFetch<MemoryEntry[]>(`/api/v1/workspaces/${wsId}/memories`),
  });

  const addMemory = useMutation({
    mutationFn: () =>
      apiFetch<MemoryEntry>(`/api/v1/workspaces/${wsId}/memories`, {
        method: "POST",
        body: JSON.stringify({ key: key.trim(), content: content.trim() }),
      }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["memories", wsId] });
      setKey("");
      setContent("");
    },
  });

  const removeMemory = useMutation({
    mutationFn: (id: string) =>
      apiFetch<void>(`/api/v1/workspaces/${wsId}/memories/${id}`, { method: "DELETE" }),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["memories", wsId] }),
  });

  if (!wsId) return <StatusState kind="loading" title="Cargando espacio…" />;

  const memories = memoriesQuery.data || [];
  const q = search.trim().toLowerCase();
  const filtered = q
    ? memories.filter((m) => `${m.key} ${m.content}`.toLowerCase().includes(q))
    : memories;

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <h2 className="text-xl font-bold tracking-tight">Memoria persistente</h2>
          <p className="text-xs mt-0.5" style={{ color: "var(--text-secondary)" }}>
            Inspecciona, filtra o elimina definitivamente tus recuerdos guardados en este espacio.
          </p>
        </div>
        <div className="relative">
          <Search
            size={13}
            className="absolute left-3 top-1/2 -translate-y-1/2"
            style={{ color: "var(--text-secondary)" }}
          />
          <input
            type="text"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder="Filtrar recuerdos…"
            className="aether-input rounded-xl pl-8 pr-3 py-1.5 text-xs w-52"
          />
        </div>
      </div>

      <form
        onSubmit={(e: FormEvent) => {
          e.preventDefault();
          if (key.trim() && content.trim()) addMemory.mutate();
        }}
        className="aether-card rounded-2xl p-5 flex flex-col md:flex-row gap-3"
      >
        <input
          type="text"
          value={key}
          onChange={(e) => setKey(e.target.value)}
          placeholder="Clave (ej. idioma)"
          className="aether-input md:w-48 rounded-xl px-3.5 py-2 text-sm font-mono"
        />
        <input
          type="text"
          value={content}
          onChange={(e) => setContent(e.target.value)}
          placeholder="Contenido a recordar"
          className="aether-input flex-1 rounded-xl px-3.5 py-2 text-sm"
        />
        <button
          type="submit"
          className="aether-btn-primary px-4 py-2 rounded-xl text-xs font-semibold cursor-pointer"
        >
          Guardar recuerdo
        </button>
      </form>

      {filtered.length === 0 && !memoriesQuery.isLoading && (
        <StatusState kind="empty" title="Sin recuerdos coincidentes" description="Agrega una preferencia o ajusta el filtro." />
      )}

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {filtered.map((m) => (
          <div key={m.id} className="aether-card aether-card-hover rounded-2xl p-4 flex items-start justify-between gap-3">
            <div className="space-y-1.5 min-w-0">
              <div className="flex items-center gap-2">
                <Brain size={14} style={{ color: "var(--accent)" }} />
                <span className="font-mono font-semibold text-sm truncate">{m.key}</span>
                <span
                  className="text-[10px] px-2 py-0.5 rounded-full"
                  style={{ backgroundColor: "var(--bg-subtle)", color: "var(--text-secondary)" }}
                >
                  {m.scope}
                </span>
              </div>
              <p className="text-xs leading-relaxed" style={{ color: "var(--text-secondary)" }}>
                {m.content}
              </p>
              <p className="text-[10px] tabular-nums" style={{ color: "var(--text-secondary)" }}>
                {new Date(m.created_at).toLocaleString()}
              </p>
            </div>
            <button
              type="button"
              aria-label={`Eliminar memoria ${m.key}`}
              onClick={() => removeMemory.mutate(m.id)}
              className="p-2 rounded-lg cursor-pointer hover:opacity-80 shrink-0"
              style={{ color: "var(--status-error)", backgroundColor: "var(--status-error-soft)" }}
            >
              <Trash2 size={14} />
            </button>
          </div>
        ))}
      </div>
    </div>
  );
}
