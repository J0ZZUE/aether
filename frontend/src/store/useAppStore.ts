import { create } from "zustand";
import { setCsrfToken, type User } from "../lib/api";

interface AppState {
  theme: "light" | "dark";
  user: User | null;
  activeWorkspaceId: string | null;
  setTheme: (theme: "light" | "dark") => void;
  toggleTheme: () => void;
  setSession: (user: User | null, csrfToken?: string | null) => void;
  setActiveWorkspaceId: (workspaceId: string | null) => void;
}

function getInitialTheme(): "light" | "dark" {
  try {
    return localStorage.getItem("aether-theme") === "dark" ? "dark" : "light";
  } catch {
    return "light";
  }
}

export const useAppStore = create<AppState>((set) => ({
  theme: getInitialTheme(),
  user: null,
  activeWorkspaceId: null,
  setTheme: (theme) => {
    document.documentElement.setAttribute("data-theme", theme);
    try {
      localStorage.setItem("aether-theme", theme);
    } catch {
      // ignore storage errors
    }
    set({ theme });
  },
  toggleTheme: () =>
    set((state) => {
      const next = state.theme === "light" ? "dark" : "light";
      document.documentElement.setAttribute("data-theme", next);
      try {
        localStorage.setItem("aether-theme", next);
      } catch {
        // ignore storage errors
      }
      return { theme: next };
    }),
  setSession: (user, csrfToken = null) => {
    if (csrfToken !== undefined) setCsrfToken(csrfToken);
    set({ user });
  },
  setActiveWorkspaceId: (activeWorkspaceId) => set({ activeWorkspaceId }),
}));
