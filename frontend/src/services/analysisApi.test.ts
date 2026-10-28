import { afterEach, describe, expect, it, vi } from "vitest";

import { enviarFotografiaApi } from "./analysisApi";

// Crear una fotografía de prueba.
function imagen(tipo = "image/png"): File {
  return new File([new Uint8Array(12 * 1024)], "hoja-prueba.png", {
    type: tipo,
  });
}

// Respuesta válida según el contrato de FastAPI.
// Se utiliza únicamente en las pruebas automatizadas.
const respuestaValida = {
  analysis_id: "prueba-001",

  photo: {
    original_filename: "hoja-prueba.png",
    content_type: "image/png",
    size_bytes: 12288,
    width_px: 500,
    height_px: 500,
    sha256: null,
  },

  model: null,

  result: {
    status: "inconclusive",
    limitations: [],
  },

  warnings: [],
};

describe("Servicio HTTP de análisis", () => {
  // Limpiar los mocks después de cada prueba.
  afterEach(() => {
    vi.unstubAllGlobals();
    vi.unstubAllEnvs();
    vi.restoreAllMocks();
    vi.resetModules();
  });

  // PRUEBA 1
  // Enviar correctamente una fotografía a FastAPI.
  it("envía FormData en POST usando el campo image", async () => {
    const fetchMock = vi.fn().mockResolvedValue(
      new Response(JSON.stringify(respuestaValida), {
        status: 200,
        headers: {
          "Content-Type": "application/json",
        },
      }),
    );

    vi.stubGlobal("fetch", fetchMock);

    const archivo = imagen();

    const resultado = await enviarFotografiaApi(archivo);

    expect(resultado).toEqual(respuestaValida);

    expect(fetchMock).toHaveBeenCalledOnce();

    const [url, opciones] = fetchMock.mock.calls[0] as [string, RequestInit];

    expect(url).toContain("/api/v1/diagnoses");

    expect(opciones.method).toBe("POST");

    expect(opciones.body).toBeInstanceOf(FormData);

    expect((opciones.body as FormData).get("image")).toBe(archivo);

    // El navegador establece el Content-Type
    // de multipart/form-data automáticamente.
    expect(opciones.headers).toBeUndefined();
  });

  it.each([
    [undefined, "http://localhost:8000/api/v1/diagnoses"],
    ["https://api.example.com/api/v1", "https://api.example.com/api/v1/diagnoses"],
    ["https://api.example.com/api/v1/", "https://api.example.com/api/v1/diagnoses"],
  ])("construye la ruta de análisis con la URL base %s", async (baseUrl, urlEsperada) => {
    vi.stubEnv("VITE_API_BASE_URL", baseUrl);
    vi.resetModules();
    const { enviarFotografiaApi: enviar } = await import("./analysisApi");
    const fetchMock = vi.fn().mockResolvedValue(
      new Response(JSON.stringify(respuestaValida), { status: 200 }),
    );
    vi.stubGlobal("fetch", fetchMock);

    await enviar(imagen());

    expect(fetchMock).toHaveBeenCalledExactlyOnceWith(
      urlEsperada,
      expect.objectContaining({ method: "POST", body: expect.any(FormData) }),
    );
  });

  // PRUEBA 2
  // No permitir fotografías WEBP.
  it("rechaza WEBP antes de llamar fetch", async () => {
    const fetchMock = vi.fn();

    vi.stubGlobal("fetch", fetchMock);

    await expect(
      enviarFotografiaApi(imagen("image/webp")),
    ).rejects.toMatchObject({
      status: 415,
      codigo: "unsupported_media_type",
      message: "La API solamente acepta fotografías JPG o PNG.",
    });

    expect(fetchMock).not.toHaveBeenCalled();
  });

  // PRUEBA 3
  // No permitir fotografías mayores de 8 MB.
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

  // PRUEBA 4
  // Validar que exista una fotografía.
  it("rechaza una fotografía ausente", async () => {
    const fetchMock = vi.fn();

    vi.stubGlobal("fetch", fetchMock);

    await expect(
      enviarFotografiaApi(null as unknown as File),
    ).rejects.toMatchObject({
      status: 400,
      codigo: "image_required",
    });

    expect(fetchMock).not.toHaveBeenCalled();
  });

  // PRUEBA 5
  // Interpretar correctamente el HTTP 503.
  it("interpreta los errores 503 con su código", async () => {
    const fetchMock = vi.fn().mockResolvedValue(
      new Response(
        JSON.stringify({
          error: {
            code: "analysis_unavailable",
            message:
              "El análisis de imágenes no está disponible en este momento.",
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
    );

    vi.stubGlobal("fetch", fetchMock);

    await expect(enviarFotografiaApi(imagen())).rejects.toMatchObject({
      name: "ErrorAnalisisApi",
      status: 503,
      codigo: "analysis_unavailable",
      message: "El análisis de imágenes no está disponible en este momento.",
    });

    expect(fetchMock).toHaveBeenCalledOnce();
  });

  // PRUEBA 6
  // Manejar errores HTTP sin JSON válido.
  it("utiliza un mensaje general si el servidor no envía JSON válido", async () => {
    const fetchMock = vi.fn().mockResolvedValue(
      new Response("Error temporal", {
        status: 500,
      }),
    );

    vi.stubGlobal("fetch", fetchMock);

    await expect(enviarFotografiaApi(imagen())).rejects.toMatchObject({
      status: 500,
      message: "No fue posible procesar la fotografía.",
    });
  });

  // PRUEBA 7
  // Detectar fallos de conexión con FastAPI.
  it("maneja los fallos de conexión", async () => {
    const fetchMock = vi
      .fn()
      .mockRejectedValue(new TypeError("Failed to fetch"));

    vi.stubGlobal("fetch", fetchMock);

    await expect(enviarFotografiaApi(imagen())).rejects.toMatchObject({
      status: 0,
      codigo: "connection_error",
      message: "No fue posible conectar con el servidor de SolanumIA.",
    });
  });

  // PRUEBA 8
  // Cancelar una solicitud mientras se está enviando.
  it("reenvía el AbortSignal y respeta una cancelación", async () => {
    const controller = new AbortController();

    const fetchMock = vi.fn((_url: string, opciones: RequestInit) => {
      expect(opciones.signal).toBe(controller.signal);

      controller.abort();

      return Promise.reject(new DOMException("Cancelado", "AbortError"));
    });

    vi.stubGlobal("fetch", fetchMock);

    await expect(
      enviarFotografiaApi(imagen("image/jpeg"), controller.signal),
    ).rejects.toMatchObject({
      name: "AbortError",
    });

    expect(fetchMock).toHaveBeenCalledOnce();
  });

  // PRUEBA 9
  // No iniciar solicitudes previamente canceladas.
  it("no envía fotografías si la solicitud ya fue cancelada", async () => {
    const fetchMock = vi.fn();

    vi.stubGlobal("fetch", fetchMock);

    const controller = new AbortController();

    controller.abort();

    await expect(
      enviarFotografiaApi(imagen("image/jpeg"), controller.signal),
    ).rejects.toMatchObject({
      name: "AbortError",
    });

    expect(fetchMock).not.toHaveBeenCalled();
  });

  // PRUEBA 10
  // Rechazar respuestas exitosas incompletas.
  it("rechaza respuestas exitosas incompletas", async () => {
    const fetchMock = vi.fn().mockResolvedValue(
      new Response(
        JSON.stringify({
          analysis_id: "prueba-001",
        }),
        {
          status: 200,
          headers: {
            "Content-Type": "application/json",
          },
        },
      ),
    );

    vi.stubGlobal("fetch", fetchMock);

    await expect(enviarFotografiaApi(imagen())).rejects.toMatchObject({
      name: "ErrorAnalisisApi",
      status: 502,
      codigo: "invalid_api_response",
      message: "El servidor devolvió una respuesta de análisis no válida.",
    });

    expect(fetchMock).toHaveBeenCalledOnce();
  });

  // PRUEBA 11
  // Rechazar HTTP 200 con contenido que no es JSON.
  it("rechaza respuestas exitosas sin JSON válido", async () => {
    const fetchMock = vi.fn().mockResolvedValue(
      new Response("Respuesta inesperada", {
        status: 200,
        headers: {
          "Content-Type": "text/plain",
        },
      }),
    );

    vi.stubGlobal("fetch", fetchMock);

    await expect(enviarFotografiaApi(imagen())).rejects.toMatchObject({
      name: "ErrorAnalisisApi",
      status: 502,
      codigo: "invalid_api_response",
      message: "El servidor devolvió una respuesta de análisis no válida.",
    });

    expect(fetchMock).toHaveBeenCalledOnce();
  });
});
