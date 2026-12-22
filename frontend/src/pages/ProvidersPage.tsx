import { useState, type FormEvent } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Cpu, KeyRound, ShieldCheck } from "lucide-react";
import { apiFetch, ApiProblemError, type Provider } from "../lib/api";
import { useAppStore } from "../store/useAppStore";
import { StatusState } from "../components/StatusState";

const KIND_LABELS: Record<Provider["kind"], { label: string; color: string }> = {
  ollama: { label: "Local · Apache-2.0", color: "var(--status-ok)" },
  openai_compatible: { label: "OpenAI-compat", color: "var(--accent)" },
  anthropic: { label: "Anthropic", color: "var(--status-warn)" },
  gemini: { label: "Google Gemini", color: "var(--accent)" },
};

export function ProvidersPage() {
  const wsId = useAppStore((s) => s.activeWorkspaceId);
  const queryClient = useQueryClient();
  const [name, setName] = useState("");
  const [kind, setKind] = useState<Provider["kind"]>("ollama");
  const [baseUrl, setBaseUrl] = useState("http://ollama:11434");
  const [apiKey, setApiKey] = useState("");
  const [error, setError] = useState<string | null>(null);

  const providersQuery = useQuery<Provider[]>({
    queryKey: ["providers", wsId],
    enabled: Boolean(wsId),
    queryFn: () => apiFetch<Provider[]>(`/api/v1/workspaces/${wsId}/providers`),
  });

  const createProvider = useMutation({
    mutationFn: () =>
      apiFetch<Provider>(`/api/v1/workspaces/${wsId}/providers`, {
        method: "POST",
        body: JSON.stringify({
          name: name.trim(),
          kind,
          base_url: baseUrl.trim(),
          api_key: apiKey.trim() || null,
        }),
      }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["providers", wsId] });
      setName("");
      setApiKey("");
      setError(null);
    },
    onError: (err) => {
      if (err instanceof ApiProblemError) setError(`${err.title}: ${err.message}`);
      else setError("No se pudo registrar el proveedor.");
    },
  });

  if (!wsId) return <StatusState kind="loading" title="Cargando espacio…" />;

  const providers = providersQuery.data || [];

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <h2 className="text-xl font-bold tracking-tight">Modelos y Proveedores</h2>
          <p className="text-xs mt-0.5" style={{ color: "var(--text-secondary)" }}>
            Ollama local, OpenAI-compatible, Anthropic y Google Gemini · AES-256-GCM · bloqueo SSRF post-DNS.
          </p>
        </div>
        <span
          className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full text-xs font-semibold tabular-nums border"
          style={{ borderColor: "var(--border-subtle)", backgroundColor: "var(--bg-surface)" }}
        >
          <ShieldCheck size={13} style={{ color: "var(--status-ok)" }} />
          {providers.length} activo(s)
        </span>
      </div>

      <form
        onSubmit={(e: FormEvent) => {
          e.preventDefault();
          createProvider.mutate();
        }}
        className="aether-card rounded-2xl p-5 grid grid-cols-1 md:grid-cols-2 gap-3"
      >
        <input
          type="text"
          required
          value={name}
          onChange={(e) => setName(e.target.value)}
          placeholder="Nombre (ej. Ollama Local)"
          className="aether-input rounded-xl px-3.5 py-2 text-sm"
        />
        <select
          value={kind}
          onChange={(e) => setKind(e.target.value as Provider["kind"])}
          className="aether-input rounded-xl px-3.5 py-2 text-sm"
        >
          <option value="ollama">Ollama (local)</option>
          <option value="openai_compatible">OpenAI-compatible</option>
          <option value="anthropic">Anthropic</option>
          <option value="gemini">Google Gemini</option>
        </select>
        <input
          type="url"
          required
          value={baseUrl}
          onChange={(e) => setBaseUrl(e.target.value)}
          placeholder="https://api.openai.com"
          className="aether-input rounded-xl px-3.5 py-2 text-sm font-mono"
        />
        <input
          type="password"
          value={apiKey}
          onChange={(e) => setApiKey(e.target.value)}
          placeholder="API key (opcional para Ollama)"
          className="aether-input rounded-xl px-3.5 py-2 text-sm"
        />
        <div className="md:col-span-2 flex items-center justify-between pt-1">
          <span className="text-[11px] flex items-center gap-1.5" style={{ color: "var(--text-secondary)" }}>
            <KeyRound size={12} /> Solo se almacena el cifrado AES-256-GCM y la máscara.
          </span>
          <button
            type="submit"
            className="aether-btn-primary px-4 py-2 rounded-xl text-xs font-semibold cursor-pointer"
          >
            Registrar proveedor
          </button>
        </div>
      </form>

      {error && <StatusState kind="error" title="Validación rechazada" description={error} />}
      {providers.length === 0 && !providersQuery.isLoading && (
        <StatusState kind="empty" title="Sin proveedores registrados" description="Configura Ollama local o un proveedor externo." />
      )}

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {providers.map((p) => {
          const meta = KIND_LABELS[p.kind];
          return (
            <div key={p.id} className="aether-card aether-card-hover rounded-2xl p-4 space-y-3">
              <div className="flex items-start justify-between gap-2">
                <div className="flex items-center gap-3">
                  <div
                    className="w-9 h-9 rounded-xl flex items-center justify-center shrink-0"
                    style={{ backgroundColor: "var(--accent-soft)", color: "var(--accent)" }}
                  >
                    <Cpu size={17} />
                  </div>
                  <div>
                    <p className="font-bold text-sm">{p.name}</p>
                    <p className="text-[11px] font-medium" style={{ color: meta.color }}>
                      {meta.label}
                    </p>
                  </div>
                </div>
                <span
                  className="text-[10px] font-mono px-2 py-0.5 rounded-full border"
                  style={{ borderColor: "var(--border-subtle)", backgroundColor: "var(--bg-canvas)" }}
                >
                  {p.api_key_masked || "sin clave"}
                </span>
              </div>
              <p className="text-xs font-mono truncate px-2.5 py-1.5 rounded-lg" style={{ backgroundColor: "var(--bg-elevated)", color: "var(--text-secondary)" }}>
                {p.base_url}
              </p>
              <div className="flex items-center gap-2 text-[11px]" style={{ color: "var(--status-ok)" }}>
                <ShieldCheck size={12} />
                {p.kind === "ollama" ? "Red interna Docker" : "Validado Anti-SSRF · AES-256-GCM"}
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}
