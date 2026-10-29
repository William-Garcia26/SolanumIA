import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import Results from "./RiskDetection";
import { sesionAnalisis } from "../../services/analysisSession";

describe("Resultados del análisis real", () => {
  beforeEach(() => {
    sesionAnalisis.limpiar();
    const OriginalURL = URL;
    vi.stubGlobal("URL", class extends OriginalURL { static createObjectURL() { return "blob:hoja"; } static revokeObjectURL() {} });
  });
  afterEach(() => { sesionAnalisis.limpiar(); vi.unstubAllGlobals(); });
  it("presenta el resultado real, sus probabilidades ordenadas y avisos únicos", () => {
    const archivo = new File([new Uint8Array(12 * 1024)], "hoja.png", { type: "image/png" });
    sesionAnalisis.guardar({ id: "real-001", fecha: "2026-10-29T12:00:00.000Z", categoria: "no_concluyente", etiqueta: "Modelo experimental en proceso de validación científica", confianza: 0, incertidumbre: 1, concluyente: false, demo: false, respuesta: { analysis_id: "real-001", photo: { original_filename: "hoja.png", content_type: "image/png", size_bytes: 12288, width_px: 500, height_px: 500, sha256: null }, model: { model_id: "mobilenetv2", model_version: "7", classification: "EXPERIMENTAL_NO_VALIDADO" }, result: { status: "preliminary", findings: [{ model_output_label: "Tomato_Bacterial_spot", catalog_reference: null, confidence: { value: 0.82, scale: "softmax_probability" } }], probabilities: [{ source_id: "plantvillage", original_label: "Tomato_Bacterial_spot", probability: 0.82 }, { source_id: "tomato-village", original_label: "Healthy", probability: 0.12 }], limitations: [{ code: "experimental", message: "No validado para campo." }] }, warnings: [{ code: "experimental", message: "No validado para campo." }] } }, archivo);
    render(<MemoryRouter><Results /></MemoryRouter>);
    expect(screen.getByRole("heading", { name: "Análisis realizado con inteligencia artificial" })).toBeInTheDocument();
    expect(screen.getByText("Modelo MobileNetV2 entrenado — En proceso de validación científica")).toBeInTheDocument();
    expect(screen.getAllByText("Mancha bacteriana del tomate")).toHaveLength(2);
    expect(screen.getAllByText("82.0%")).toHaveLength(2);
    expect(screen.getByText("(plantvillage)")).toBeInTheDocument();
    expect(screen.getAllByText("No validado para campo.")).toHaveLength(1);
    expect(screen.queryByText("EXPERIMENTAL_NO_VALIDADO")).not.toBeInTheDocument();
  });
});
