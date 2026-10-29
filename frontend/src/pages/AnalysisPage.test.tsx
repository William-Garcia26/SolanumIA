
import {
    fireEvent,
    render,
    screen,
    } from "@testing-library/react";
    import { MemoryRouter } from "react-router-dom";
    import {
    afterEach,
    beforeEach,
    describe,
    expect,
    it,
    vi,
} from "vitest";

import { AnalysisPage } from "./AnalysisPage";
import { sesionAnalisis } from "../services/analysisSession";

    function crearImagen(
    nombre: string,
    tipo: string,
    tamano: number,
    ) {
    return new File(
        [new Uint8Array(tamano)],
        nombre,
        { type: tipo },
    );
    }

    function prepararPagina() {
    render(
        <MemoryRouter>
        <AnalysisPage />
        </MemoryRouter>,
    );

    fireEvent.click(
        screen.getByRole("button", {
        name: "Confirmar mis opciones",
        }),
    );

    return screen.getByLabelText("Cargar fotografía");
    }

    describe("Carga y validación de fotografías", () => {
    beforeEach(() => {
        localStorage.clear();
        sesionAnalisis.limpiar();

        vi.stubGlobal(
        "URL",
        class extends URL {
            static createObjectURL = vi.fn(
            () => "blob:imagen-de-prueba",
            );

            static revokeObjectURL = vi.fn();
        },
        );
    });

    afterEach(() => {
        sesionAnalisis.limpiar();
        localStorage.clear();
        vi.unstubAllGlobals();
    });

    it("rechaza formatos no permitidos", () => {
        const input = prepararPagina();

        const imagen = crearImagen(
        "archivo.gif",
        "image/gif",
        20 * 1024,
        );

        fireEvent.change(input, {
        target: { files: [imagen] },
        });

        expect(
        screen.getByRole("alert"),
        ).toHaveTextContent(
        "Seleccione una fotografía JPG, PNG o WEBP.",
        );
    });

    it("rechaza fotografías mayores de 8 MB", () => {
        const input = prepararPagina();

        const imagen = crearImagen(
        "hoja.jpg",
        "image/jpeg",
        8 * 1024 * 1024 + 1,
        );

        fireEvent.change(input, {
        target: { files: [imagen] },
        });

        expect(
        screen.getByRole("alert"),
        ).toHaveTextContent(
        "La fotografía no debe superar los 8 MB.",
        );
    });

    it("rechaza fotografías demasiado pequeñas", () => {
        const input = prepararPagina();

        const imagen = crearImagen(
        "hoja.jpg",
        "image/jpeg",
        1024,
        );

        fireEvent.change(input, {
        target: { files: [imagen] },
        });

        expect(
        screen.getByRole("alert"),
        ).toHaveTextContent(
        "La fotografía es demasiado pequeña.",
        );
    });

    it("permite seleccionar una fotografía válida", () => {
        const input = prepararPagina();

        const imagen = crearImagen(
        "hoja-tomate.jpg",
        "image/jpeg",
        20 * 1024,
        );

        fireEvent.change(input, {
        target: { files: [imagen] },
        });

        expect(
        screen.getByText("Archivo: hoja-tomate.jpg"),
        ).toBeInTheDocument();

        expect(
        screen.getByRole("button", {
            name: "Probar análisis (demo)",
        }),
        ).toBeInTheDocument();
    });

    it("permite eliminar la fotografía seleccionada", () => {
        const input = prepararPagina();

        const imagen = crearImagen(
        "hoja-tomate.jpg",
        "image/jpeg",
        20 * 1024,
        );

        fireEvent.change(input, {
        target: { files: [imagen] },
        });

        fireEvent.click(
        screen.getByRole("button", {
            name: "Eliminar fotografía",
        }),
        );

        expect(
        screen.queryByText("Archivo: hoja-tomate.jpg"),
        ).not.toBeInTheDocument();

        expect(
        screen.getByRole("button", {
            name: "Cargar desde galería",
        }),
        ).toBeInTheDocument();
    });
});
