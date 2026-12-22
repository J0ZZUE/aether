import { useState, type FormEvent } from "react";
import { Lock, Moon, ShieldCheck, Sun } from "lucide-react";
import { apiFetch, ApiProblemError, type AuthResponse } from "../lib/api";
import { useAppStore } from "../store/useAppStore";

export function AuthPage() {
  const { theme, toggleTheme, setSession } = useAppStore();
  const [mode, setMode] = useState<"login" | "register">("login");
  const [email, setEmail] = useState("");
  const [fullName, setFullName] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault();
    setError(null);
    if (mode === "register" && password.length < 8) {
      setError("La contraseña debe tener al menos 8 caracteres.");
      return;
    }
    setLoading(true);
    try {
      const path = mode === "login" ? "/api/v1/auth/login" : "/api/v1/auth/register";
      const body =
        mode === "login" ? { email, password } : { email, full_name: fullName, password };
      const res = await apiFetch<AuthResponse>(path, {
        method: "POST",
        body: JSON.stringify(body),
      });
      setSession(res.user, res.csrf_token);
    } catch (err) {
      if (err instanceof ApiProblemError) {
        setError(`${err.title}: ${err.message}`);
      } else {
        setError("No se pudo conectar con el servidor de Aether.");
      }
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen flex flex-col">
      <header className="flex items-center justify-between px-6 py-4">
        <div className="flex items-center gap-2.5">
          <div
            className="w-8 h-8 rounded-lg flex items-center justify-center font-semibold text-sm"
            style={{ backgroundColor: "var(--accent)", color: "var(--accent-contrast)" }}
          >
            A
          </div>
          <span className="text-sm font-semibold">Aether</span>
        </div>
        <button
          type="button"
          onClick={toggleTheme}
          aria-label={theme === "light" ? "Activar modo oscuro" : "Activar modo claro"}
          className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg border text-xs font-medium cursor-pointer"
          style={{
            backgroundColor: "var(--bg-surface)",
            borderColor: "var(--border-subtle)",
            color: "var(--text-primary)",
          }}
        >
          {theme === "light" ? <Moon size={13} /> : <Sun size={13} />}
          {theme === "light" ? "Oscuro" : "Claro"}
        </button>
      </header>

      <main className="flex-1 flex items-center justify-center px-6 pb-12">
        <div className="w-full max-w-md rounded-2xl border p-8" style={{ backgroundColor: "var(--bg-surface)", borderColor: "var(--border-subtle)" }}>
          <div className="inline-flex items-center gap-1.5 text-xs font-medium mb-3" style={{ color: "var(--accent)" }}>
            <ShieldCheck size={14} />
            Ecosistema modular de IA
          </div>
          <h1 className="text-2xl font-semibold tracking-tight mb-1">
            {mode === "login" ? "Iniciar sesión" : "Crear cuenta"}
          </h1>
          <p className="text-xs mb-6" style={{ color: "var(--text-secondary)" }}>
            {mode === "login"
              ? "Accede a tus espacios aislados, agentes y documentos RAG."
              : "El primer usuario registrado se configura como administrador inicial."}
          </p>

          <div
            role="tablist"
            className="grid grid-cols-2 p-1 rounded-xl mb-5"
            style={{ backgroundColor: "var(--bg-subtle)" }}
          >
            <button
              type="button"
              role="tab"
              aria-selected={mode === "login"}
              onClick={() => {
                setMode("login");
                setError(null);
              }}
              className="py-1.5 rounded-lg text-xs font-medium cursor-pointer"
              style={{
                backgroundColor: mode === "login" ? "var(--bg-surface)" : "transparent",
                color: mode === "login" ? "var(--text-primary)" : "var(--text-secondary)",
              }}
            >
              Entrar
            </button>
            <button
              type="button"
              role="tab"
              aria-selected={mode === "register"}
              onClick={() => {
                setMode("register");
                setError(null);
              }}
              className="py-1.5 rounded-lg text-xs font-medium cursor-pointer"
              style={{
                backgroundColor: mode === "register" ? "var(--bg-surface)" : "transparent",
                color: mode === "register" ? "var(--text-primary)" : "var(--text-secondary)",
              }}
            >
              Registrarse
            </button>
          </div>

          <form onSubmit={handleSubmit} className="space-y-4">
            {mode === "register" && (
              <div>
                <label htmlFor="auth-name" className="block text-xs font-medium mb-1">
                  Nombre completo
                </label>
                <input
                  id="auth-name"
                  type="text"
                  required
                  minLength={2}
                  value={fullName}
                  onChange={(e) => setFullName(e.target.value)}
                  className="w-full rounded-xl border px-3 py-2 text-sm"
                  style={{ backgroundColor: "var(--bg-canvas)", borderColor: "var(--border-subtle)" }}
                />
              </div>
            )}

            <div>
              <label htmlFor="auth-email" className="block text-xs font-medium mb-1">
                Correo electrónico
              </label>
              <input
                id="auth-email"
                type="email"
                required
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                className="w-full rounded-xl border px-3 py-2 text-sm"
                style={{ backgroundColor: "var(--bg-canvas)", borderColor: "var(--border-subtle)" }}
              />
            </div>

            <div>
              <label htmlFor="auth-password" className="block text-xs font-medium mb-1">
                Contraseña
              </label>
              <input
                id="auth-password"
                type="password"
                required
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                className="w-full rounded-xl border px-3 py-2 text-sm"
                style={{ backgroundColor: "var(--bg-canvas)", borderColor: "var(--border-subtle)" }}
              />
            </div>

            {error && (
              <div
                role="alert"
                className="rounded-xl border px-3 py-2 text-xs"
                style={{ borderColor: "var(--status-error)", color: "var(--status-error)" }}
              >
                {error}
              </div>
            )}

            <button
              type="submit"
              disabled={loading}
              className="w-full py-2.5 rounded-xl text-sm font-medium cursor-pointer disabled:opacity-60"
              style={{ backgroundColor: "var(--accent)", color: "var(--accent-contrast)" }}
            >
              {loading ? "Procesando…" : mode === "login" ? "Iniciar sesión" : "Crear cuenta"}
            </button>
          </form>

          <p className="mt-6 flex items-center justify-center gap-1.5 text-[11px]" style={{ color: "var(--text-secondary)" }}>
            <Lock size={12} />
            Sesiones HttpOnly + protección CSRF + modo local Ollama
          </p>
        </div>
      </main>
    </div>
  );
}
