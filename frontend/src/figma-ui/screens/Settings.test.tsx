
import { beforeEach, describe, expect, it, vi } from "vitest";
import { fireEvent, render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";

import Settings from "./Settings";
import { obtenerConsentimiento } from "../../services/consentService";

describe("Configuración de SolanumIA", () => {
    beforeEach(() => {
        localStorage.clear();
        vi.restoreAllMocks();
    });

    it("muestra el consentimiento pendiente inicialmente", () => {
        render(
            <MemoryRouter>
                <Settings />
            </MemoryRouter>
        );

        expect(screen.getByText("Pendiente")).toBeInTheDocument();

        expect(
            screen.getByRole("button", {
                name: /Revocar consentimiento/i,
            })
        ).toBeDisabled();
    });

    it("permite revocar el consentimiento registrado", () => {
        localStorage.setItem(
            "solanum.consent",
            JSON.stringify({
                guardarHistorial: false,
                guardarImagenes: false,
                respondido: true,
            })
        );

        render(
            <MemoryRouter>
                <Settings />
            </MemoryRouter>
        );

        expect(
            screen.getByText("Opciones respondidas")
        ).toBeInTheDocument();

        fireEvent.click(
            screen.getByRole("button", {
                name: /Revocar consentimiento/i,
            })
        );

        expect(screen.getByText("Pendiente")).toBeInTheDocument();

        expect(obtenerConsentimiento()).toEqual({
            guardarHistorial: false,
            guardarImagenes: false,
            respondido: false,
        });

        expect(
            screen.getByRole("button", {
                name: /Revocar consentimiento/i,
            })
        ).toBeDisabled();
    });
});
