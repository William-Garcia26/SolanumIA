import { afterEach, describe, expect, it, vi } from "vitest";

import { ErrorAnalisisApi, enviarFotografiaApi } from "./analysisApi";

// Crear una fotografía de prueba.
function imagen(tipo = "image/png") {
  return new File([new Uint8Array(12 * 1024)], "hoja-prueba.png", {
    type: tipo,
  });
}

describe("Servicio HTTP de análisis", () => {
  // Limpiar los mocks después de cada prueba.
  afterEach(() => {
    vi.unstubAllGlobals();
    vi.restoreAllMocks();
  });

  // PRUEBA 1: Envío correcto de fotografía.
  it("envía FormData en POST usando el campo image", async () => {
    const fetchMock = vi.fn().mockResolvedValue(
      new Response(JSON.stringify({ analysis_id: "prueba-001" }), {
        status: 200,
        headers: {
          "Content-Type": "application/json",
        },
      }),
    );

    vi.stubGlobal("fetch", fetchMock);

    const archivo = imagen();
    const resultado = await enviarFotografiaApi(archivo);

    expect(resultado).toEqual({
      analysis_id: "prueba-001",
    });

    expect(fetchMock).toHaveBeenCalledOnce();

    const [url, opciones] = fetchMock.mock.calls[0] as [string, RequestInit];

    expect(url).toContain("/api/v1/diagnoses");
    expect(opciones.method).toBe("POST");
    expect(opciones.body).toBeInstanceOf(FormData);

    expect((opciones.body as FormData).get("image")).toBe(archivo);

    // El navegador establece automáticamente el boundary.
    expect(opciones.headers).toBeUndefined();
  });

  // PRUEBA 2: Rechazar formato WEBP.
  it("rechaza WEBP antes de llamar fetch", async () => {
    const fetchMock = vi.fn();

    vi.stubGlobal("fetch", fetchMock);

    await expect(enviarFotografiaApi(imagen("image/webp"))).rejects.toThrow(
      "La API solamente acepta fotografías JPG o PNG.",
    );

    expect(fetchMock).not.toHaveBeenCalled();
  });

  // PRUEBA 3: Rechazar fotografías mayores de 8 MB.
  it("rechaza fotografías mayores de 8 MB sin enviarlas", async () => {
    const fetchMock = vi.fn();

    vi.stubGlobal("fetch", fetchMock);

    const archivo = new File(
      [new Uint8Array(8 * 1024 * 1024 + 1)],
      "hoja-grande.jpg",
      { type: "image/jpeg" },
    );

    await expect(enviarFotografiaApi(archivo)).rejects.toMatchObject({
      status: 413,
      codigo: "image_too_large",
      message: "La fotografía no debe superar los 8 MB.",
    });

    expect(fetchMock).not.toHaveBeenCalled();
  });

  // PRUEBA 4: Rechazar fotografía ausente.
  it("rechaza una fotografía ausente", async () => {
    const fetchMock = vi.fn();

    vi.stubGlobal("fetch", fetchMock);

    await expect(
      enviarFotografiaApi(null as unknown as File),
    ).rejects.toMatchObject({
      status: 400,
    });

    expect(fetchMock).not.toHaveBeenCalled();
  });

  // PRUEBA 5: Manejar respuesta HTTP 503.
  it("interpreta los errores 503 con su código", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValue(
        new Response(
          JSON.stringify({
            error: {
              code: "analysis_unavailable",
              message: "El análisis de imágenes no está disponible.",
              details: {},
            },
          }),
          {
            status: 503,
            headers: {
              "Content-Type": "application/json",
            },
          },
        ),
      ),
    );

    await expect(enviarFotografiaApi(imagen())).rejects.toMatchObject({
      name: "ErrorAnalisisApi",
      status: 503,
      codigo: "analysis_unavailable",
      message: "El análisis de imágenes no está disponible.",
    } satisfies Partial<ErrorAnalisisApi>);
  });

  // PRUEBA 6: Manejar respuestas sin JSON válido.
  it("utiliza un mensaje general si el servidor no envía JSON válido", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValue(
        new Response("Error temporal", {
          status: 500,
        }),
      ),
    );

    await expect(enviarFotografiaApi(imagen())).rejects.toMatchObject({
      status: 500,
      message: "No fue posible procesar la fotografía.",
    });
  });

  // PRUEBA 7: Manejar errores de conexión.
  it("maneja los fallos de conexión", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn().mockRejectedValue(new TypeError("Failed to fetch")),
    );

    await expect(enviarFotografiaApi(imagen())).rejects.toMatchObject({
      status: 0,
      message: "No fue posible conectar con el servidor de SolanumIA.",
    });
  });

  // PRUEBA 8: Respetar la cancelación.
  it("reenvía el AbortSignal y respeta una cancelación", async () => {
  const controller = new AbortController();

  const fetchMock = vi.fn(
    (_url: string, opciones: RequestInit) => {
      expect(opciones.signal).toBe(controller.signal);

      controller.abort();

      return Promise.reject(
        new DOMException(
          "Cancelado",
          "AbortError",
        ),
      );
    },
  );

  vi.stubGlobal("fetch", fetchMock);

  await expect(
    enviarFotografiaApi(
      imagen("image/jpeg"),
      controller.signal,
    ),
  ).rejects.toMatchObject({
    name: "AbortError",
  });

  expect(fetchMock).toHaveBeenCalledOnce();
});
});
