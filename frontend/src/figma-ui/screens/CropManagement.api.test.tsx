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
} from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";

import AnalyzeLeaf from "./CropManagement";
import {
  enviarFotografiaApi,
  ErrorAnalisisApi,
} from "../../services/analysisApi";
import { sesionAnalisis } from "../../services/analysisSession";

// Solo se simula el transporte HTTP. El formulario real se renderiza.
vi.mock("../../services/analysisApi", async (importOriginal) => {
  const real = await importOriginal<
    typeof import("../../services/analysisApi")
  >();
  return {
    ...real,
    enviarFotografiaApi: vi.fn(),
  };
});

const enviarMock = vi.mocked(enviarFotografiaApi);

function mostrarPantalla() {
  render(
    <MemoryRouter>
      <AnalyzeLeaf />
    </MemoryRouter>,
  );
}

function confirmarPrivacidad() {
  fireEvent.click(
    screen.getByRole("button", { name: "Confirmar mis opciones" }),
  );
}

function seleccionarFoto(tipo = "image/png") {
  const archivo = new File(
    [new Uint8Array(12 * 1024)],
    "hoja-prueba.png",
    { type: tipo },
  );

  fireEvent.change(screen.getByLabelText("Cargar fotografía"), {
    target: { files: [archivo] },
  });

  return archivo;
}

function pulsarApi() {
  fireEvent.click(
    screen.getByRole("button", { name: "Analizar con IA" }),
  );
}

describe("Analizar hoja: integración con API", () => {
  beforeEach(() => {
    localStorage.clear();
    sesionAnalisis.limpiar();
    enviarMock.mockReset();

    const URLOriginal = URL;
    vi.stubGlobal(
      "URL",
      class extends URLOriginal {
        static createObjectURL() {
          return "blob:hoja-prueba";
        }
        static revokeObjectURL() { }
      },
    );
  });

  afterEach(() => {
    vi.unstubAllGlobals();
    sesionAnalisis.limpiar();
  });

  it("exige consentimiento antes de mostrar la carga y la API", () => {
    mostrarPantalla();

    expect(
      screen.getByRole("heading", {
        name: "Antes de empezar: su privacidad",
      }),
    ).toBeInTheDocument();
    expect(
      screen.queryByRole("button", { name: "Analizar con IA" }),
    ).not.toBeInTheDocument();
    expect(enviarMock).not.toHaveBeenCalled();

    confirmarPrivacidad();

    expect(
      screen.getByRole("button", { name: "Analizar con IA" }),
    ).toBeDisabled();
  });

  it("guarda y presenta el resultado HTTP 200 real, sin convertirlo en demo", async () => {

    enviarMock.mockResolvedValue({
      analysis_id: "prueba-001",
      photo: {
        original_filename: "hoja-prueba.png",
        content_type: "image/png",
        size_bytes: 12288,
        width_px: 500,
        height_px: 500,
        sha256: null,
      },
      model: { model_id: "mobilenetv2", model_version: "7", classification: "EXPERIMENTAL_NO_VALIDADO" },
      result: {
        status: "preliminary",
        findings: [{ model_output_label: "Tomato_Bacterial_spot", catalog_reference: null, confidence: { value: 0.82, scale: "softmax_probability" } }],
        limitations: [],
        probabilities: [{ source_id: "test", original_label: "Tomato_Bacterial_spot", probability: 0.82 }],
      },
      warnings: [],
    });

    mostrarPantalla();
    confirmarPrivacidad();

    const archivo = seleccionarFoto();
    pulsarApi();

    await waitFor(() => expect(enviarMock).toHaveBeenCalledOnce());
    expect(enviarMock.mock.calls[0]?.[0]).toBe(archivo);
    expect(enviarMock.mock.calls[0]?.[1]).toBeInstanceOf(AbortSignal);
    await waitFor(() => expect(sesionAnalisis.obtener()?.resultado.demo).toBe(false));
    expect(sesionAnalisis.obtener()?.resultado).toMatchObject({
      demo: false,
      respuesta: { model: { classification: "EXPERIMENTAL_NO_VALIDADO" } },
    });
  });

  it("explica el 503 sin inventar un diagnóstico", async () => {
    enviarMock.mockRejectedValue(
      new ErrorAnalisisApi(
        "El análisis de imágenes no está disponible.",
        503,
        "analysis_unavailable",
      ),
    );
    mostrarPantalla();
    confirmarPrivacidad();
    seleccionarFoto("image/jpeg");

    pulsarApi();

    expect(await screen.findByRole("status")).toHaveTextContent(
      "No se generó ningún resultado",
    );
    expect(sesionAnalisis.obtener()).toBeNull();
  });

  it("muestra errores de conexión sin guardar resultados", async () => {
    enviarMock.mockRejectedValue(
      new ErrorAnalisisApi(
        "No fue posible conectar con el servidor de SolanumIA.",
        0,
      ),
    );
    mostrarPantalla();
    confirmarPrivacidad();
    seleccionarFoto();

    pulsarApi();

    expect(await screen.findByRole("alert")).toHaveTextContent(
      "No fue posible conectar con el servidor de SolanumIA.",
    );
    expect(sesionAnalisis.obtener()).toBeNull();
  });

  it("permite cancelar una petición API en curso", async () => {
    enviarMock.mockImplementation((_archivo, signal) =>
      new Promise((_resolve, reject) => {
        if (signal?.aborted) {
          reject(new DOMException("Cancelado", "AbortError"));
          return;
        }
        signal?.addEventListener(
          "abort",
          () => reject(new DOMException("Cancelado", "AbortError")),
          { once: true },
        );
      }),
    );

    mostrarPantalla();
    confirmarPrivacidad();
    seleccionarFoto();
    pulsarApi();

    expect(
      screen.getByRole("button", { name: "Analizando con IA..." }),
    ).toBeDisabled();
    const signal = enviarMock.mock.calls[0]?.[1];
    expect(signal?.aborted).toBe(false);

    fireEvent.click(
      screen.getByRole("button", { name: "Cancelar proceso" }),
    );

    expect(signal?.aborted).toBe(true);
    await waitFor(() => {
      expect(
        screen.getByRole("button", { name: "Analizar con IA" }),
      ).toBeDisabled();
    });
    expect(sesionAnalisis.obtener()).toBeNull();
    expect(screen.queryByRole("status")).not.toBeInTheDocument();
  });
});
