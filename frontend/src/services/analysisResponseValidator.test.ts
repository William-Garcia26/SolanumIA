
import { describe, expect, it } from "vitest";

import { esRespuestaAnalisis } from "./analysisResponseValidator";

// Respuesta simulada válida del backend.
const respuestaBase = {
  analysis_id: "analisis-001",

  photo: {
    original_filename: "hoja.png",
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

describe("Validación de respuestas de FastAPI", () => {
  // PRUEBA 1
  it("acepta un resultado inconcluso válido", () => {
    expect(
      esRespuestaAnalisis(respuestaBase),
    ).toBe(true);
  });

  // PRUEBA 2
  it("acepta un resultado preliminar válido", () => {
    const respuesta = {
      ...respuestaBase,

      model: {
        model_id: "modelo-prueba",
        model_version: "1.0",
        classification: "EXPERIMENTAL_NO_VALIDADO",
      },

      result: {
        status: "preliminary",
        findings: [
          {
            model_output_label: "clase-prueba",
            catalog_reference: null,
            confidence: null,
          },
        ],
        limitations: [],
        probabilities: [
          { source_id: "prueba", original_label: "clase-prueba", probability: 0.9 },
        ],
      },
    };

    expect(
      esRespuestaAnalisis(respuesta),
    ).toBe(true);
  });

  // PRUEBA 3
  it("rechaza una respuesta vacía", () => {
    expect(
      esRespuestaAnalisis({}),
    ).toBe(false);
  });

  // PRUEBA 4
  it("rechaza respuestas sin identificador", () => {
    const respuesta = {
      ...respuestaBase,
      analysis_id: null,
    };

    expect(
      esRespuestaAnalisis(respuesta),
    ).toBe(false);
  });

  // PRUEBA 5
  it("rechaza estados de análisis desconocidos", () => {
    const respuesta = {
      ...respuestaBase,

      result: {
        status: "diagnosed",
        limitations: [],
      },
    };

    expect(
      esRespuestaAnalisis(respuesta),
    ).toBe(false);
  });

  // PRUEBA 6
  it("rechaza fotografías con dimensiones inválidas", () => {
    const respuesta = {
      ...respuestaBase,

      photo: {
        ...respuestaBase.photo,
        width_px: -100,
      },
    };

    expect(
      esRespuestaAnalisis(respuesta),
    ).toBe(false);
  });

  // PRUEBA 7
  it("rechaza resultados preliminares sin hallazgos válidos", () => {
    const respuesta = {
      ...respuestaBase,

      result: {
        status: "preliminary",
        findings: [
          {
            confidence: 0.9,
          },
        ],
        limitations: [],
      },
    };

    expect(
      esRespuestaAnalisis(respuesta),
    ).toBe(false);
  });
});
