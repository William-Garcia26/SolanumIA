
import { fireEvent, render, screen, within } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { describe, expect, it, beforeEach } from "vitest";
import { App } from "./App";

function renderRoute(path: string) {
  return render(
    <MemoryRouter initialEntries={[path]}>
      <App />
    </MemoryRouter>,
  );
}

describe("App navigation", () => {
  beforeEach(() => {
    localStorage.clear();
  });

  it("renders one layout and navigates to analysis", () => {
    renderRoute("/");

    const header = screen.getByRole("banner");
    const nav = screen.getByRole("navigation", {
      name: "Navegación principal",
    });

    fireEvent.click(
      within(nav).getByRole("link", { name: "Analizar" }),
    );

    expect(
      screen.getByRole("heading", {
        name: "Analizar una hoja",
      }),
    ).toBeInTheDocument();

    expect(screen.getAllByRole("banner")).toHaveLength(1);
    expect(screen.getByRole("banner")).toBe(header);
  });

  it("supports direct entry to /analizar", () => {
    renderRoute("/analizar");

    expect(
      screen.getByRole("heading", {
        name: "Antes de empezar: su privacidad",
      }),
    ).toBeInTheDocument();

    expect(
      screen.getByRole("button", {
        name: "Confirmar mis opciones",
      }),
    ).toBeInTheDocument();
  });

  it.each(["resultados", "historial", "acceso"])(
    "keeps /%s pending",
    (path) => {
      renderRoute(`/${path}`);

      expect(
        screen.getByText("Pendiente de integración"),
      ).toBeInTheDocument();

      expect(screen.getAllByRole("banner")).toHaveLength(1);
    },
  );

  it("preserves the 404 page", () => {
    renderRoute("/ruta-inexistente");

    expect(
      screen.getByRole("link", { name: /volver/i }),
    ).toBeInTheDocument();
  });
});
