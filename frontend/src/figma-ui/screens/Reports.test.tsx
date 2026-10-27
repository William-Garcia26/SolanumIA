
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
    waitFor,
    within,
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
        expect(screen.getByRole("link", { name: "Analizar hoja" })).toHaveAttribute("href", "/dashboard/crops");
        expect(screen.getByText(/se eliminan al recargar o cerrar esta pestaña/)).toBeInTheDocument();
        expect(screen.queryByLabelText("Buscar archivo")).not.toBeInTheDocument();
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
        expect(screen.getByText(/Se preparó el reporte TXT/)).toBeInTheDocument();
    });

    it("ignora espacios y mayúsculas y permite restablecer todos los filtros", () => {
        guardarAnalisisPrueba();
        mostrarReportes();
        fireEvent.change(screen.getByLabelText("Buscar archivo"), { target: { value: "  HOJA  " } });
        expect(screen.getByText("1 reporte encontrado")).toBeInTheDocument();
        fireEvent.change(screen.getByLabelText("Buscar archivo"), { target: { value: "inexistente" } });
        fireEvent.change(screen.getByLabelText("Desde"), { target: { value: "2026-10-24" } });
        fireEvent.change(screen.getByLabelText("Tipo de registro"), { target: { value: "Demostración" } });
        expect(screen.getByText("0 reportes encontrados")).toHaveAttribute("role", "status");
        expect(screen.queryByRole("button", { name: "Exportar TXT" })).not.toBeInTheDocument();
        fireEvent.click(screen.getByRole("button", { name: "Limpiar filtros" }));
        expect(screen.getByLabelText("Buscar archivo")).toHaveValue("");
        expect(screen.getByLabelText("Buscar archivo")).toHaveFocus();
        expect(screen.getByLabelText("Desde")).toHaveValue("");
        expect(screen.getByLabelText("Tipo de registro")).toHaveValue("Todas");
        expect(screen.getByText("hoja-prueba.png")).toBeInTheDocument();
    });

    it("explica un intervalo de fechas invertido y permite corregirlo", () => {
        guardarAnalisisPrueba();
        mostrarReportes();
        fireEvent.change(screen.getByLabelText("Desde"), { target: { value: "2026-10-26" } });
        fireEvent.change(screen.getByLabelText("Hasta"), { target: { value: "2026-10-24" } });
        const error = screen.getByRole("alert");
        expect(error).toHaveTextContent("La fecha «Desde» debe ser anterior o igual");
        for (const label of ["Desde", "Hasta"]) {
            expect(screen.getByLabelText(label)).toHaveAttribute("aria-invalid", "true");
            expect(screen.getByLabelText(label)).toHaveAccessibleDescription(error.textContent!);
        }
        fireEvent.change(screen.getByLabelText("Desde"), { target: { value: "2026-10-25" } });
        fireEvent.change(screen.getByLabelText("Hasta"), { target: { value: "2026-10-25" } });
        expect(screen.queryByRole("alert")).not.toBeInTheDocument();
        expect(screen.getByText("1 reporte encontrado")).toBeInTheDocument();
    });

    it("permite cerrar los detalles con Escape, controla el foco y lo devuelve al botón", async () => {
        guardarAnalisisPrueba();
        mostrarReportes();
        const abrir = screen.getByRole("button", { name: "Ver detalles" });
        fireEvent.click(abrir);
        const dialogo = screen.getByRole("dialog", { name: "Detalles de la demostración" });
        expect(dialogo).toHaveAccessibleDescription("La fotografía no ha sido evaluada por inteligencia artificial.");
        const cerrar = within(dialogo).getByRole("button", { name: "Cerrar detalles" });
        const ultimo = within(dialogo).getByRole("button", { name: "Cerrar" });
        await waitFor(() => expect(cerrar).toHaveFocus());
        fireEvent.keyDown(cerrar, { key: "Tab", shiftKey: true });
        expect(ultimo).toHaveFocus();
        fireEvent.keyDown(ultimo, { key: "Tab" });
        expect(cerrar).toHaveFocus();
        fireEvent.keyDown(dialogo, { key: "Escape" });
        await waitFor(() => expect(abrir).toHaveFocus());
        expect(screen.queryByRole("dialog")).not.toBeInTheDocument();
    });

    it("muestra un error recuperable si el navegador no puede exportar", () => {
        guardarAnalisisPrueba();
        const OriginalURL = URL;
        vi.stubGlobal("URL", class extends OriginalURL {
            static createObjectURL(): string { throw new Error("Descarga no disponible"); }
            static revokeObjectURL() {}
        });
        mostrarReportes();
        fireEvent.click(screen.getByRole("button", { name: "Exportar TXT" }));
        expect(screen.getByRole("alert")).toHaveTextContent("No se pudo preparar el reporte");
        expect(screen.getByText("hoja-prueba.png")).toBeInTheDocument();
        expect(screen.getByRole("button", { name: "Exportar TXT" })).toBeEnabled();
    });
});
