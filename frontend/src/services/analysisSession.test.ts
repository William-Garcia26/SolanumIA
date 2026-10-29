
import { afterEach, describe, expect, it } from "vitest";

import { sesionAnalisis } from "./analysisSession";
import type { ResultadoAnalisis } from "../types/analysis";

describe("Sesión temporal de análisis", () => {
    const resultado: ResultadoAnalisis = {
        id: "prueba-001",
        fecha: "2026-10-24T12:00:00.000Z",
        categoria: "no_concluyente",
        etiqueta: "Sin diagnóstico: demostración",
        confianza: 0,
        incertidumbre: 1,
        concluyente: false,
        demo: true,
    };

    const archivo = new File(
        ["contenido de prueba"],
        "hoja-tomate.jpg",
        { type: "image/jpeg" },
    );

    afterEach(() => {
        sesionAnalisis.limpiar();
    });

    it("inicia sin resultados", () => {
        sesionAnalisis.limpiar();

        expect(sesionAnalisis.obtener()).toBeNull();
    });

    it("guarda el resultado y la fotografía en memoria", () => {
        sesionAnalisis.guardar(resultado, archivo);

        const sesion = sesionAnalisis.obtener();

        expect(sesion?.resultado).toEqual(resultado);
        expect(sesion?.archivo).toBe(archivo);
    });

    it("permite eliminar los datos temporales", () => {
        sesionAnalisis.guardar(resultado, archivo);

        sesionAnalisis.limpiar();

        expect(sesionAnalisis.obtener()).toBeNull();
    });
});
