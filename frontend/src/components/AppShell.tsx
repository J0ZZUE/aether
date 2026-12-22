import { useEffect, useState, type ReactNode } from "react";
import { NavLink, useLocation } from "react-router-dom";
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
  Search,
  Shield,
  Sun,
} from "lucide-react";
import { apiFetch, type Workspace } from "../lib/api";
import { useAppStore } from "../store/useAppStore";
import { AetherLogo } from "./AetherLogo";
import { CommandPalette } from "./CommandPalette";

const NAV_ITEMS = [
  { to: "/", label: "Chat RAG", subtitle: "Conversaciones y citas verificables", Icon: MessageSquare },
  { to: "/documents", label: "Documentos", subtitle: "Ingesta segura y fragmentos RRF", Icon: FileText },
  { to: "/agents", label: "Agentes", subtitle: "Permisos default-deny y tool runner", Icon: Bot },
  { to: "/providers", label: "Proveedores", subtitle: "Modelos locales y cloud cifrados", Icon: Cpu },
  { to: "/memory", label: "Memoria", subtitle: "Contexto persistente editable", Icon: Brain },
  { to: "/admin", label: "Administración", subtitle: "Cuotas FinOps y auditoría UTC", Icon: Shield },
];

export function AppShell({ children }: { children: ReactNode }) {
  const { theme, toggleTheme, user, activeWorkspaceId, setActiveWorkspaceId, setSession } =
    useAppStore();
  const location = useLocation();
  const queryClient = useQueryClient();
  const [newWsName, setNewWsName] = useState("");
  const [showNewWs, setShowNewWs] = useState(false);
  const [paletteOpen, setPaletteOpen] = useState(false);

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === "k") {
        e.preventDefault();
        setPaletteOpen((v) => !v);
      } else if (e.key === "Escape") {
        setPaletteOpen(false);
      }
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, []);

  const workspacesQuery = useQuery<Workspace[]>({
    queryKey: ["workspaces"],
    queryFn: () => apiFetch<Workspace[]>("/api/v1/workspaces"),
  });

  const healthQuery = useQuery<{ status: string; version: string }>({
    queryKey: ["health-live"],
    queryFn: () => apiFetch<{ status: string; version: string }>("/api/v1/health"),
    refetchInterval: 30_000,
  });

  const workspaces = workspacesQuery.data || [];
  const currentWsId = activeWorkspaceId || workspaces[0]?.id || null;
  if (!activeWorkspaceId && workspaces[0]?.id) {
    setTimeout(() => setActiveWorkspaceId(workspaces[0].id), 0);
  }

  const activeNav = NAV_ITEMS.find((item) => item.to === location.pathname) || NAV_ITEMS[0];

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

  const initials = (user?.full_name || "A")
    .split(" ")
    .slice(0, 2)
    .map((p) => p[0]?.toUpperCase() || "")
    .join("");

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
          <AetherLogo size={32} />
          <div>
            <p className="text-sm font-bold tracking-tight leading-tight">Aether</p>
            <p className="text-[11px]" style={{ color: "var(--text-secondary)" }}>
              AI Observatory · v{healthQuery.data?.version || "0.2.0"}
            </p>
          </div>
        </div>

        <div className="p-3 border-b" style={{ borderColor: "var(--border-subtle)" }}>
          <div className="flex items-center justify-between mb-1.5 px-1">
            <span className="text-[10px] font-semibold uppercase tracking-wider" style={{ color: "var(--text-secondary)" }}>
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
            className="aether-input w-full rounded-lg px-2.5 py-1.5 text-xs font-medium"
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
                className="aether-input flex-1 min-w-0 rounded-lg px-2 py-1 text-xs"
              />
              <button type="submit" className="aether-btn-primary px-2.5 py-1 rounded-lg text-xs font-medium cursor-pointer">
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
              className="relative flex items-center gap-2.5 px-3 py-2 rounded-xl text-xs font-medium whitespace-nowrap transition-all"
              style={({ isActive }) => ({
                backgroundColor: isActive ? "var(--accent-soft)" : "transparent",
                color: isActive ? "var(--accent)" : "var(--text-secondary)",
              })}
            >
              {({ isActive }) => (
                <>
                  {isActive && (
                    <span
                      className="hidden md:block absolute left-0 top-2 bottom-2 w-[3px] rounded-full"
                      style={{ backgroundColor: "var(--accent)" }}
                    />
                  )}
                  <Icon size={15} />
                  {label}
                </>
              )}
            </NavLink>
          ))}
        </nav>

        <div
          className="mt-auto hidden md:flex items-center justify-between p-3 border-t text-xs"
          style={{ borderColor: "var(--border-subtle)" }}
        >
          <div className="flex items-center gap-2.5 min-w-0">
            <div
              className="w-7 h-7 rounded-full flex items-center justify-center text-[11px] font-bold shrink-0"
              style={{ backgroundColor: "var(--accent-soft)", color: "var(--accent)" }}
            >
              {initials}
            </div>
            <span className="truncate font-medium">{user?.full_name}</span>
          </div>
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
          className="aether-glass sticky top-0 z-10 h-16 px-6 border-b flex items-center justify-between gap-4"
          style={{ borderColor: "var(--border-subtle)" }}
        >
          <div className="min-w-0">
            <h1 className="text-sm font-bold tracking-tight truncate">{activeNav.label}</h1>
            <p className="text-[11px] truncate" style={{ color: "var(--text-secondary)" }}>
              {activeNav.subtitle}
            </p>
          </div>

          <div className="flex items-center gap-2 shrink-0">
            <span
              className="hidden sm:inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full text-[11px] font-medium border"
              style={{
                borderColor: "var(--border-subtle)",
                color: healthQuery.isError ? "var(--status-warn)" : "var(--status-ok)",
                backgroundColor: healthQuery.isError ? "var(--status-warn-soft)" : "var(--status-ok-soft)",
              }}
            >
              <span
                className="w-1.5 h-1.5 rounded-full aether-pulse"
                style={{ backgroundColor: healthQuery.isError ? "var(--status-warn)" : "var(--status-ok)" }}
              />
              {healthQuery.isError ? "Degradado" : "API en línea"}
            </span>

            <button
              type="button"
              onClick={() => setPaletteOpen(true)}
              aria-label="Abrir paleta de comandos"
              className="aether-btn-ghost inline-flex items-center gap-2 px-2.5 py-1.5 rounded-lg text-xs font-medium cursor-pointer"
            >
              <Search size={13} style={{ color: "var(--text-secondary)" }} />
              <span className="hidden sm:inline text-xs" style={{ color: "var(--text-secondary)" }}>
                Comandos
              </span>
              <kbd
                className="hidden sm:inline-flex items-center px-1.5 py-0.5 rounded text-[10px] font-mono border leading-none"
                style={{
                  borderColor: "var(--border-subtle)",
                  backgroundColor: "var(--bg-canvas)",
                  color: "var(--text-secondary)",
                }}
              >
                ⌘K
              </kbd>
            </button>

            <button
              type="button"
              onClick={toggleTheme}
              aria-label={theme === "light" ? "Activar modo oscuro" : "Activar modo claro"}
              className="aether-btn-ghost inline-flex items-center gap-1.5 px-2.5 py-1.5 rounded-lg text-xs font-medium cursor-pointer"
            >
              {theme === "light" ? <Moon size={13} /> : <Sun size={13} />}
              {theme === "light" ? "Oscuro" : "Claro"}
            </button>

            <button
              type="button"
              onClick={handleLogout}
              className="md:hidden aether-btn-ghost inline-flex items-center gap-1 px-2.5 py-1.5 rounded-lg text-xs cursor-pointer"
            >
              <LogOut size={13} />
            </button>
          </div>
        </header>

        <main key={location.pathname} className="aether-enter flex-1 p-6 max-w-6xl w-full mx-auto">
          {children}
        </main>
      </div>

      <CommandPalette open={paletteOpen} onClose={() => setPaletteOpen(false)} />
    </div>
  );
}
