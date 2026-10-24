import type { ResultadoAnalisis } from "../types/analysis";

interface ResultadoSesion {
  resultado: ResultadoAnalisis;
  archivo: File;
}

let ultimoResultado: ResultadoSesion | null = null;

export const sesionAnalisis = {
    guardar(resultado: ResultadoAnalisis, archivo: File): void {
    ultimoResultado = {
        resultado,
        archivo,
        };
    },

    obtener(): ResultadoSesion | null {
        return ultimoResultado;
    },

    limpiar(): void {
        ultimoResultado = null;
    },
};