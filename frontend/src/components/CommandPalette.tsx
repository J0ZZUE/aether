import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import {
  Bot,
  Brain,
  Cpu,
  FileText,
  MessageSquare,
  Moon,
  Search,
  Shield,
  Sun,
} from "lucide-react";
import { useAppStore } from "../store/useAppStore";

interface CommandPaletteProps {
  open: boolean;
  onClose: () => void;
}

export function CommandPalette({ open, onClose }: CommandPaletteProps) {
  const navigate = useNavigate();
  const { theme, toggleTheme } = useAppStore();
  const [query, setQuery] = useState("");

  useEffect(() => {
    if (!open) setQuery("");
  }, [open]);

  if (!open) return null;

  const actions = [
    { id: "chat", label: "Ir a Chat RAG", hint: "Conversaciones y citas", Icon: MessageSquare, run: () => navigate("/") },
    { id: "docs", label: "Ir a Documentos", hint: "Colecciones y fragmentos", Icon: FileText, run: () => navigate("/documents") },
    { id: "agents", label: "Ir a Agentes", hint: "Permisos default-deny", Icon: Bot, run: () => navigate("/agents") },
    { id: "providers", label: "Ir a Proveedores", hint: "Ollama, OpenAI, Anthropic, Gemini", Icon: Cpu, run: () => navigate("/providers") },
    { id: "memory", label: "Ir a Memoria", hint: "Recuerdos persistentes", Icon: Brain, run: () => navigate("/memory") },
    { id: "admin", label: "Ir a Administración", hint: "Cuotas FinOps y auditoría", Icon: Shield, run: () => navigate("/admin") },
    {
      id: "theme",
      label: theme === "light" ? "Cambiar a modo oscuro" : "Cambiar a modo claro",
      hint: "Tema calibrado WCAG 2.1 AA",
      Icon: theme === "light" ? Moon : Sun,
      run: () => toggleTheme(),
    },
  ];

  const q = query.trim().toLowerCase();
  const filtered = q
    ? actions.filter((a) => `${a.label} ${a.hint}`.toLowerCase().includes(q))
    : actions;

  return (
    <div
      className="fixed inset-0 z-50 flex items-start justify-center pt-[14vh] px-4 aether-overlay-backdrop"
      style={{ backgroundColor: "rgba(5, 8, 12, 0.55)" }}
      onClick={onClose}
    >
      <div
        role="dialog"
        aria-modal="true"
        aria-label="Paleta de comandos"
        className="aether-glass aether-enter w-full max-w-lg rounded-2xl border overflow-hidden"
        style={{ borderColor: "var(--border-strong)", boxShadow: "var(--shadow-lift)" }}
        onClick={(e) => e.stopPropagation()}
      >
        <div className="aether-palette-header flex items-center gap-3 px-4 py-3 border-b transition-colors" style={{ borderColor: "var(--border-subtle)" }}>
          <Search size={16} style={{ color: "var(--accent)" }} />
          <input
            autoFocus
            type="text"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Buscar pestaña o acción…"
            className="aether-palette-input flex-1 bg-transparent text-sm outline-none"
            style={{ color: "var(--text-primary)" }}
          />
          <kbd
            className="px-1.5 py-0.5 rounded text-[10px] font-mono border"
            style={{ borderColor: "var(--border-subtle)", color: "var(--text-secondary)" }}
          >
            Esc
          </kbd>
        </div>

        <div className="p-2 max-h-80 overflow-y-auto space-y-1">
          {filtered.length === 0 ? (
            <p className="text-xs text-center py-6" style={{ color: "var(--text-secondary)" }}>
              Sin coincidencias para "{query}"
            </p>
          ) : (
            filtered.map(({ id, label, hint, Icon, run }) => (
              <button
                key={id}
                type="button"
                onClick={() => {
                  run();
                  onClose();
                }}
                className="w-full flex items-center justify-between px-3 py-2.5 rounded-xl text-left cursor-pointer transition-colors"
                style={{ color: "var(--text-primary)" }}
                onMouseEnter={(e) => {
                  e.currentTarget.style.backgroundColor = "var(--accent-soft)";
                }}
                onMouseLeave={(e) => {
                  e.currentTarget.style.backgroundColor = "transparent";
                }}
              >
                <span className="flex items-center gap-2.5 text-sm font-medium">
                  <Icon size={15} style={{ color: "var(--accent)" }} />
                  {label}
                </span>
                <span className="text-[11px]" style={{ color: "var(--text-secondary)" }}>
                  {hint}
                </span>
              </button>
            ))
          )}
        </div>
      </div>
    </div>
  );
}
