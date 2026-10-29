
import type { Consentimiento } from "../types/analysis";

const CLAVE = "solanum.consent";

export const consentimientoInicial: Consentimiento = {
    guardarHistorial: false,
    guardarImagenes: false,
    respondido: false,
};

export function obtenerConsentimiento(): Consentimiento {
    try {
        const datos = localStorage.getItem(CLAVE);

    if (!datos) {
        return consentimientoInicial;
    }

    const guardado = JSON.parse(datos) as Consentimiento;

    if (
        typeof guardado.guardarHistorial !== "boolean" ||
        typeof guardado.guardarImagenes !== "boolean" ||
        typeof guardado.respondido !== "boolean"
    ) {
        return consentimientoInicial;
    }

    return {
        guardarHistorial: guardado.guardarHistorial,
        guardarImagenes:
        guardado.guardarHistorial && guardado.guardarImagenes,
        respondido: guardado.respondido,
    };
    } catch {
        return consentimientoInicial;
    }
}

export function guardarConsentimiento(
    consentimiento: Consentimiento,
): boolean {
    try {
        localStorage.setItem(
        CLAVE,
        JSON.stringify(consentimiento),
    );

    return true;
    }   catch {
    return false;
    }
}
