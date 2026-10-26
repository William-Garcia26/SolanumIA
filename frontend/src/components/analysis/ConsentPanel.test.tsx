
import { beforeEach, describe, expect, it, vi } from "vitest";
import { fireEvent, render, screen } from "@testing-library/react";

import { ConsentPanel } from "./ConsentPanel";
import { obtenerConsentimiento } from "../../services/consentService";

describe("Formulario de consentimiento", () => {
    beforeEach(() => {
        localStorage.clear();
        vi.restoreAllMocks();
    });

    it("muestra la información de privacidad", () => {
        render(<ConsentPanel onDone={vi.fn()} />);

        expect(
            screen.getByRole("heading", {
                name: "Antes de empezar: su privacidad",
            }),
        ).toBeInTheDocument();

        expect(
            screen.getByText(/no se guarda un historial permanente/i),
        ).toBeInTheDocument();

        expect(
            screen.queryAllByRole("checkbox"),
        ).toHaveLength(0);
    });

    it("permite continuar sin guardar historial ni fotografías", () => {
        const onDone = vi.fn();

        render(<ConsentPanel onDone={onDone} />);

        fireEvent.click(
            screen.getByRole("button", {
                name: "Confirmar mis opciones",
            }),
        );

        expect(onDone).toHaveBeenCalledWith({
            guardarHistorial: false,
            guardarImagenes: false,
            respondido: true,
        });

        expect(obtenerConsentimiento()).toEqual({
            guardarHistorial: false,
            guardarImagenes: false,
            respondido: true,
        });
    });

    it("desactiva las preferencias antiguas de almacenamiento", () => {
        localStorage.setItem(
            "solanum.consent",
            JSON.stringify({
                guardarHistorial: true,
                guardarImagenes: true,
                respondido: true,
            }),
        );

        render(<ConsentPanel onDone={vi.fn()} />);

        fireEvent.click(
            screen.getByRole("button", {
                name: "Confirmar mis opciones",
            }),
        );

        expect(obtenerConsentimiento()).toEqual({
            guardarHistorial: false,
            guardarImagenes: false,
            respondido: true,
        });
    });

    it("muestra un error si no puede guardar el consentimiento", () => {
        const onDone = vi.fn();

        vi.spyOn(Storage.prototype, "setItem").mockImplementation(() => {
            throw new Error("Almacenamiento no disponible");
        });

        render(<ConsentPanel onDone={onDone} />);

        fireEvent.click(
            screen.getByRole("button", {
                name: "Confirmar mis opciones",
            }),
        );

        expect(
            screen.getByRole("alert"),
        ).toHaveTextContent(
            "No fue posible registrar sus opciones de privacidad.",
        );

        expect(onDone).not.toHaveBeenCalled();
    });
});
