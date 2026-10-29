import { afterEach, beforeEach, describe, expect, it } from "vitest";
import { render, screen, within } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import MainDashboard from "./MainDashboard";
import { guardarDemostracion } from "../../test/analysisFixture";
import { sesionAnalisis } from "../../services/analysisSession";

function mostrarDashboard() {
  return render(<MemoryRouter><MainDashboard /></MemoryRouter>);
}

describe("Dashboard principal", () => {
  beforeEach(() => sesionAnalisis.limpiar());
  afterEach(() => sesionAnalisis.limpiar());

  it("muestra un inicio útil sin actividad ni diagnósticos inventados", () => {
    mostrarDashboard();
    expect(screen.getAllByRole("heading", { level: 1 })).toHaveLength(1);
    expect(screen.getByRole("heading", { name: "Todavía no hay una demostración" })).toBeInTheDocument();
    expect(screen.getByText("Gráfico todavía no disponible")).toBeInTheDocument();
    expect(screen.getByText("Sin clasificaciones disponibles")).toBeInTheDocument();
    expect(screen.queryByRole("link", { name: "Ver resultado" })).not.toBeInTheDocument();
    for (const enlace of screen.getAllByRole("link", { name: "Analizar hoja" })) {
      expect(enlace).toHaveAttribute("href", "/dashboard/crops");
    }
    expect(screen.getByRole("link", { name: "Resultados" })).toHaveAttribute("href", "/dashboard/risks");
    expect(screen.getByRole("link", { name: "Recomendaciones" })).toHaveAttribute("href", "/dashboard/ai-predictions");
    expect(screen.getByText(/se eliminan al recargar o cerrar esta pestaña/)).toBeInTheDocument();
  });

  it("presenta la última demostración con una sola fotografía y acceso al resultado", () => {
    const { archivo, resultado } = guardarDemostracion(`hoja-${"tomate".repeat(30)}.png`);
    const view = mostrarDashboard();
    expect(screen.getByText(archivo.name)).toBeInTheDocument();
    const tarjeta = screen.getByText("Fotografías en la sesión").parentElement!;
    expect(within(tarjeta).getByText("1")).toBeInTheDocument();
    expect(screen.getByText(/No se realizó una evaluación/)).toBeInTheDocument();
    expect(screen.getByRole("link", { name: "Ver resultado" })).toHaveAttribute("href", "/dashboard/risks");
    expect(view.container.querySelector("time")).toHaveAttribute("dateTime", resultado.fecha);
  });
});
