import { render, screen, fireEvent } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import { AuthPage } from "./pages/AuthPage";
import { StatusState, type OperationalState } from "./components/StatusState";

describe("Aether Frontend", () => {
  it("renders AuthPage with Login/Register tabs and toggles dark theme", () => {
    render(<AuthPage />);
    expect(screen.getByRole("heading", { name: "Iniciar sesión" })).toBeInTheDocument();

    fireEvent.click(screen.getByRole("tab", { name: "Registrarse" }));
    expect(screen.getByRole("heading", { name: "Crear cuenta" })).toBeInTheDocument();
    expect(screen.getByLabelText("Nombre completo")).toBeInTheDocument();

    fireEvent.click(screen.getByRole("button", { name: "Activar modo oscuro" }));
    expect(document.documentElement.getAttribute("data-theme")).toBe("dark");
  });

  it("renders all 8 mandatory operational states", () => {
    const kinds: OperationalState[] = [
      "loading",
      "empty",
      "error",
      "forbidden",
      "degraded",
      "partial",
      "non_destructive_fail",
      "in_progress",
    ];
    for (const kind of kinds) {
      const { unmount } = render(<StatusState kind={kind} title={`Estado ${kind}`} />);
      expect(screen.getByText(`Estado ${kind}`)).toBeInTheDocument();
      unmount();
    }
  });
});
