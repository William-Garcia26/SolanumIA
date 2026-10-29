import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { fireEvent, render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import Results from "./RiskDetection";
import { guardarDemostracion } from "../../test/analysisFixture";
import { sesionAnalisis } from "../../services/analysisSession";

const createUrl = vi.fn(() => "blob:hoja-prueba");
const revokeUrl = vi.fn();
function mostrarResultados() {
  return render(<MemoryRouter><Results /></MemoryRouter>);
}

describe("Resultados de la demostración", () => {
  beforeEach(() => {
    sesionAnalisis.limpiar();
    createUrl.mockReset().mockReturnValue("blob:hoja-prueba");
    revokeUrl.mockReset();
    const OriginalURL = URL;
    vi.stubGlobal("URL", class extends OriginalURL {
      static createObjectURL = createUrl;
      static revokeObjectURL = revokeUrl;
    });
  });
  afterEach(() => {
    sesionAnalisis.limpiar();
    vi.unstubAllGlobals();
  });

  it("explica la ausencia de datos y permite comenzar otra demostración", () => {
    mostrarResultados();
    expect(screen.getByRole("heading", { name: "No hay resultados disponibles" })).toBeInTheDocument();
    expect(screen.getByText(/se eliminan al recargar o cerrar esta pestaña/)).toBeInTheDocument();
    expect(screen.getByRole("link", { name: "Analizar hoja" })).toHaveAttribute("href", "/dashboard/crops");
    expect(screen.queryByRole("img")).not.toBeInTheDocument();
    expect(createUrl).not.toHaveBeenCalled();
  });

  it("muestra la fotografía, el nombre completo y la fecha sin inventar diagnósticos", () => {
    const nombre = `hoja-${"tomate".repeat(30)}.png`;
    const { archivo, resultado } = guardarDemostracion(nombre);
    const view = mostrarResultados();
    expect(screen.getAllByRole("heading", { level: 1 })).toHaveLength(1);
    expect(screen.getByRole("img", { name: "Fotografía utilizada en la demostración" })).toHaveAttribute("src", "blob:hoja-prueba");
    expect(screen.getByText(nombre, { exact: false })).toBeInTheDocument();
    expect(screen.getByText("No realizada")).toBeInTheDocument();
    expect(view.container.querySelector("time")).toHaveAttribute("dateTime", resultado.fecha);
    expect(createUrl).toHaveBeenCalledWith(archivo);
    expect(screen.getByRole("link", { name: "Analizar otra hoja" })).toHaveAttribute("href", "/dashboard/crops");
    view.unmount();
    expect(revokeUrl).toHaveBeenCalledWith("blob:hoja-prueba");
  });

  it("conserva la información y ofrece otra fotografía si falla la vista previa", () => {
    guardarDemostracion();
    mostrarResultados();
    fireEvent.error(screen.getByRole("img"));
    expect(screen.getByRole("status")).toHaveTextContent("No se pudo mostrar la fotografía");
    expect(screen.getByRole("heading", { name: "Información del resultado" })).toBeInTheDocument();
    expect(screen.getByRole("link", { name: "Analizar otra hoja" })).toBeInTheDocument();
    expect(screen.queryByRole("img")).not.toBeInTheDocument();
  });

  it("maneja un navegador que no puede crear la vista previa", () => {
    guardarDemostracion();
    createUrl.mockImplementation(() => { throw new Error("Vista previa no disponible"); });
    mostrarResultados();
    expect(screen.getByRole("status")).toHaveTextContent("No se pudo mostrar la fotografía");
    expect(screen.getByText("No realizada")).toBeInTheDocument();
  });
});
