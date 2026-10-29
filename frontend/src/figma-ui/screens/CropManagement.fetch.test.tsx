import { afterEach, describe, expect, it, vi } from "vitest";
import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";

import AnalyzeLeaf from "./CropManagement";
import { sesionAnalisis } from "../../services/analysisSession";

const respuestaExperimental = {
  analysis_id: "real-001",
  photo: {
    original_filename: "hoja-prueba.png",
    content_type: "image/png",
    size_bytes: 12288,
    width_px: 500,
    height_px: 500,
    sha256: null,
  },
  model: {
    model_id: "mobilenetv2",
    model_version: "7",
    classification: "EXPERIMENTAL_NO_VALIDADO",
  },
  result: {
    status: "preliminary",
    findings: [],
    probabilities: [],
    limitations: [],
  },
  warnings: [],
};

describe("recorrido visible de análisis con IA", () => {
  afterEach(() => {
    localStorage.clear();
    sesionAnalisis.limpiar();
    vi.unstubAllGlobals();
  });

  it("envía la fotografía como multipart a POST /api/v1/diagnoses al pulsar Analizar con IA", async () => {
    const fetchMock = vi.fn().mockResolvedValue(new Response(
      JSON.stringify(respuestaExperimental),
      { status: 200 },
    ));
    vi.stubGlobal("fetch", fetchMock);
    vi.stubGlobal("URL", class extends URL {
      static createObjectURL() { return "blob:hoja-prueba"; }
      static revokeObjectURL() { }
    });

    render(<MemoryRouter><AnalyzeLeaf /></MemoryRouter>);
    fireEvent.click(screen.getByRole("button", { name: "Confirmar mis opciones" }));

    const archivo = new File([new Uint8Array(12 * 1024)], "hoja-prueba.png", {
      type: "image/png",
    });
    fireEvent.change(screen.getByLabelText("Cargar fotografía"), {
      target: { files: [archivo] },
    });
    fireEvent.click(screen.getByRole("button", { name: "Analizar con IA" }));

    await waitFor(() => expect(fetchMock).toHaveBeenCalledOnce());
    const [url, options] = fetchMock.mock.calls[0] as [string, RequestInit];
    expect(url).toBe("http://localhost:8000/api/v1/diagnoses");
    expect(options.method).toBe("POST");
    expect(options.body).toBeInstanceOf(FormData);
    expect((options.body as FormData).get("image")).toBe(archivo);
    await waitFor(() => expect(sesionAnalisis.obtener()?.resultado.demo).toBe(false));
  });
});
