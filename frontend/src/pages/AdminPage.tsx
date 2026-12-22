import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { Activity, ShieldCheck } from "lucide-react";
import { apiFetch, type AuditLog, type Quota, type UsageSummary } from "../lib/api";
import { useAppStore } from "../store/useAppStore";
import { StatusState } from "../components/StatusState";

function actionBadgeStyle(action: string): { bg: string; color: string } {
  if (action.includes("denied")) {
    return { bg: "var(--status-error-soft)", color: "var(--status-error)" };
  }
  if (action.includes("provider")) {
    return { bg: "var(--accent-soft)", color: "var(--accent)" };
  }
  return { bg: "var(--status-ok-soft)", color: "var(--status-ok)" };
}

export function AdminPage() {
  const wsId = useAppStore((s) => s.activeWorkspaceId);
  const [filter, setFilter] = useState("all");

  const usageQuery = useQuery<UsageSummary>({
    queryKey: ["usage", wsId],
    enabled: Boolean(wsId),
    queryFn: () => apiFetch<UsageSummary>(`/api/v1/workspaces/${wsId}/admin/usage`),
  });

  const quotaQuery = useQuery<Quota>({
    queryKey: ["quota", wsId],
    enabled: Boolean(wsId),
    queryFn: () => apiFetch<Quota>(`/api/v1/workspaces/${wsId}/admin/quota`),
  });

  const auditQuery = useQuery<AuditLog[]>({
    queryKey: ["audit-logs", wsId],
    enabled: Boolean(wsId),
    queryFn: () => apiFetch<AuditLog[]>(`/api/v1/workspaces/${wsId}/admin/audit-logs`),
    retry: false,
  });

  if (!wsId) return <StatusState kind="loading" title="Cargando espacio…" />;

  const usedTotal = (usageQuery.data?.tokens_in ?? 0) + (usageQuery.data?.tokens_out ?? 0);
  const maxDaily = quotaQuery.data?.max_tokens_daily ?? 100_000;
  const pct = Math.min(100, (usedTotal / Math.max(1, maxDaily)) * 100);

  const logs = auditQuery.data || [];
  const filteredLogs = filter === "all" ? logs : logs.filter((l) => l.action.startsWith(filter));

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <h2 className="text-xl font-bold tracking-tight">Administración y Auditoría</h2>
          <p className="text-xs mt-0.5" style={{ color: "var(--text-secondary)" }}>
            Consumo acumulado, límites FinOps y registro de operaciones sensibles (UTC).
          </p>
        </div>
        <span
          className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full text-xs font-semibold border"
          style={{
            borderColor: "var(--border-subtle)",
            backgroundColor: "var(--status-ok-soft)",
            color: "var(--status-ok)",
          }}
        >
          <ShieldCheck size={13} /> Cuota saludable
        </span>
      </div>

      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        {[
          { label: "Ejecuciones", value: usageQuery.data?.total_runs ?? 0 },
          { label: "Tokens entrada", value: usageQuery.data?.tokens_in ?? 0 },
          { label: "Tokens salida", value: usageQuery.data?.tokens_out ?? 0 },
          { label: "Cuota diaria", value: maxDaily.toLocaleString() },
        ].map((card) => (
          <div key={card.label} className="aether-card aether-card-hover rounded-2xl p-4">
            <p className="text-xs font-medium" style={{ color: "var(--text-secondary)" }}>
              {card.label}
            </p>
            <p className="text-2xl font-bold tabular-nums mt-1">{card.value}</p>
          </div>
        ))}
      </div>

      <div className="aether-card rounded-2xl p-5 space-y-2.5">
        <div className="flex items-center justify-between text-xs">
          <span className="font-semibold flex items-center gap-1.5">
            <Activity size={14} style={{ color: "var(--accent)" }} />
            Uso diario de cuota FinOps
          </span>
          <span className="font-mono tabular-nums" style={{ color: "var(--text-secondary)" }}>
            {usedTotal.toLocaleString()} / {maxDaily.toLocaleString()} tokens ({pct.toFixed(2)}%)
          </span>
        </div>
        <div className="h-2.5 rounded-full overflow-hidden" style={{ backgroundColor: "var(--bg-subtle)" }}>
          <div
            className="h-full rounded-full transition-all duration-500"
            style={{
              width: `${Math.max(1.5, pct)}%`,
              backgroundColor: pct > 80 ? "var(--status-warn)" : "var(--accent)",
            }}
          />
        </div>
      </div>

      <section className="space-y-3">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <h3 className="text-sm font-bold">Eventos de auditoría recientes</h3>
          <div className="flex gap-1.5">
            {[
              { id: "all", label: "Todos" },
              { id: "agent.", label: "Agentes" },
              { id: "provider.", label: "Proveedores" },
              { id: "auth.", label: "Auth" },
            ].map((tab) => (
              <button
                key={tab.id}
                type="button"
                onClick={() => setFilter(tab.id)}
                className="px-2.5 py-1 rounded-lg text-xs font-medium cursor-pointer border"
                style={{
                  backgroundColor: filter === tab.id ? "var(--accent-soft)" : "var(--bg-surface)",
                  borderColor: filter === tab.id ? "var(--accent)" : "var(--border-subtle)",
                  color: filter === tab.id ? "var(--accent)" : "var(--text-secondary)",
                }}
              >
                {tab.label}
              </button>
            ))}
          </div>
        </div>

        {auditQuery.isError && (
          <StatusState
            kind="forbidden"
            title="Acceso restringido"
            description="Solo los administradores del espacio pueden consultar los registros de auditoría."
          />
        )}
        {!auditQuery.isError && filteredLogs.length === 0 && (
          <StatusState kind="empty" title="Sin eventos para este filtro" />
        )}
        {filteredLogs.length > 0 && (
          <div className="aether-card rounded-2xl overflow-x-auto">
            <table className="w-full text-xs">
              <thead>
                <tr className="border-b text-left" style={{ borderColor: "var(--border-subtle)", color: "var(--text-secondary)" }}>
                  <th className="px-4 py-3 font-semibold">Acción</th>
                  <th className="px-4 py-3 font-semibold">Recurso</th>
                  <th className="px-4 py-3 font-semibold">Fecha</th>
                </tr>
              </thead>
              <tbody>
                {filteredLogs.map((log) => {
                  const badge = actionBadgeStyle(log.action);
                  return (
                    <tr key={log.id} className="border-b last:border-b-0" style={{ borderColor: "var(--border-subtle)" }}>
                      <td className="px-4 py-2.5">
                        <span
                          className="font-mono font-semibold px-2 py-0.5 rounded-full text-[11px]"
                          style={{ backgroundColor: badge.bg, color: badge.color }}
                        >
                          {log.action}
                        </span>
                      </td>
                      <td className="px-4 py-2.5">{log.resource_type}</td>
                      <td className="px-4 py-2.5 tabular-nums" style={{ color: "var(--text-secondary)" }}>
                        {new Date(log.created_at).toLocaleString()}
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        )}
      </section>
    </div>
  );
}
