import { useState, type ChangeEvent } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { FileText, FolderPlus, Upload } from "lucide-react";
import { apiFetch, ApiProblemError, type Collection, type DocumentItem } from "../lib/api";
import { useAppStore } from "../store/useAppStore";
import { StatusState } from "../components/StatusState";

export function DocumentsPage() {
  const wsId = useAppStore((s) => s.activeWorkspaceId);
  const queryClient = useQueryClient();
  const [colName, setColName] = useState("");
  const [selectedColId, setSelectedColId] = useState("");
  const [uploadError, setUploadError] = useState<string | null>(null);

  const colsQuery = useQuery<Collection[]>({
    queryKey: ["collections", wsId],
    enabled: Boolean(wsId),
    queryFn: () => apiFetch<Collection[]>(`/api/v1/workspaces/${wsId}/collections`),
  });

  const docsQuery = useQuery<DocumentItem[]>({
    queryKey: ["documents", wsId],
    enabled: Boolean(wsId),
    queryFn: () => apiFetch<DocumentItem[]>(`/api/v1/workspaces/${wsId}/documents`),
  });

  const createCol = useMutation({
    mutationFn: (name: string) =>
      apiFetch<Collection>(`/api/v1/workspaces/${wsId}/collections`, {
        method: "POST",
        body: JSON.stringify({ name }),
      }),
    onSuccess: (col) => {
      queryClient.invalidateQueries({ queryKey: ["collections", wsId] });
      setSelectedColId(col.id);
      setColName("");
    },
  });

  const activeColId = selectedColId || colsQuery.data?.[0]?.id || "";

  const handleUpload = async (e: ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file || !wsId || !activeColId) return;
    setUploadError(null);
    const form = new FormData();
    form.append("collection_id", activeColId);
    form.append("file", file);
    try {
      await apiFetch<DocumentItem>(`/api/v1/workspaces/${wsId}/documents`, {
        method: "POST",
        body: form,
      });
      queryClient.invalidateQueries({ queryKey: ["documents", wsId] });
    } catch (err) {
      if (err instanceof ApiProblemError) {
        setUploadError(`${err.title}: ${err.message}`);
      } else {
        setUploadError("No se pudo cargar el documento.");
      }
    } finally {
      e.target.value = "";
    }
  };

  if (!wsId) return <StatusState kind="loading" title="Cargando espacio…" />;

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-xl font-semibold">Documentos y Colecciones</h2>
        <p className="text-xs" style={{ color: "var(--text-secondary)" }}>
          Formatos permitidos: PDF, MD, TXT y DOCX (máx. 25 MB, validación anti-zip-bomb y magic bytes).
        </p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        <form
          onSubmit={(e) => {
            e.preventDefault();
            if (colName.trim()) createCol.mutate(colName.trim());
          }}
          className="rounded-xl border p-4 flex gap-2"
          style={{ backgroundColor: "var(--bg-surface)", borderColor: "var(--border-subtle)" }}
        >
          <input
            type="text"
            value={colName}
            onChange={(e) => setColName(e.target.value)}
            placeholder="Nueva colección RAG"
            className="flex-1 rounded-lg border px-3 py-1.5 text-sm"
            style={{ backgroundColor: "var(--bg-canvas)", borderColor: "var(--border-subtle)" }}
          />
          <button
            type="submit"
            className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-medium cursor-pointer"
            style={{ backgroundColor: "var(--accent)", color: "var(--accent-contrast)" }}
          >
            <FolderPlus size={14} /> Crear
          </button>
        </form>

        <div
          className="rounded-xl border p-4 flex items-center gap-3"
          style={{ backgroundColor: "var(--bg-surface)", borderColor: "var(--border-subtle)" }}
        >
          <select
            aria-label="Seleccionar colección"
            value={activeColId}
            onChange={(e) => setSelectedColId(e.target.value)}
            className="flex-1 rounded-lg border px-2.5 py-1.5 text-xs"
            style={{ backgroundColor: "var(--bg-canvas)", borderColor: "var(--border-subtle)" }}
          >
            {(colsQuery.data || []).map((c) => (
              <option key={c.id} value={c.id}>
                {c.name}
              </option>
            ))}
          </select>
          <label
            className={`inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-medium ${
              activeColId ? "cursor-pointer" : "opacity-50"
            }`}
            style={{ backgroundColor: "var(--accent)", color: "var(--accent-contrast)" }}
          >
            <Upload size={13} /> Subir
            <input
              type="file"
              accept=".pdf,.md,.txt,.docx"
              disabled={!activeColId}
              onChange={handleUpload}
              className="hidden"
            />
          </label>
        </div>
      </div>

      {uploadError && <StatusState kind="error" title="Documento rechazado" description={uploadError} />}

      {docsQuery.isLoading && <StatusState kind="loading" title="Cargando documentos…" />}
      {!docsQuery.isLoading && (docsQuery.data || []).length === 0 && (
        <StatusState
          kind="empty"
          title="Aún no hay documentos"
          description="Crea una colección y sube un PDF, MD, TXT o DOCX."
        />
      )}

      <div className="space-y-2">
        {(docsQuery.data || []).map((doc) => (
          <div
            key={doc.id}
            className="rounded-xl border px-4 py-3 flex items-center justify-between text-sm"
            style={{ backgroundColor: "var(--bg-surface)", borderColor: "var(--border-subtle)" }}
          >
            <div className="flex items-center gap-3 min-w-0">
              <FileText size={16} style={{ color: "var(--accent)" }} />
              <div className="min-w-0">
                <p className="font-medium truncate">{doc.filename}</p>
                <p className="text-[11px]" style={{ color: "var(--text-secondary)" }}>
                  {(doc.size_bytes / 1024).toFixed(1)} KB · v{doc.active_version}
                </p>
              </div>
            </div>
            <span
              className="text-xs font-medium px-2.5 py-0.5 rounded-full"
              style={{
                backgroundColor: "var(--bg-subtle)",
                color: doc.status === "ready" ? "var(--status-ok)" : "var(--status-warn)",
              }}
            >
              {doc.status}
            </span>
          </div>
        ))}
      </div>
    </div>
  );
}
