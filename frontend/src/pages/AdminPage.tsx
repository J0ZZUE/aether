import { useQuery } from "@tanstack/react-query";
import { apiFetch, type AuditLog, type Quota, type UsageSummary } from "../lib/api";
import { useAppStore } from "../store/useAppStore";
import { StatusState } from "../components/StatusState";

export function AdminPage() {
  const wsId = useAppStore((s) => s.activeWorkspaceId);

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

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-xl font-semibold">Administración y Auditoría</h2>
        <p className="text-xs" style={{ color: "var(--text-secondary)" }}>
          Consumo acumulado, límites FinOps y registro de operaciones sensibles (UTC).
        </p>
      </div>

      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        {[
          { label: "Ejecuciones", value: usageQuery.data?.total_runs ?? 0 },
          { label: "Tokens entrada", value: usageQuery.data?.tokens_in ?? 0 },
          { label: "Tokens salida", value: usageQuery.data?.tokens_out ?? 0 },
          {
            label: "Cuota diaria",
            value: quotaQuery.data?.max_tokens_daily?.toLocaleString() ?? "—",
          },
        ].map((card) => (
          <div
            key={card.label}
            className="rounded-xl border p-4"
            style={{ backgroundColor: "var(--bg-surface)", borderColor: "var(--border-subtle)" }}
          >
            <p className="text-xs" style={{ color: "var(--text-secondary)" }}>
              {card.label}
            </p>
            <p className="text-xl font-semibold mt-1">{card.value}</p>
          </div>
        ))}
      </div>

      <section className="space-y-3">
        <h3 className="text-sm font-semibold">Eventos de auditoría recientes</h3>
        {auditQuery.isError && (
          <StatusState
            kind="forbidden"
            title="Acceso restringido"
            description="Solo los administradores del espacio pueden consultar los registros de auditoría."
          />
        )}
        {!auditQuery.isError && (auditQuery.data || []).length === 0 && (
          <StatusState kind="empty" title="Sin eventos registrados" />
        )}
        {(auditQuery.data || []).length > 0 && (
          <div className="rounded-xl border overflow-x-auto" style={{ backgroundColor: "var(--bg-surface)", borderColor: "var(--border-subtle)" }}>
            <table className="w-full text-xs">
              <thead>
                <tr className="border-b text-left" style={{ borderColor: "var(--border-subtle)", color: "var(--text-secondary)" }}>
                  <th className="px-4 py-2.5">Acción</th>
                  <th className="px-4 py-2.5">Recurso</th>
                  <th className="px-4 py-2.5">Fecha</th>
                </tr>
              </thead>
              <tbody>
                {(auditQuery.data || []).map((log) => (
                  <tr key={log.id} className="border-b last:border-b-0" style={{ borderColor: "var(--border-subtle)" }}>
                    <td className="px-4 py-2.5 font-mono">{log.action}</td>
                    <td className="px-4 py-2.5">{log.resource_type}</td>
                    <td className="px-4 py-2.5" style={{ color: "var(--text-secondary)" }}>
                      {new Date(log.created_at).toLocaleString()}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>
    </div>
  );
}
