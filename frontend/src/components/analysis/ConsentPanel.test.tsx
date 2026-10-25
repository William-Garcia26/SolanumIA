
    import {
    fireEvent,
    render,
    screen,
    } from "@testing-library/react";

    import {
    beforeEach,
    describe,
    expect,
    it,
    vi,
    } from "vitest";

    import { ConsentPanel } from "./ConsentPanel";
    import { obtenerConsentimiento } from "../../services/consentService";

    describe("Formulario de consentimiento", () => {
    beforeEach(() => {
        localStorage.clear();
    });

    it("muestra las opciones desactivadas inicialmente", () => {
        render(<ConsentPanel onDone={vi.fn()} />);

        const historial = screen.getByRole("checkbox", {
        name: /Guardar historial/i,
        });

        const imagenes = screen.getByRole("checkbox", {
        name: /Guardar también las fotografías/i,
        });

        expect(historial).not.toBeChecked();
        expect(imagenes).not.toBeChecked();
        expect(imagenes).toBeDisabled();
    });

    it("permite continuar sin guardar datos", () => {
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

        expect(obtenerConsentimiento().respondido).toBe(true);
    });

    it("permite autorizar historial y fotografías", () => {
        const onDone = vi.fn();

        render(<ConsentPanel onDone={onDone} />);

        fireEvent.click(
        screen.getByRole("checkbox", {
            name: /Guardar historial/i,
        }),
        );

        fireEvent.click(
        screen.getByRole("checkbox", {
            name: /Guardar también las fotografías/i,
        }),
        );

        fireEvent.click(
        screen.getByRole("button", {
            name: "Confirmar mis opciones",
        }),
        );

        expect(onDone).toHaveBeenCalledWith({
        guardarHistorial: true,
        guardarImagenes: true,
        respondido: true,
        });
    });

    it("no permite guardar fotografías sin historial", () => {
        const onDone = vi.fn();

        render(<ConsentPanel onDone={onDone} />);

        const historial = screen.getByRole("checkbox", {
        name: /Guardar historial/i,
        });

        const imagenes = screen.getByRole("checkbox", {
        name: /Guardar también las fotografías/i,
        });

        fireEvent.click(historial);
        fireEvent.click(imagenes);

        // Retiramos la autorización del historial.
        fireEvent.click(historial);

        expect(imagenes).toBeDisabled();
        expect(imagenes).not.toBeChecked();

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
    });
    });
