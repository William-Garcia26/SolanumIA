import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import { AnalisisError, analizarHoja } from "./analysisService";

describe("Servicio de análisis simulado", () => {
    const imagen = new File(["imagen de prueba"], "hoja-tomate.jpg", {
        type: "image/jpeg",
    });

    beforeEach(() => {
        vi.useFakeTimers();
    });

    afterEach(() => {
        vi.useRealTimers();
    });

    it("genera un resultado de demostración", async () => {
        const promesa = analizarHoja(imagen);

        await vi.advanceTimersByTimeAsync(2000);

        const resultado = await promesa;

        expect(resultado.id).toBeTruthy();
        expect(resultado.demo).toBe(true);
        expect(resultado.categoria).toBe("no_concluyente");
        expect(resultado.concluyente).toBe(false);
    });

    it("no genera un diagnóstico real", async () => {
        const promesa = analizarHoja(imagen);

        await vi.advanceTimersByTimeAsync(2000);

        const resultado = await promesa;

        expect(resultado.etiqueta).toBe("Sin diagnóstico: demostración");

        expect(resultado.confianza).toBe(0);
        expect(resultado.incertidumbre).toBe(1);
    });

    it("permite cancelar el análisis", async () => {
        const controller = new AbortController();

        const promesa = analizarHoja(imagen, controller.signal);

        const comprobacion = expect(promesa).rejects.toMatchObject({
        name: "AbortError",
        });

        controller.abort();

        await comprobacion;
    });

    it("rechaza una solicitud previamente cancelada", async () => {
        const controller = new AbortController();

        controller.abort();

        await expect(analizarHoja(imagen, controller.signal)).rejects.toMatchObject(
        {
            name: "AbortError",
        },
        );
    });

    it("rechaza una solicitud sin fotografía", async () => {
        await expect(analizarHoja(null as unknown as File)).rejects.toBeInstanceOf(
        AnalisisError,
        );
    });
    });
