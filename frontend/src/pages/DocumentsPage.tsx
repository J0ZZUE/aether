import { useState, type ChangeEvent, type DragEvent } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { ChevronDown, ChevronUp, FileText, FolderPlus, Upload } from "lucide-react";
import { apiFetch, ApiProblemError, type Collection, type DocumentItem } from "../lib/api";
import { useAppStore } from "../store/useAppStore";
import { StatusState } from "../components/StatusState";

interface DocumentChunk {
  id: string;
  chunk_index: number;
  page_number: number | null;
  content: string;
}

export function DocumentsPage() {
  const wsId = useAppStore((s) => s.activeWorkspaceId);
  const queryClient = useQueryClient();
  const [colName, setColName] = useState("");
  const [selectedColId, setSelectedColId] = useState("");
  const [uploadError, setUploadError] = useState<string | null>(null);
  const [dragging, setDragging] = useState(false);
  const [expandedDocId, setExpandedDocId] = useState<string | null>(null);
  const [chunks, setChunks] = useState<Record<string, DocumentChunk[]>>({});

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

  const uploadFile = async (file: File) => {
    if (!wsId || !activeColId) return;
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
    }
  };

  const handleFileChange = async (e: ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (file) await uploadFile(file);
    e.target.value = "";
  };

  const handleDrop = async (e: DragEvent<HTMLDivElement>) => {
    e.preventDefault();
    setDragging(false);
    const file = e.dataTransfer.files?.[0];
    if (file) await uploadFile(file);
  };

  const toggleChunks = async (docId: string) => {
    if (expandedDocId === docId) {
      setExpandedDocId(null);
      return;
    }
    setExpandedDocId(docId);
    if (!chunks[docId] && wsId) {
      const data = await apiFetch<DocumentChunk[]>(
        `/api/v1/workspaces/${wsId}/documents/${docId}/chunks`
      );
      setChunks((prev) => ({ ...prev, [docId]: data }));
    }
  };

  if (!wsId) return <StatusState kind="loading" title="Cargando espacio…" />;

  const docs = docsQuery.data || [];

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <h2 className="text-xl font-bold tracking-tight">Documentos y Colecciones</h2>
          <p className="text-xs mt-0.5" style={{ color: "var(--text-secondary)" }}>
            PDF, MD, TXT y DOCX · máx. 25 MB · verificación magic bytes y anti-zip-bomb (500 entradas).
          </p>
        </div>
        <span
          className="px-2.5 py-1 rounded-full text-xs font-semibold tabular-nums border"
          style={{ borderColor: "var(--border-subtle)", backgroundColor: "var(--bg-surface)" }}
        >
          {docs.length} indexado(s)
        </span>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-4">
        <form
          onSubmit={(e) => {
            e.preventDefault();
            if (colName.trim()) createCol.mutate(colName.trim());
          }}
          className="lg:col-span-5 aether-card rounded-2xl p-4 flex flex-col justify-between gap-3"
        >
          <div className="flex flex-wrap gap-1.5">
            {(colsQuery.data || []).map((c) => (
              <button
                key={c.id}
                type="button"
                onClick={() => setSelectedColId(c.id)}
                className="px-2.5 py-1 rounded-full text-xs font-medium cursor-pointer border transition-colors"
                style={{
                  backgroundColor: c.id === activeColId ? "var(--accent-soft)" : "var(--bg-subtle)",
                  borderColor: c.id === activeColId ? "var(--accent)" : "var(--border-subtle)",
                  color: c.id === activeColId ? "var(--accent)" : "var(--text-secondary)",
                }}
              >
                {c.name}
              </button>
            ))}
          </div>
          <div className="flex gap-2">
            <input
              type="text"
              value={colName}
              onChange={(e) => setColName(e.target.value)}
              placeholder="Nueva colección RAG"
              className="aether-input flex-1 rounded-xl px-3 py-1.5 text-sm"
            />
            <button
              type="submit"
              className="aether-btn-primary inline-flex items-center gap-1.5 px-3 py-1.5 rounded-xl text-xs font-semibold cursor-pointer"
            >
              <FolderPlus size={14} /> Crear
            </button>
          </div>
        </form>

        <div
          onDragOver={(e) => {
            e.preventDefault();
            setDragging(true);
          }}
          onDragLeave={() => setDragging(false)}
          onDrop={handleDrop}
          className="lg:col-span-7 rounded-2xl border-2 border-dashed p-5 flex flex-col sm:flex-row items-center justify-between gap-4 transition-colors"
          style={{
            borderColor: dragging ? "var(--accent)" : "var(--border-strong)",
            backgroundColor: dragging ? "var(--accent-soft)" : "var(--bg-surface)",
          }}
        >
          <div className="flex items-center gap-3">
            <div
              className="w-10 h-10 rounded-xl flex items-center justify-center"
              style={{ backgroundColor: "var(--accent-soft)", color: "var(--accent)" }}
            >
              <Upload size={18} />
            </div>
            <div>
              <p className="text-sm font-semibold">Arrastra un documento o selecciona</p>
              <p className="text-xs" style={{ color: "var(--text-secondary)" }}>
                Se indexará de forma atómica con versionado no destructivo.
              </p>
            </div>
          </div>
          <label
            className={`aether-btn-primary inline-flex items-center gap-1.5 px-4 py-2 rounded-xl text-xs font-semibold ${
              activeColId ? "cursor-pointer" : "opacity-50"
            }`}
          >
            <Upload size={13} /> Subir archivo
            <input
              type="file"
              accept=".pdf,.md,.txt,.docx"
              disabled={!activeColId}
              onChange={handleFileChange}
              className="hidden"
            />
          </label>
        </div>
      </div>

      {uploadError && <StatusState kind="error" title="Documento rechazado" description={uploadError} />}
      {docsQuery.isLoading && <StatusState kind="loading" title="Cargando documentos…" />}
      {!docsQuery.isLoading && docs.length === 0 && (
        <StatusState
          kind="empty"
          title="Aún no hay documentos"
          description="Crea una colección y sube un PDF, MD, TXT o DOCX."
        />
      )}

      <div className="space-y-3">
        {docs.map((doc) => {
          const ext = doc.filename.split(".").pop()?.toUpperCase() || "DOC";
          const isOpen = expandedDocId === doc.id;
          return (
            <div key={doc.id} className="aether-card rounded-2xl overflow-hidden">
              <div className="px-4 py-3.5 flex items-center justify-between gap-3">
                <div className="flex items-center gap-3 min-w-0">
                  <span
                    className="w-11 h-9 rounded-xl flex items-center justify-center text-[10px] font-bold font-mono shrink-0"
                    style={{ backgroundColor: "var(--accent-soft)", color: "var(--accent)" }}
                  >
                    {ext}
                  </span>
                  <div className="min-w-0">
                    <p className="text-sm font-semibold truncate">{doc.filename}</p>
                    <p className="text-[11px] tabular-nums" style={{ color: "var(--text-secondary)" }}>
                      {(doc.size_bytes / 1024).toFixed(1)} KB · v{doc.active_version}
                    </p>
                  </div>
                </div>
                <div className="flex items-center gap-2">
                  <span
                    className="inline-flex items-center gap-1.5 text-xs font-semibold px-2.5 py-1 rounded-full"
                    style={{
                      backgroundColor:
                        doc.status === "ready" ? "var(--status-ok-soft)" : "var(--status-warn-soft)",
                      color: doc.status === "ready" ? "var(--status-ok)" : "var(--status-warn)",
                    }}
                  >
                    <span
                      className="w-1.5 h-1.5 rounded-full"
                      style={{
                        backgroundColor:
                          doc.status === "ready" ? "var(--status-ok)" : "var(--status-warn)",
                      }}
                    />
                    {doc.status}
                  </span>
                  <button
                    type="button"
                    onClick={() => toggleChunks(doc.id)}
                    className="aether-btn-ghost inline-flex items-center gap-1 px-2.5 py-1 rounded-lg text-xs font-medium cursor-pointer"
                  >
                    <FileText size={12} />
                    Ver fragmentos
                    {isOpen ? <ChevronUp size={12} /> : <ChevronDown size={12} />}
                  </button>
                </div>
              </div>
              {isOpen && (
                <div
                  className="border-t p-4 space-y-2 aether-enter"
                  style={{ borderColor: "var(--border-subtle)", backgroundColor: "var(--bg-elevated)" }}
                >
                  {(chunks[doc.id] || []).length === 0 ? (
                    <p className="text-xs" style={{ color: "var(--text-secondary)" }}>
                      Cargando fragmentos indexados…
                    </p>
                  ) : (
                    (chunks[doc.id] || []).map((ch) => (
                      <div
                        key={ch.id}
                        className="rounded-xl border p-3 text-xs font-mono"
                        style={{
                          backgroundColor: "var(--bg-surface)",
                          borderColor: "var(--border-subtle)",
                        }}
                      >
                        <span className="block text-[10px] mb-1" style={{ color: "var(--accent)" }}>
                          chunk #{ch.chunk_index} {ch.page_number ? `· p.${ch.page_number}` : ""}
                        </span>
                        <p className="font-sans leading-relaxed" style={{ color: "var(--text-primary)" }}>
                          {ch.content}
                        </p>
                      </div>
                    ))
                  )}
                </div>
              )}
            </div>
          );
        })}
      </div>
    </div>
  );
}
