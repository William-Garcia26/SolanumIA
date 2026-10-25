

import { fireEvent, render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { beforeEach, describe, expect, it } from "vitest";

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

  it("abre el dashboard de Hilary y navega a Analizar hoja", async () => {
    renderRoute("/");

    // La ruta principal ahora redirige al dashboard.
    expect(
      await screen.findByRole("heading", {
        name: "Cuidá tu cultivo desde la primera señal",
      }),
    ).toBeInTheDocument();

    // Navegación del menú lateral de Hilary.
    fireEvent.click(
      screen.getByRole("button", {
        name: "Analizar hoja",
      }),
    );

    // Debe abrir nuestra pantalla integrada.
    expect(
      screen.getByRole("heading", {
        name: "Analizar hoja",
        level: 1,
      }),
    ).toBeInTheDocument();

    // Solo debe existir un encabezado principal.
    expect(screen.getAllByRole("banner")).toHaveLength(1);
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

  it("shows the empty results page at /resultados", () => {
    renderRoute("/resultados");

    expect(
      screen.getByRole("heading", {
        name: "Resultado del análisis",
      }),
    ).toBeInTheDocument();

    expect(
      screen.getByText("Aún no hay un resultado para mostrar."),
    ).toBeInTheDocument();

    expect(
      screen.getByRole("link", {
        name: "Seleccionar una fotografía",
      }),
    ).toHaveAttribute("href", "/analizar");

    expect(screen.getAllByRole("banner")).toHaveLength(1);
  });

  it.each(["historial", "acceso"])(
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
