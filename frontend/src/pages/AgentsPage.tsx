import { useState, type FormEvent } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Bot } from "lucide-react";
import { apiFetch, type Agent } from "../lib/api";
import { useAppStore } from "../store/useAppStore";
import { StatusState } from "../components/StatusState";

const ALL_TOOLS = [
  "rag_search",
  "document_read",
  "memory_read",
  "memory_write",
  "calculator",
  "datetime_utc",
];

export function AgentsPage() {
  const wsId = useAppStore((s) => s.activeWorkspaceId);
  const queryClient = useQueryClient();
  const [name, setName] = useState("");
  const [systemPrompt, setSystemPrompt] = useState("Responde con rigor y cita las fuentes.");
  const [selectedTools, setSelectedTools] = useState<string[]>(["rag_search", "calculator"]);

  const agentsQuery = useQuery<Agent[]>({
    queryKey: ["agents", wsId],
    enabled: Boolean(wsId),
    queryFn: () => apiFetch<Agent[]>(`/api/v1/workspaces/${wsId}/agents`),
  });

  const createAgent = useMutation({
    mutationFn: () =>
      apiFetch<Agent>(`/api/v1/workspaces/${wsId}/agents`, {
        method: "POST",
        body: JSON.stringify({
          name: name.trim(),
          system_prompt: systemPrompt,
          allowed_tools: selectedTools,
        }),
      }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["agents", wsId] });
      setName("");
    },
  });

  const toggleTool = (tool: string) => {
    setSelectedTools((prev) =>
      prev.includes(tool) ? prev.filter((t) => t !== tool) : [...prev, tool]
    );
  };

  if (!wsId) return <StatusState kind="loading" title="Cargando espacio…" />;

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-xl font-semibold">Agentes y permisos</h2>
        <p className="text-xs" style={{ color: "var(--text-secondary)" }}>
          Política default-deny: cada agente solo ejecuta las herramientas explícitamente habilitadas.
        </p>
      </div>

      <form
        onSubmit={(e: FormEvent) => {
          e.preventDefault();
          if (name.trim().length >= 2) createAgent.mutate();
        }}
        className="rounded-2xl border p-5 space-y-4"
        style={{ backgroundColor: "var(--bg-surface)", borderColor: "var(--border-subtle)" }}
      >
        <input
          type="text"
          value={name}
          onChange={(e) => setName(e.target.value)}
          placeholder="Nombre del agente"
          required
          className="w-full rounded-xl border px-3 py-2 text-sm"
          style={{ backgroundColor: "var(--bg-canvas)", borderColor: "var(--border-subtle)" }}
        />
        <textarea
          rows={2}
          value={systemPrompt}
          onChange={(e) => setSystemPrompt(e.target.value)}
          className="w-full rounded-xl border px-3 py-2 text-sm"
          style={{ backgroundColor: "var(--bg-canvas)", borderColor: "var(--border-subtle)" }}
        />
        <div className="flex flex-wrap gap-2">
          {ALL_TOOLS.map((tool) => (
            <label
              key={tool}
              className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-lg border text-xs cursor-pointer"
              style={{
                backgroundColor: selectedTools.includes(tool) ? "var(--bg-subtle)" : "transparent",
                borderColor: selectedTools.includes(tool) ? "var(--accent)" : "var(--border-subtle)",
              }}
            >
              <input
                type="checkbox"
                checked={selectedTools.includes(tool)}
                onChange={() => toggleTool(tool)}
              />
              {tool}
            </label>
          ))}
        </div>
        <button
          type="submit"
          className="px-4 py-2 rounded-xl text-xs font-medium cursor-pointer"
          style={{ backgroundColor: "var(--accent)", color: "var(--accent-contrast)" }}
        >
          Crear agente
        </button>
      </form>

      {(agentsQuery.data || []).length === 0 && !agentsQuery.isLoading && (
        <StatusState kind="empty" title="Sin agentes configurados" description="Crea tu primer agente con herramientas acotadas." />
      )}

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {(agentsQuery.data || []).map((a) => (
          <div
            key={a.id}
            className="rounded-xl border p-4 space-y-2"
            style={{ backgroundColor: "var(--bg-surface)", borderColor: "var(--border-subtle)" }}
          >
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-2 font-semibold text-sm">
                <Bot size={15} style={{ color: "var(--accent)" }} />
                {a.name}
              </div>
              <span className="text-[11px]" style={{ color: "var(--text-secondary)" }}>
                prompt v{a.prompt_version}
              </span>
            </div>
            <p className="text-xs" style={{ color: "var(--text-secondary)" }}>
              {a.system_prompt}
            </p>
            <div className="flex flex-wrap gap-1.5 pt-1">
              {a.allowed_tools.map((t) => (
                <span
                  key={t}
                  className="text-[11px] px-2 py-0.5 rounded-full"
                  style={{ backgroundColor: "var(--bg-subtle)" }}
                >
                  {t}
                </span>
              ))}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
