
import {
    afterEach,
    beforeEach,
    describe,
    expect,
    it,
    vi,
    } from "vitest";

    import {
    consentimientoInicial,
    guardarConsentimiento,
    obtenerConsentimiento,
    } from "./consentService";

    describe("Servicio de consentimiento", () => {
    beforeEach(() => {
        localStorage.clear();
    });

    afterEach(() => {
        vi.restoreAllMocks();
        localStorage.clear();
    });

    it("inicia con todas las opciones desactivadas", () => {
        const consentimiento = obtenerConsentimiento();

        expect(consentimiento).toEqual(consentimientoInicial);

        expect(consentimiento.guardarHistorial).toBe(false);
        expect(consentimiento.guardarImagenes).toBe(false);
        expect(consentimiento.respondido).toBe(false);
    });

    it("guarda y recupera las preferencias", () => {
        const preferencias = {
        guardarHistorial: true,
        guardarImagenes: true,
        respondido: true,
        };

        const guardado = guardarConsentimiento(preferencias);

        expect(guardado).toBe(true);
        expect(obtenerConsentimiento()).toEqual(preferencias);
    });

    it("permite continuar sin guardar historial ni fotografías", () => {
        const preferencias = {
        guardarHistorial: false,
        guardarImagenes: false,
        respondido: true,
        };

        guardarConsentimiento(preferencias);

        expect(obtenerConsentimiento()).toEqual(preferencias);
    });

    it("no autoriza fotografías si el historial está desactivado", () => {
        localStorage.setItem(
        "solanum.consent",
        JSON.stringify({
            guardarHistorial: false,
            guardarImagenes: true,
            respondido: true,
        }),
        );

        const consentimiento = obtenerConsentimiento();

        expect(consentimiento.guardarHistorial).toBe(false);
        expect(consentimiento.guardarImagenes).toBe(false);
    });

    it("rechaza datos JSON dañados", () => {
        localStorage.setItem(
        "solanum.consent",
        "datos-invalidos",
        );

        expect(obtenerConsentimiento()).toEqual(
        consentimientoInicial,
        );
    });

    it("rechaza preferencias incompletas", () => {
        localStorage.setItem(
        "solanum.consent",
        JSON.stringify({
            guardarHistorial: true,
            respondido: true,
        }),
        );

        expect(obtenerConsentimiento()).toEqual(
        consentimientoInicial,
        );
    });

    it("maneja errores al guardar preferencias", () => {
        vi.spyOn(Storage.prototype, "setItem")
        .mockImplementation(() => {
            throw new Error("Almacenamiento no disponible");
        });

        const guardado = guardarConsentimiento({
        guardarHistorial: true,
        guardarImagenes: false,
        respondido: true,
        });

        expect(guardado).toBe(false);
    });
});
