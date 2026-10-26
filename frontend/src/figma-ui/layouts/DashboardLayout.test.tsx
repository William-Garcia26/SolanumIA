
import { describe, expect, it } from "vitest";
import { fireEvent, render, screen } from "@testing-library/react";
import { MemoryRouter, Route, Routes } from "react-router-dom";

import DashboardLayout from "./DashboardLayout";

function mostrarDashboard() {
    render(
        <MemoryRouter initialEntries={["/dashboard"]}>
            <Routes>
                <Route path="/dashboard" element={<DashboardLayout />}>
                    <Route index element={<p>Página principal</p>} />
                    <Route path="crops" element={<p>Página de análisis</p>} />
                    <Route path="risks" element={<p>Página de resultados</p>} />
                    <Route path="profile" element={<p>Página de perfil</p>} />
                </Route>
            </Routes>
        </MemoryRouter>
    );
}

describe("Navegación de SolanumIA", () => {
    it("muestra la página principal y el nombre correcto", () => {
        mostrarDashboard();

        expect(
            screen.getByRole("heading", { name: "SolanumIA" })
        ).toBeInTheDocument();

        expect(
            screen.getByText("Página principal")
        ).toBeInTheDocument();
    });

    it("permite navegar a Analizar hoja", () => {
        mostrarDashboard();

        fireEvent.click(
            screen.getByRole("button", { name: "Analizar hoja" })
        );

        expect(
            screen.getByText("Página de análisis")
        ).toBeInTheDocument();

        expect(
            screen.getByRole("button", { name: "Analizar hoja" })
        ).toHaveAttribute("aria-current", "page");
    });

    it("permite abrir el perfil desde la barra superior", () => {
        mostrarDashboard();

        fireEvent.click(
            screen.getByRole("button", {
                name: "Abrir perfil de demostración",
            })
        );

        expect(
            screen.getByText("Página de perfil")
        ).toBeInTheDocument();
    });
});
