import { useState, type FormEvent } from "react";
import { Cpu, Lock, Moon, ShieldCheck, Sparkles, Sun } from "lucide-react";
import { apiFetch, ApiProblemError, type AuthResponse } from "../lib/api";
import { useAppStore } from "../store/useAppStore";
import { AetherLogo } from "../components/AetherLogo";

function passwordStrength(pw: string): { score: number; label: string; color: string } {
  let score = 0;
  if (pw.length >= 8) score += 1;
  if (/[A-Z]/.test(pw) && /[a-z]/.test(pw)) score += 1;
  if (/\d/.test(pw)) score += 1;
  if (/[^A-Za-z0-9]/.test(pw)) score += 1;
  if (score <= 1) return { score, label: "Débil", color: "var(--status-error)" };
  if (score <= 2) return { score, label: "Media", color: "var(--status-warn)" };
  return { score, label: "Fuerte", color: "var(--status-ok)" };
}

export function AuthPage() {
  const { theme, toggleTheme, setSession } = useAppStore();
  const [mode, setMode] = useState<"login" | "register">("login");
  const [email, setEmail] = useState("");
  const [fullName, setFullName] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  const strength = passwordStrength(password);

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
    <div className="min-h-screen flex flex-col aether-auth-backdrop">
      <header className="flex items-center justify-between px-6 py-4 max-w-6xl w-full mx-auto">
        <div className="flex items-center gap-2.5">
          <AetherLogo size={32} />
          <div>
            <span className="text-sm font-bold tracking-tight block leading-none">Aether</span>
            <span className="text-[11px]" style={{ color: "var(--text-secondary)" }}>
              AI Observatory
            </span>
          </div>
        </div>
        <button
          type="button"
          onClick={toggleTheme}
          aria-label={theme === "light" ? "Activar modo oscuro" : "Activar modo claro"}
          className="aether-btn-ghost inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-medium cursor-pointer"
        >
          {theme === "light" ? <Moon size={13} /> : <Sun size={13} />}
          {theme === "light" ? "Oscuro" : "Claro"}
        </button>
      </header>

      <main className="flex-1 flex items-center justify-center px-6 pb-12">
        <div className="w-full max-w-5xl grid grid-cols-1 lg:grid-cols-12 gap-8 items-center">
          <section className="hidden lg:flex lg:col-span-6 flex-col gap-6 pr-4 aether-enter">
            <div
              className="inline-flex items-center gap-2 w-fit px-3 py-1 rounded-full text-xs font-medium border"
              style={{
                backgroundColor: "var(--accent-soft)",
                borderColor: "var(--border-subtle)",
                color: "var(--accent)",
              }}
            >
              <Sparkles size={13} />
              Observatorio IA · v0.2.0 · Zero-Trust
            </div>
            <h2 className="text-4xl font-extrabold tracking-tight leading-[1.12]">
              Inteligencia artificial modular,{" "}
              <span style={{ color: "var(--accent)" }}>con rigor de producción.</span>
            </h2>
            <p className="text-sm leading-relaxed" style={{ color: "var(--text-secondary)" }}>
              Unifica modelos locales (Ollama) y proveedores cloud, agentes con permisos
              default-deny y RAG híbrido con citas verificables dentro de espacios aislados.
            </p>

            <div className="space-y-3 pt-1">
              {[
                {
                  Icon: Cpu,
                  title: "Multi-proveedor sin lock-in",
                  desc: "Ollama (Apache-2.0), OpenAI-compatible, Anthropic y Google Gemini.",
                },
                {
                  Icon: ShieldCheck,
                  title: "Seguridad OWASP LLM Top 10",
                  desc: "AES-256-GCM, SSRF post-DNS, anti-zip-bomb y contexto untrusted.",
                },
                {
                  Icon: Lock,
                  title: "Zero-Trust en sesiones",
                  desc: "Argon2id, cookies HttpOnly rotatorias y verificación CSRF double-submit.",
                },
              ].map(({ Icon, title, desc }) => (
                <div key={title} className="aether-card aether-card-hover rounded-2xl p-4 flex items-start gap-3.5">
                  <div
                    className="w-9 h-9 rounded-xl flex items-center justify-center shrink-0"
                    style={{ backgroundColor: "var(--accent-soft)", color: "var(--accent)" }}
                  >
                    <Icon size={17} />
                  </div>
                  <div>
                    <p className="text-sm font-semibold">{title}</p>
                    <p className="text-xs mt-0.5" style={{ color: "var(--text-secondary)" }}>
                      {desc}
                    </p>
                  </div>
                </div>
              ))}
            </div>
          </section>

          <section className="lg:col-span-6 aether-enter">
            <div className="aether-card rounded-3xl p-8 max-w-md w-full mx-auto">
              <div className="inline-flex items-center gap-1.5 text-xs font-semibold mb-2" style={{ color: "var(--accent)" }}>
                <ShieldCheck size={14} />
                Acceso seguro
              </div>
              <h1 className="text-2xl font-bold tracking-tight mb-1">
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
                  className="py-1.5 rounded-lg text-xs font-semibold cursor-pointer transition-all"
                  style={{
                    backgroundColor: mode === "login" ? "var(--bg-surface)" : "transparent",
                    color: mode === "login" ? "var(--text-primary)" : "var(--text-secondary)",
                    boxShadow: mode === "login" ? "var(--shadow-card)" : "none",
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
                  className="py-1.5 rounded-lg text-xs font-semibold cursor-pointer transition-all"
                  style={{
                    backgroundColor: mode === "register" ? "var(--bg-surface)" : "transparent",
                    color: mode === "register" ? "var(--text-primary)" : "var(--text-secondary)",
                    boxShadow: mode === "register" ? "var(--shadow-card)" : "none",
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
                      className="aether-input w-full rounded-xl px-3.5 py-2.5 text-sm"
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
                    className="aether-input w-full rounded-xl px-3.5 py-2.5 text-sm"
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
                    className="aether-input w-full rounded-xl px-3.5 py-2.5 text-sm"
                  />
                  {mode === "register" && password.length > 0 && (
                    <div className="mt-2 space-y-1">
                      <div className="grid grid-cols-4 gap-1">
                        {[1, 2, 3, 4].map((step) => (
                          <div
                            key={step}
                            className="h-1 rounded-full transition-colors"
                            style={{
                              backgroundColor:
                                step <= strength.score ? strength.color : "var(--bg-subtle)",
                            }}
                          />
                        ))}
                      </div>
                      <p className="text-[11px]" style={{ color: strength.color }}>
                        Fortaleza: {strength.label}
                      </p>
                    </div>
                  )}
                </div>

                {error && (
                  <div
                    role="alert"
                    className="rounded-xl border px-3 py-2 text-xs"
                    style={{
                      backgroundColor: "var(--status-error-soft)",
                      borderColor: "var(--status-error)",
                      color: "var(--status-error)",
                    }}
                  >
                    {error}
                  </div>
                )}

                <button
                  type="submit"
                  disabled={loading}
                  className="aether-btn-primary w-full py-2.5 rounded-xl text-sm font-semibold cursor-pointer disabled:opacity-60"
                >
                  {loading ? "Procesando…" : mode === "login" ? "Iniciar sesión" : "Crear cuenta"}
                </button>
              </form>

              <p
                className="mt-6 flex items-center justify-center gap-1.5 text-[11px]"
                style={{ color: "var(--text-secondary)" }}
              >
                <Lock size={12} />
                Sesiones HttpOnly · CSRF · Ollama local
              </p>
            </div>
          </section>
        </div>
      </main>
    </div>
  );
}
