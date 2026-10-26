import { afterEach, describe, expect, it, vi } from "vitest";
import {
  ErrorAnalisisApi,
  enviarFotografiaApi,
} from "./analysisApi";

function imagen(tipo = "image/png") {
  return new File(
    [new Uint8Array(12 * 1024)],
    "hoja-prueba.png",
    { type: tipo },
  );
}

describe("Servicio HTTP de análisis", () => {
  afterEach(() => {
    vi.unstubAllGlobals();
    vi.restoreAllMocks();
  });

  it("envía FormData en POST usando el campo image", async () => {
    const fetchMock = vi.fn().mockResolvedValue(
      new Response(JSON.stringify({ analysis_id: "prueba-001" }), {
        status: 200,
        headers: { "Content-Type": "application/json" },
      }),
    );
    vi.stubGlobal("fetch", fetchMock);

    const archivo = imagen();
    const resultado = await enviarFotografiaApi(archivo);

    expect(resultado).toEqual({ analysis_id: "prueba-001" });
    expect(fetchMock).toHaveBeenCalledOnce();

    const [url, opciones] = fetchMock.mock.calls[0] as [
      string,
      RequestInit,
    ];
    expect(url).toContain("/api/v1/diagnoses");
    expect(opciones.method).toBe("POST");
    expect(opciones.body).toBeInstanceOf(FormData);
    expect((opciones.body as FormData).get("image")).toBe(archivo);
    expect(opciones.headers).toBeUndefined(); // El navegador define el boundary.
  });

  it("rechaza WEBP antes de llamar fetch", async () => {
    const fetchMock = vi.fn();
    vi.stubGlobal("fetch", fetchMock);

    await expect(
      enviarFotografiaApi(imagen("image/webp")),
    ).rejects.toThrow("Selecciona una fotografía JPG o PNG.");

    expect(fetchMock).not.toHaveBeenCalled();
  });

  it("rechaza una fotografía ausente", async () => {
    const fetchMock = vi.fn();
    vi.stubGlobal("fetch", fetchMock);

    await expect(
      enviarFotografiaApi(null as unknown as File),
    ).rejects.toMatchObject({ status: 400 });
    expect(fetchMock).not.toHaveBeenCalled();
  });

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
            headers: { "Content-Type": "application/json" },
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

  it("utiliza un mensaje general si el servidor no envía JSON válido", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValue(
        new Response("Error temporal", { status: 500 }),
      ),
    );

    await expect(enviarFotografiaApi(imagen())).rejects.toMatchObject({
      status: 500,
      message: "No fue posible procesar la fotografía.",
    });
  });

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

  it("reenvía el AbortSignal y respeta una cancelación", async () => {
    const controller = new AbortController();
    const fetchMock = vi.fn((_url: string, opciones: RequestInit) => {
      expect(opciones.signal).toBe(controller.signal);
      return Promise.reject(new DOMException("Cancelado", "AbortError"));
    });
    vi.stubGlobal("fetch", fetchMock);
    controller.abort();

    await expect(
      enviarFotografiaApi(imagen(), controller.signal),
    ).rejects.toMatchObject({ name: "AbortError" });
    expect(fetchMock).toHaveBeenCalledOnce();
  });
});
