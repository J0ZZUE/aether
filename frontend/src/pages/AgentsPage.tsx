import { useState, type FormEvent } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Bot, Play, ShieldAlert } from "lucide-react";
import { apiFetch, ApiProblemError, type Agent } from "../lib/api";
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
  const [runnerExpr, setRunnerExpr] = useState("(128 * 4) + 256");
  const [runnerOut, setRunnerOut] = useState<{ ok: boolean; text: string } | null>(null);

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

  const runTool = async (agentId: string, toolName: string) => {
    if (!wsId) return;
    setRunnerOut(null);
    try {
      const args = toolName === "calculator" ? { expression: runnerExpr } : {};
      const res = await apiFetch<{ result: Record<string, unknown> }>(
        `/api/v1/workspaces/${wsId}/agents/${agentId}/tools/execute`,
        {
          method: "POST",
          body: JSON.stringify({ tool_name: toolName, args }),
        }
      );
      setRunnerOut({ ok: true, text: JSON.stringify(res.result) });
    } catch (err) {
      if (err instanceof ApiProblemError) {
        setRunnerOut({ ok: false, text: `${err.status} ${err.title}: ${err.message}` });
      }
    }
  };

  if (!wsId) return <StatusState kind="loading" title="Cargando espacio…" />;

  const agents = agentsQuery.data || [];

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <h2 className="text-xl font-bold tracking-tight">Agentes y permisos</h2>
          <p className="text-xs mt-0.5" style={{ color: "var(--text-secondary)" }}>
            Política default-deny: cada agente solo ejecuta las herramientas explícitamente habilitadas.
          </p>
        </div>
        <span
          className="px-2.5 py-1 rounded-full text-xs font-semibold tabular-nums border"
          style={{ borderColor: "var(--border-subtle)", backgroundColor: "var(--bg-surface)" }}
        >
          {agents.length} agente(s)
        </span>
      </div>

      <form
        onSubmit={(e: FormEvent) => {
          e.preventDefault();
          if (name.trim().length >= 2) createAgent.mutate();
        }}
        className="aether-card rounded-2xl p-5 space-y-4"
      >
        <input
          type="text"
          value={name}
          onChange={(e) => setName(e.target.value)}
          placeholder="Nombre del agente"
          required
          className="aether-input w-full rounded-xl px-3.5 py-2 text-sm"
        />
        <textarea
          rows={2}
          value={systemPrompt}
          onChange={(e) => setSystemPrompt(e.target.value)}
          className="aether-input w-full rounded-xl px-3.5 py-2 text-sm"
        />
        <div className="flex flex-wrap gap-2">
          {ALL_TOOLS.map((tool) => (
            <label
              key={tool}
              className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-lg border text-xs font-mono cursor-pointer transition-colors"
              style={{
                backgroundColor: selectedTools.includes(tool) ? "var(--accent-soft)" : "var(--bg-canvas)",
                borderColor: selectedTools.includes(tool) ? "var(--accent)" : "var(--border-subtle)",
                color: selectedTools.includes(tool) ? "var(--accent)" : "var(--text-secondary)",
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
          className="aether-btn-primary px-4 py-2 rounded-xl text-xs font-semibold cursor-pointer"
        >
          Crear agente
        </button>
      </form>

      {agents.length === 0 && !agentsQuery.isLoading && (
        <StatusState kind="empty" title="Sin agentes configurados" description="Crea tu primer agente con herramientas acotadas." />
      )}

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {agents.map((a) => (
          <div key={a.id} className="aether-card aether-card-hover rounded-2xl p-5 space-y-3">
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-2.5 font-bold text-sm">
                <div
                  className="w-8 h-8 rounded-xl flex items-center justify-center"
                  style={{ backgroundColor: "var(--accent-soft)", color: "var(--accent)" }}
                >
                  <Bot size={16} />
                </div>
                {a.name}
              </div>
              <span
                className="text-[11px] font-mono px-2 py-0.5 rounded-full"
                style={{ backgroundColor: "var(--bg-subtle)", color: "var(--text-secondary)" }}
              >
                prompt v{a.prompt_version}
              </span>
            </div>
            <p className="text-xs leading-relaxed" style={{ color: "var(--text-secondary)" }}>
              {a.system_prompt}
            </p>
            <div className="flex flex-wrap gap-1.5">
              {a.allowed_tools.map((t) => (
                <span
                  key={t}
                  className="text-[11px] font-mono px-2 py-0.5 rounded-md border"
                  style={{ backgroundColor: "var(--bg-canvas)", borderColor: "var(--border-subtle)" }}
                >
                  {t}
                </span>
              ))}
            </div>
            <div className="pt-2 border-t flex flex-wrap items-center gap-2" style={{ borderColor: "var(--border-subtle)" }}>
              <input
                type="text"
                aria-label={`Expresión calculator para ${a.name}`}
                value={runnerExpr}
                onChange={(e) => setRunnerExpr(e.target.value)}
                className="aether-input flex-1 min-w-[140px] rounded-lg px-2.5 py-1 text-xs font-mono"
              />
              <button
                type="button"
                onClick={() => runTool(a.id, "calculator")}
                className="aether-btn-ghost inline-flex items-center gap-1 px-2.5 py-1 rounded-lg text-xs font-medium cursor-pointer"
              >
                <Play size={11} /> Probar calculator
              </button>
              <button
                type="button"
                onClick={() => runTool(a.id, "memory_write")}
                className="aether-btn-ghost inline-flex items-center gap-1 px-2.5 py-1 rounded-lg text-xs font-medium cursor-pointer"
                style={{ color: "var(--status-warn)" }}
              >
                <ShieldAlert size={11} /> Probar bloqueo
              </button>
            </div>
          </div>
        ))}
      </div>

      {runnerOut && (
        <div
          role="status"
          className="aether-enter rounded-xl border px-4 py-3 text-xs font-mono"
          style={{
            borderColor: runnerOut.ok ? "var(--status-ok)" : "var(--status-error)",
            backgroundColor: runnerOut.ok ? "var(--status-ok-soft)" : "var(--status-error-soft)",
            color: runnerOut.ok ? "var(--status-ok)" : "var(--status-error)",
          }}
        >
          {runnerOut.ok ? "PASÓ · Tool Result: " : "BLOQUEADO · "}
          {runnerOut.text}
        </div>
      )}
    </div>
  );
}
