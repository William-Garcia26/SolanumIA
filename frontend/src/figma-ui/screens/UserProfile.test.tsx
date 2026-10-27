import { afterEach, beforeEach, describe, expect, it } from "vitest";
import { render, screen, within } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import UserProfile from "./UserProfile";
import { guardarDemostracion } from "../../test/analysisFixture";
import { sesionAnalisis } from "../../services/analysisSession";

function mostrarPerfil() {
  return render(<MemoryRouter><UserProfile /></MemoryRouter>);
}

describe("Perfil de demostración", () => {
  beforeEach(() => sesionAnalisis.limpiar());
  afterEach(() => sesionAnalisis.limpiar());

  it("explica el acceso sin cuenta y permite comenzar si no hay actividad", () => {
    mostrarPerfil();
    expect(screen.getByRole("heading", { name: "Perfil", level: 1 })).toBeInTheDocument();
    expect(screen.getByText("Sin cuenta de usuario")).toBeInTheDocument();
    expect(screen.getByText("No registrado")).toBeInTheDocument();
    expect(screen.getByRole("heading", { name: "Sin actividad disponible", level: 3 })).toBeInTheDocument();
    expect(screen.getByText(/Los datos temporales se eliminan/)).toBeInTheDocument();
    expect(screen.getByRole("link", { name: "Analizar hoja" })).toHaveAttribute("href", "/dashboard/crops");
    expect(screen.queryByRole("link", { name: "Ver resultado" })).not.toBeInTheDocument();
    expect(screen.queryByRole("textbox")).not.toBeInTheDocument();
  });

  it("muestra la actividad temporal con su fecha y permite consultar el resultado", () => {
    const { archivo, resultado } = guardarDemostracion(`hoja-${"tomate".repeat(30)}.png`);
    const view = mostrarPerfil();
    expect(screen.getByText(archivo.name)).toBeInTheDocument();
    const tarjeta = screen.getByText("Fotografías en sesión").parentElement!;
    expect(within(tarjeta).getByText("1")).toBeInTheDocument();
    expect(screen.queryByText("Sin actividad disponible")).not.toBeInTheDocument();
    expect(screen.getByRole("link", { name: "Ver resultado" })).toHaveAttribute("href", "/dashboard/risks");
    expect(view.container.querySelector("time")).toHaveAttribute("dateTime", resultado.fecha);
    expect(screen.getByText("No disponibles")).toBeInTheDocument();
  });

  it("ofrece enlaces a configuración y recomendaciones", () => {
    mostrarPerfil();
    expect(screen.getByRole("link", { name: "Configuración" })).toHaveAttribute("href", "/dashboard/settings");
    expect(screen.getByRole("link", { name: "Recomendaciones" })).toHaveAttribute("href", "/dashboard/ai-predictions");
  });
});
