
import { describe, expect, it } from "vitest";
import { fireEvent, render, screen, waitFor, within } from "@testing-library/react";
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
            screen.getByText("SolanumIA")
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

    it("mantiene el foco dentro del menú y lo devuelve al cerrar con Escape", async () => {
        mostrarDashboard();
        const abrir = screen.getByRole("button", { name: "Abrir menú" });
        expect(abrir).toHaveAttribute("aria-expanded", "false");
        expect(screen.queryByRole("dialog")).not.toBeInTheDocument();
        fireEvent.click(abrir);
        const menu = screen.getByRole("dialog", { name: "Menú principal" });
        const cerrar = within(menu).getByRole("button", { name: "Cerrar menú" });
        await waitFor(() => expect(cerrar).toHaveFocus());
        fireEvent.keyDown(cerrar, { key: "Tab", shiftKey: true });
        expect(within(menu).getByRole("button", { name: "Configuración" })).toHaveFocus();
        fireEvent.keyDown(document.activeElement!, { key: "Tab" });
        expect(cerrar).toHaveFocus();
        fireEvent.keyDown(menu, { key: "Escape" });
        await waitFor(() => expect(abrir).toHaveFocus());
        expect(screen.queryByRole("dialog")).not.toBeInTheDocument();
        expect(abrir).toHaveAttribute("aria-expanded", "false");
    });

    it("cierra el menú después de navegar y enfoca el contenido de la nueva pantalla", async () => {
        mostrarDashboard();
        fireEvent.click(screen.getByRole("button", { name: "Abrir menú" }));
        const menu = screen.getByRole("dialog", { name: "Menú principal" });
        fireEvent.click(within(menu).getByRole("button", { name: "Resultados" }));
        expect(screen.getByText("Página de resultados")).toBeInTheDocument();
        await waitFor(() => expect(screen.getByRole("main", { name: "Resultados" })).toHaveFocus());
        expect(screen.queryByRole("dialog")).not.toBeInTheDocument();
        expect(screen.getByRole("link", { name: "Ir al contenido principal" })).toHaveAttribute("href", "#dashboard-content");
    });
});
