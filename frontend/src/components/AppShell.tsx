import { useState, type ReactNode } from "react";
import { NavLink } from "react-router-dom";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import {
  Bot,
  Brain,
  Cpu,
  FileText,
  LogOut,
  MessageSquare,
  Moon,
  Plus,
  Shield,
  Sun,
} from "lucide-react";
import { apiFetch, type Workspace } from "../lib/api";
import { useAppStore } from "../store/useAppStore";

const NAV_ITEMS = [
  { to: "/", label: "Chat RAG", Icon: MessageSquare },
  { to: "/documents", label: "Documentos", Icon: FileText },
  { to: "/agents", label: "Agentes", Icon: Bot },
  { to: "/providers", label: "Proveedores", Icon: Cpu },
  { to: "/memory", label: "Memoria", Icon: Brain },
  { to: "/admin", label: "Administración", Icon: Shield },
];

export function AppShell({ children }: { children: ReactNode }) {
  const { theme, toggleTheme, user, activeWorkspaceId, setActiveWorkspaceId, setSession } =
    useAppStore();
  const queryClient = useQueryClient();
  const [newWsName, setNewWsName] = useState("");
  const [showNewWs, setShowNewWs] = useState(false);

  const workspacesQuery = useQuery<Workspace[]>({
    queryKey: ["workspaces"],
    queryFn: () => apiFetch<Workspace[]>("/api/v1/workspaces"),
  });

  const workspaces = workspacesQuery.data || [];
  const currentWsId = activeWorkspaceId || workspaces[0]?.id || null;
  if (!activeWorkspaceId && workspaces[0]?.id) {
    setTimeout(() => setActiveWorkspaceId(workspaces[0].id), 0);
  }

  const createWs = useMutation({
    mutationFn: (name: string) =>
      apiFetch<Workspace>("/api/v1/workspaces", {
        method: "POST",
        body: JSON.stringify({ name }),
      }),
    onSuccess: (ws) => {
      queryClient.invalidateQueries({ queryKey: ["workspaces"] });
      setActiveWorkspaceId(ws.id);
      setNewWsName("");
      setShowNewWs(false);
    },
  });

  const handleLogout = async () => {
    try {
      await apiFetch("/api/v1/auth/logout", { method: "POST" });
    } finally {
      setSession(null, null);
      setActiveWorkspaceId(null);
      queryClient.clear();
    }
  };

  return (
    <div className="min-h-screen flex flex-col md:flex-row">
      <aside
        className="w-full md:w-64 shrink-0 border-b md:border-b-0 md:border-r flex flex-col"
        style={{
          backgroundColor: "var(--bg-surface)",
          borderColor: "var(--border-subtle)",
        }}
      >
        <div
          className="px-5 py-4 flex items-center gap-3 border-b"
          style={{ borderColor: "var(--border-subtle)" }}
        >
          <div
            className="w-8 h-8 rounded-lg flex items-center justify-center font-semibold text-sm"
            style={{ backgroundColor: "var(--accent)", color: "var(--accent-contrast)" }}
          >
            A
          </div>
          <div>
            <p className="text-sm font-semibold leading-tight">Aether</p>
            <p className="text-[11px]" style={{ color: "var(--text-secondary)" }}>
              Ecosistema modular de IA
            </p>
          </div>
        </div>

        <div className="p-3 border-b" style={{ borderColor: "var(--border-subtle)" }}>
          <div className="flex items-center justify-between mb-1.5 px-1">
            <span className="text-[11px] font-medium" style={{ color: "var(--text-secondary)" }}>
              Espacio activo
            </span>
            <button
              type="button"
              onClick={() => setShowNewWs((v) => !v)}
              aria-label="Crear espacio"
              className="p-0.5 rounded hover:opacity-80 cursor-pointer"
              style={{ color: "var(--accent)" }}
            >
              <Plus size={14} />
            </button>
          </div>
          <select
            aria-label="Seleccionar espacio de trabajo"
            value={currentWsId || ""}
            onChange={(e) => setActiveWorkspaceId(e.target.value)}
            className="w-full rounded-lg border px-2.5 py-1.5 text-xs"
            style={{
              backgroundColor: "var(--bg-subtle)",
              borderColor: "var(--border-subtle)",
              color: "var(--text-primary)",
            }}
          >
            {workspaces.map((ws) => (
              <option key={ws.id} value={ws.id}>
                {ws.name}
              </option>
            ))}
          </select>
          {showNewWs && (
            <form
              className="mt-2 flex gap-1.5"
              onSubmit={(e) => {
                e.preventDefault();
                if (newWsName.trim().length >= 2) createWs.mutate(newWsName.trim());
              }}
            >
              <input
                type="text"
                value={newWsName}
                onChange={(e) => setNewWsName(e.target.value)}
                placeholder="Nuevo espacio"
                className="flex-1 min-w-0 rounded-lg border px-2 py-1 text-xs"
                style={{
                  backgroundColor: "var(--bg-canvas)",
                  borderColor: "var(--border-subtle)",
                }}
              />
              <button
                type="submit"
                className="px-2.5 py-1 rounded-lg text-xs font-medium cursor-pointer"
                style={{ backgroundColor: "var(--accent)", color: "var(--accent-contrast)" }}
              >
                Crear
              </button>
            </form>
          )}
        </div>

        <nav aria-label="Navegación principal" className="p-2 flex md:flex-col gap-1 overflow-x-auto">
          {NAV_ITEMS.map(({ to, label, Icon }) => (
            <NavLink
              key={to}
              to={to}
              end={to === "/"}
              className="flex items-center gap-2.5 px-3 py-2 rounded-lg text-xs font-medium whitespace-nowrap transition-colors"
              style={({ isActive }) => ({
                backgroundColor: isActive ? "var(--bg-subtle)" : "transparent",
                color: isActive ? "var(--accent)" : "var(--text-secondary)",
              })}
            >
              <Icon size={15} />
              {label}
            </NavLink>
          ))}
        </nav>

        <div
          className="mt-auto hidden md:flex items-center justify-between p-3 border-t text-xs"
          style={{ borderColor: "var(--border-subtle)" }}
        >
          <span className="truncate" style={{ color: "var(--text-secondary)" }}>
            {user?.full_name}
          </span>
          <button
            type="button"
            onClick={handleLogout}
            aria-label="Cerrar sesión"
            className="p-1.5 rounded-lg hover:opacity-80 cursor-pointer"
            style={{ color: "var(--text-secondary)" }}
          >
            <LogOut size={14} />
          </button>
        </div>
      </aside>

      <div className="flex-1 flex flex-col min-w-0">
        <header
          className="glass-bar sticky top-0 z-10 h-14 px-6 border-b flex items-center justify-between"
          style={{ borderColor: "var(--border-subtle)" }}
        >
          <span className="text-xs font-medium" style={{ color: "var(--text-secondary)" }}>
            {workspaces.find((w) => w.id === currentWsId)?.name || "Aether Workspace"}
          </span>
          <div className="flex items-center gap-2">
            <button
              type="button"
              onClick={toggleTheme}
              aria-label={theme === "light" ? "Activar modo oscuro" : "Activar modo claro"}
              className="inline-flex items-center gap-1.5 px-2.5 py-1.5 rounded-lg border text-xs font-medium cursor-pointer"
              style={{
                backgroundColor: "var(--bg-subtle)",
                borderColor: "var(--border-subtle)",
                color: "var(--text-primary)",
              }}
            >
              {theme === "light" ? <Moon size={13} /> : <Sun size={13} />}
              {theme === "light" ? "Oscuro" : "Claro"}
            </button>
            <button
              type="button"
              onClick={handleLogout}
              className="md:hidden inline-flex items-center gap-1 px-2.5 py-1.5 rounded-lg border text-xs cursor-pointer"
              style={{ borderColor: "var(--border-subtle)", color: "var(--text-secondary)" }}
            >
              <LogOut size={13} />
            </button>
          </div>
        </header>

        <main className="flex-1 p-6 max-w-6xl w-full mx-auto">{children}</main>
      </div>
    </div>
  );
}
