import type { ResultadoAnalisis } from "../types/analysis";

export class AnalisisError extends Error {
    constructor(mensaje: string) {
        super(mensaje);
        this.name = "AnalisisError";
    }
}

export async function analizarHoja(
    archivo: File,
    signal?: AbortSignal,
): Promise<ResultadoAnalisis> {
    if (!archivo) {
    throw new AnalisisError("Debes seleccionar una fotografía.");
    }

  // Espera simulada: todavía no se utiliza ningún modelo de IA.
    await new Promise<void>((resolve, reject) => {
    if (signal?.aborted) {
        reject(new DOMException("Análisis cancelado", "AbortError"));
        return;
    }

    const cancelar = () => {
        clearTimeout(temporizador);
        reject(new DOMException("Análisis cancelado", "AbortError"));
    };

    const temporizador = setTimeout(() => {
        signal?.removeEventListener("abort", cancelar);
        resolve();
    }, 2000);

    signal?.addEventListener("abort", cancelar, { once: true });
    });

  // Resultado de demostración.
  // No se examina el contenido visual de la fotografía.
    return {
        id: crypto.randomUUID(),
        fecha: new Date().toISOString(),
        categoria: "no_concluyente",
        etiqueta: "Sin diagnóstico: demostración",
        confianza: 0,
        incertidumbre: 1,
        concluyente: false,
        demo: true,
    };
}
