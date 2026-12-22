import { useState, type FormEvent } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Cpu } from "lucide-react";
import { apiFetch, ApiProblemError, type Provider } from "../lib/api";
import { useAppStore } from "../store/useAppStore";
import { StatusState } from "../components/StatusState";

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

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-xl font-semibold">Modelos y Proveedores</h2>
        <p className="text-xs" style={{ color: "var(--text-secondary)" }}>
          Ollama local, OpenAI-compatible, Anthropic y Google Gemini. Claves cifradas con AES-256-GCM.
        </p>
      </div>

      <form
        onSubmit={(e: FormEvent) => {
          e.preventDefault();
          createProvider.mutate();
        }}
        className="rounded-2xl border p-5 grid grid-cols-1 md:grid-cols-2 gap-3"
        style={{ backgroundColor: "var(--bg-surface)", borderColor: "var(--border-subtle)" }}
      >
        <input
          type="text"
          required
          value={name}
          onChange={(e) => setName(e.target.value)}
          placeholder="Nombre (ej. Ollama Local)"
          className="rounded-xl border px-3 py-2 text-sm"
          style={{ backgroundColor: "var(--bg-canvas)", borderColor: "var(--border-subtle)" }}
        />
        <select
          value={kind}
          onChange={(e) => setKind(e.target.value as Provider["kind"])}
          className="rounded-xl border px-3 py-2 text-sm"
          style={{ backgroundColor: "var(--bg-canvas)", borderColor: "var(--border-subtle)" }}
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
          className="rounded-xl border px-3 py-2 text-sm"
          style={{ backgroundColor: "var(--bg-canvas)", borderColor: "var(--border-subtle)" }}
        />
        <input
          type="password"
          value={apiKey}
          onChange={(e) => setApiKey(e.target.value)}
          placeholder="API key (opcional para Ollama)"
          className="rounded-xl border px-3 py-2 text-sm"
          style={{ backgroundColor: "var(--bg-canvas)", borderColor: "var(--border-subtle)" }}
        />
        <div className="md:col-span-2">
          <button
            type="submit"
            className="px-4 py-2 rounded-xl text-xs font-medium cursor-pointer"
            style={{ backgroundColor: "var(--accent)", color: "var(--accent-contrast)" }}
          >
            Registrar proveedor
          </button>
        </div>
      </form>

      {error && <StatusState kind="error" title="Validación rechazada" description={error} />}
      {(providersQuery.data || []).length === 0 && !providersQuery.isLoading && (
        <StatusState kind="empty" title="Sin proveedores registrados" description="Configura Ollama local o un proveedor externo." />
      )}

      <div className="space-y-2">
        {(providersQuery.data || []).map((p) => (
          <div
            key={p.id}
            className="rounded-xl border px-4 py-3 flex items-center justify-between text-sm"
            style={{ backgroundColor: "var(--bg-surface)", borderColor: "var(--border-subtle)" }}
          >
            <div className="flex items-center gap-3">
              <Cpu size={16} style={{ color: "var(--accent)" }} />
              <div>
                <p className="font-medium">{p.name}</p>
                <p className="text-[11px]" style={{ color: "var(--text-secondary)" }}>
                  {p.kind} · {p.base_url}
                </p>
              </div>
            </div>
            <span className="text-xs font-mono" style={{ color: "var(--text-secondary)" }}>
              {p.api_key_masked || "sin clave"}
            </span>
          </div>
        ))}
      </div>
    </div>
  );
}
