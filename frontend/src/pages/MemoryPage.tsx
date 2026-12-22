import { useState, type FormEvent } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Trash2 } from "lucide-react";
import { apiFetch, type MemoryEntry } from "../lib/api";
import { useAppStore } from "../store/useAppStore";
import { StatusState } from "../components/StatusState";

export function MemoryPage() {
  const wsId = useAppStore((s) => s.activeWorkspaceId);
  const queryClient = useQueryClient();
  const [key, setKey] = useState("");
  const [content, setContent] = useState("");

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

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-xl font-semibold">Memoria persistente</h2>
        <p className="text-xs" style={{ color: "var(--text-secondary)" }}>
          Inspecciona o elimina en cualquier momento tus recuerdos guardados en este espacio.
        </p>
      </div>

      <form
        onSubmit={(e: FormEvent) => {
          e.preventDefault();
          if (key.trim() && content.trim()) addMemory.mutate();
        }}
        className="rounded-2xl border p-5 flex flex-col md:flex-row gap-3"
        style={{ backgroundColor: "var(--bg-surface)", borderColor: "var(--border-subtle)" }}
      >
        <input
          type="text"
          value={key}
          onChange={(e) => setKey(e.target.value)}
          placeholder="Clave (ej. idioma)"
          className="md:w-48 rounded-xl border px-3 py-2 text-sm"
          style={{ backgroundColor: "var(--bg-canvas)", borderColor: "var(--border-subtle)" }}
        />
        <input
          type="text"
          value={content}
          onChange={(e) => setContent(e.target.value)}
          placeholder="Contenido a recordar"
          className="flex-1 rounded-xl border px-3 py-2 text-sm"
          style={{ backgroundColor: "var(--bg-canvas)", borderColor: "var(--border-subtle)" }}
        />
        <button
          type="submit"
          className="px-4 py-2 rounded-xl text-xs font-medium cursor-pointer"
          style={{ backgroundColor: "var(--accent)", color: "var(--accent-contrast)" }}
        >
          Guardar
        </button>
      </form>

      {(memoriesQuery.data || []).length === 0 && !memoriesQuery.isLoading && (
        <StatusState kind="empty" title="Sin recuerdos guardados" description="Agrega una preferencia o contexto persistente." />
      )}

      <div className="space-y-2">
        {(memoriesQuery.data || []).map((m) => (
          <div
            key={m.id}
            className="rounded-xl border px-4 py-3 flex items-center justify-between text-sm"
            style={{ backgroundColor: "var(--bg-surface)", borderColor: "var(--border-subtle)" }}
          >
            <div>
              <p className="font-medium">{m.key}</p>
              <p className="text-xs" style={{ color: "var(--text-secondary)" }}>
                {m.content}
              </p>
            </div>
            <button
              type="button"
              aria-label={`Eliminar memoria ${m.key}`}
              onClick={() => removeMemory.mutate(m.id)}
              className="p-2 rounded-lg cursor-pointer"
              style={{ color: "var(--status-error)" }}
            >
              <Trash2 size={14} />
            </button>
          </div>
        ))}
      </div>
    </div>
  );
}
