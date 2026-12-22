import {
  AlertTriangle,
  Ban,
  CheckCircle2,
  Inbox,
  Loader2,
  RefreshCw,
  ShieldAlert,
  WifiOff,
} from "lucide-react";

export type OperationalState =
  | "loading"
  | "empty"
  | "error"
  | "forbidden"
  | "degraded"
  | "partial"
  | "non_destructive_fail"
  | "in_progress";

interface StatusStateProps {
  kind: OperationalState;
  title: string;
  description?: string;
  actionLabel?: string;
  onAction?: () => void;
}

const META: Record<
  OperationalState,
  { color: string; role: "status" | "alert"; spin?: boolean; Icon: typeof Inbox }
> = {
  loading: { color: "var(--text-secondary)", role: "status", spin: true, Icon: Loader2 },
  empty: { color: "var(--text-secondary)", role: "status", Icon: Inbox },
  error: { color: "var(--status-error)", role: "alert", Icon: AlertTriangle },
  forbidden: { color: "var(--status-error)", role: "alert", Icon: Ban },
  degraded: { color: "var(--status-warn)", role: "status", Icon: WifiOff },
  partial: { color: "var(--status-warn)", role: "status", Icon: ShieldAlert },
  non_destructive_fail: { color: "var(--status-warn)", role: "alert", Icon: CheckCircle2 },
  in_progress: { color: "var(--accent)", role: "status", spin: true, Icon: Loader2 },
};

export function StatusState({ kind, title, description, actionLabel, onAction }: StatusStateProps) {
  const { color, role, spin, Icon } = META[kind];
  return (
    <div
      role={role}
      data-state-kind={kind}
      className="rounded-xl border p-6 flex flex-col items-center justify-center text-center gap-2"
      style={{
        backgroundColor: "var(--bg-surface)",
        borderColor: "var(--border-subtle)",
      }}
    >
      <Icon size={20} className={spin ? "animate-spin" : ""} style={{ color }} />
      <p className="text-sm font-medium" style={{ color: "var(--text-primary)" }}>
        {title}
      </p>
      {description && (
        <p className="text-xs max-w-md" style={{ color: "var(--text-secondary)" }}>
          {description}
        </p>
      )}
      {actionLabel && onAction && (
        <button
          type="button"
          onClick={onAction}
          className="mt-2 inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg border text-xs font-medium cursor-pointer"
          style={{
            backgroundColor: "var(--bg-subtle)",
            borderColor: "var(--border-subtle)",
            color: "var(--text-primary)",
          }}
        >
          <RefreshCw size={12} />
          {actionLabel}
        </button>
      )}
    </div>
  );
}
