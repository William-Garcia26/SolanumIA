
import {
    afterEach,
    beforeEach,
    describe,
    expect,
    it,
    vi,
} from "vitest";

import {
    fireEvent,
    render,
    screen,
} from "@testing-library/react";

import { MemoryRouter } from "react-router-dom";

import Reports from "./Reports";
import { sesionAnalisis } from "../../services/analysisSession";
import type { ResultadoAnalisis } from "../../types/analysis";

function guardarAnalisisPrueba() {
    const archivo = new File(
        [new Uint8Array(12 * 1024)],
        "hoja-prueba.png",
        { type: "image/png" }
    );

    const resultado: ResultadoAnalisis = {
        id: "reporte-prueba",
        fecha: "2026-10-25T12:00:00.000Z",
        categoria: "no_concluyente",
        etiqueta: "Sin diagnóstico: demostración",
        confianza: 0,
        incertidumbre: 1,
        concluyente: false,
        demo: true,
    };

    sesionAnalisis.guardar(resultado, archivo);
}

function mostrarReportes() {
    render(
        <MemoryRouter>
            <Reports />
        </MemoryRouter>
    );
}

describe("Reportes de SolanumIA", () => {
    beforeEach(() => {
        sesionAnalisis.limpiar();
    });

    afterEach(() => {
        sesionAnalisis.limpiar();
        vi.restoreAllMocks();
        vi.unstubAllGlobals();
    });

    it("muestra un mensaje cuando no existen reportes", () => {
        mostrarReportes();

        expect(
            screen.getByText("Todavía no hay reportes")
        ).toBeInTheDocument();

        expect(
            screen.queryByRole("button", {
                name: "Exportar TXT",
            })
        ).not.toBeInTheDocument();
    });

    it("permite buscar y consultar los detalles del reporte", () => {
        guardarAnalisisPrueba();
        mostrarReportes();

        expect(
            screen.getByText("hoja-prueba.png")
        ).toBeInTheDocument();

        // Buscar un archivo inexistente.
        fireEvent.change(
            screen.getByLabelText("Buscar archivo"),
            {
                target: { value: "archivo-inexistente" },
            }
        );

        expect(
            screen.getByText("No se encontraron coincidencias")
        ).toBeInTheDocument();

        // Restaurar la búsqueda.
        fireEvent.change(
            screen.getByLabelText("Buscar archivo"),
            {
                target: { value: "hoja" },
            }
        );

        expect(
            screen.getByText("hoja-prueba.png")
        ).toBeInTheDocument();

        // Abrir los detalles.
        fireEvent.click(
            screen.getByRole("button", {
                name: "Ver detalles",
            })
        );

        expect(
            screen.getByRole("dialog")
        ).toBeInTheDocument();

        expect(
            screen.getByText(
                "La fotografía no ha sido evaluada por inteligencia artificial."
            )
        ).toBeInTheDocument();

        // Cerrar los detalles.
        fireEvent.click(
            screen.getByRole("button", {
                name: "Cerrar detalles",
            })
        );

        expect(
            screen.queryByRole("dialog")
        ).not.toBeInTheDocument();
    });

    it("exporta un TXT sin diagnósticos inventados", async () => {
        guardarAnalisisPrueba();

        let archivoExportado: Blob | null = null;

        const URLOriginal = URL;

        vi.stubGlobal(
            "URL",
            class extends URLOriginal {
                static createObjectURL(blob: Blob) {
                    archivoExportado = blob;
                    return "blob:reporte-prueba";
                }

                static revokeObjectURL() { }
            }
        );

        vi.spyOn(
            HTMLAnchorElement.prototype,
            "click"
        ).mockImplementation(() => { });

        mostrarReportes();

        fireEvent.click(
            screen.getByRole("button", {
                name: "Exportar TXT",
            })
        );

        expect(archivoExportado).not.toBeNull();

        const blob = archivoExportado;

        if (!blob) {
            throw new Error("No se generó el reporte.");
        }

        const contenido = await new Promise<string>(
            (resolve, reject) => {
                const lector = new FileReader();

                lector.onload = () => {
                    resolve(String(lector.result));
                };

                lector.onerror = () => {
                    reject(lector.error);
                };

                lector.readAsText(blob);
            }
        );

        expect(contenido).toContain(
            "SOLANUMIA - REPORTE DE DEMOSTRACION"
        );

        expect(contenido).toContain(
            "Archivo: hoja-prueba.png"
        );

        expect(contenido).toContain(
            "Evaluacion mediante IA: No realizada"
        );

        expect(contenido).toContain(
            "Diagnostico agricola: No disponible"
        );

        expect(contenido).toContain(
            "La fotografia no se incluye en el reporte."
        );
    });
});
