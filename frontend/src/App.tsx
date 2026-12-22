import { useEffect, useState } from "react";
import { BrowserRouter, Navigate, Route, Routes } from "react-router-dom";
import { apiFetch, type User } from "./lib/api";
import { useAppStore } from "./store/useAppStore";
import { AppShell } from "./components/AppShell";
import { StatusState } from "./components/StatusState";
import { AuthPage } from "./pages/AuthPage";
import { ChatPage } from "./pages/ChatPage";
import { DocumentsPage } from "./pages/DocumentsPage";
import { AgentsPage } from "./pages/AgentsPage";
import { ProvidersPage } from "./pages/ProvidersPage";
import { MemoryPage } from "./pages/MemoryPage";
import { AdminPage } from "./pages/AdminPage";

export function App() {
  const { theme, user, setSession } = useAppStore();
  const [checking, setChecking] = useState(true);

  useEffect(() => {
    document.documentElement.setAttribute("data-theme", theme);
  }, [theme]);

  useEffect(() => {
    let active = true;
    apiFetch<User>("/api/v1/auth/me")
      .then((u) => {
        if (active) setSession(u);
      })
      .catch(() => {
        if (active) setSession(null);
      })
      .finally(() => {
        if (active) setChecking(false);
      });
    return () => {
      active = false;
    };
  }, [setSession]);

  if (checking) {
    return (
      <div className="min-h-screen flex items-center justify-center p-6">
        <StatusState kind="loading" title="Iniciando Aether…" />
      </div>
    );
  }

  return (
    <BrowserRouter>
      {!user ? (
        <Routes>
          <Route path="/auth" element={<AuthPage />} />
          <Route path="*" element={<Navigate to="/auth" replace />} />
        </Routes>
      ) : (
        <AppShell>
          <Routes>
            <Route path="/" element={<ChatPage />} />
            <Route path="/documents" element={<DocumentsPage />} />
            <Route path="/agents" element={<AgentsPage />} />
            <Route path="/providers" element={<ProvidersPage />} />
            <Route path="/memory" element={<MemoryPage />} />
            <Route path="/admin" element={<AdminPage />} />
            <Route path="*" element={<Navigate to="/" replace />} />
          </Routes>
        </AppShell>
      )}
    </BrowserRouter>
  );
}
