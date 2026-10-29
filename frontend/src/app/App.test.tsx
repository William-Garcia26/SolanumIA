
import { fireEvent, render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import {
  afterEach,
  beforeEach,
  describe,
  expect,
  it,
  vi,
} from "vitest";

import { App } from "./App";
import { sesionAnalisis } from "../services/analysisSession";

function renderRoute(path: string) {
  return render(
    <MemoryRouter initialEntries={[path]}>
      <App />
    </MemoryRouter>,
  );
}

describe("App navigation", () => {
  beforeEach(() => {
    localStorage.clear();
    sesionAnalisis.limpiar();
  });

  afterEach(() => {
    vi.unstubAllGlobals();
    sesionAnalisis.limpiar();
  });

  // PRUEBA 1: Dashboard y navegación
  it("abre el dashboard de Hilary y navega a Analizar hoja", async () => {
    renderRoute("/");

    expect(
      await screen.findByRole("heading", {
        name: "Cuidá tu cultivo desde la primera señal",
      }),
    ).toBeInTheDocument();

    fireEvent.click(
      screen.getByRole("button", {
        name: "Analizar hoja",
      }),
    );

    expect(
      screen.getByRole("heading", {
        name: "Analizar hoja",
        level: 1,
      }),
    ).toBeInTheDocument();

    expect(screen.getAllByRole("banner")).toHaveLength(1);
  });

  // PRUEBA 2: Acceso a la pantalla original de análisis
  it.each([
    ["/dashboard", "Cuidá tu cultivo desde la primera señal", "Todavía no hay una demostración"],
    ["/dashboard/risks", "Resultados de análisis", "No hay resultados disponibles"],
    ["/dashboard/reports", "Reportes", "Todavía no hay reportes"],
    ["/dashboard/profile", "Perfil", "Sin actividad disponible"],
  ])("permite entrar directamente a %s sin datos y conserva un solo título principal", (path, titulo, vacio) => {
    renderRoute(path);
    expect(screen.getAllByRole("heading", { level: 1 })).toHaveLength(1);
    expect(screen.getByRole("heading", { name: titulo, level: 1 })).toBeInTheDocument();
    expect(screen.getByRole("heading", { name: vacio })).toBeInTheDocument();
    expect(screen.getAllByRole("main")).toHaveLength(1);
    expect(screen.getByRole("link", { name: "Ir al contenido principal" })).toBeInTheDocument();
  });

  it("supports direct entry to /analizar", () => {
    renderRoute("/analizar");

    expect(
      screen.getByRole("heading", {
        name: "Antes de empezar: su privacidad",
      }),
    ).toBeInTheDocument();

    expect(
      screen.getByRole("button", {
        name: "Confirmar mis opciones",
      }),
    ).toBeInTheDocument();
  });

  // PRUEBA 3: Resultados sin datos
  it("shows the empty results page at /resultados", () => {
    renderRoute("/resultados");

    expect(
      screen.getByRole("heading", {
        name: "Resultado del análisis",
      }),
    ).toBeInTheDocument();

    expect(
      screen.getByText("Aún no hay un resultado para mostrar."),
    ).toBeInTheDocument();

    expect(
      screen.getByRole("link", {
        name: "Seleccionar una fotografía",
      }),
    ).toHaveAttribute("href", "/analizar");

    expect(screen.getAllByRole("banner")).toHaveLength(1);
  });

  // PRUEBAS 4 Y 5: Rutas pendientes
  it.each(["historial", "acceso"])(
    "keeps /%s pending",
    (path) => {
      renderRoute(`/${path}`);

      expect(
        screen.getByText("Pendiente de integración"),
      ).toBeInTheDocument();

      expect(screen.getAllByRole("banner")).toHaveLength(1);
    },
  );

  // PRUEBA 6: Consentimiento y revocación
  it("permite confirmar y revocar la privacidad entre pantallas", () => {
    renderRoute("/dashboard/crops");

    expect(
      screen.getByRole("heading", {
        name: "Antes de empezar: su privacidad",
      }),
    ).toBeInTheDocument();

    // Confirmar privacidad.
    fireEvent.click(
      screen.getByRole("button", {
        name: "Confirmar mis opciones",
      }),
    );

    expect(
      screen.getByRole("button", {
        name: "Seleccionar fotografía",
      }),
    ).toBeInTheDocument();

    // Ir a Configuración.
    fireEvent.click(
      screen.getByRole("button", {
        name: "Configuración",
      }),
    );

    expect(
      screen.getByText("Opciones respondidas"),
    ).toBeInTheDocument();

    // Revocar consentimiento.
    fireEvent.click(
      screen.getByRole("button", {
        name: "Revocar consentimiento",
      }),
    );

    expect(
      screen.getByText("Pendiente"),
    ).toBeInTheDocument();

    // Regresar a Analizar hoja.
    fireEvent.click(
      screen.getByRole("button", {
        name: "Analizar hoja",
      }),
    );

    expect(
      screen.getByRole("heading", {
        name: "Antes de empezar: su privacidad",
      }),
    ).toBeInTheDocument();

    expect(
      screen.queryByRole("button", {
        name: "Seleccionar fotografía",
      }),
    ).not.toBeInTheDocument();
  });

  // PRUEBA 7: Flujo completo de análisis
  it(
    "completa el análisis y elimina los datos temporales",
    async () => {
      // Simular las URLs de fotografías en el entorno de pruebas.
      const URLOriginal = URL;

      vi.stubGlobal(
        "URL",
        class extends URLOriginal {
          static createObjectURL() {
            return "blob:imagen-prueba";
          }

          static revokeObjectURL() { }
        },
      );

      // Abrir Analizar hoja.
      renderRoute("/dashboard/crops");

      // Confirmar privacidad.
      fireEvent.click(
        screen.getByRole("button", {
          name: "Confirmar mis opciones",
        }),
      );

      // Crear una fotografía válida de prueba.
      const archivo = new File(
        [new Uint8Array(12 * 1024)],
        "hoja-prueba.png",
        { type: "image/png" },
      );

      // Seleccionar la fotografía.
      fireEvent.change(
        screen.getByLabelText("Cargar fotografía"),
        {
          target: {
            files: [archivo],
          },
        },
      );

      vi.stubGlobal("fetch", vi.fn().mockResolvedValue(new Response(JSON.stringify({
        analysis_id: "app-real-001",
        photo: { original_filename: "hoja-prueba.png", content_type: "image/png", size_bytes: 12288, width_px: 500, height_px: 500, sha256: null },
        model: { model_id: "mobilenetv2", model_version: "7", classification: "EXPERIMENTAL_NO_VALIDADO" },
        result: { status: "preliminary", findings: [], probabilities: [], limitations: [] },
        warnings: [],
      }), { status: 200 })));

      // Iniciar análisis real.
      fireEvent.click(
        screen.getByRole("button", {
          name: "Analizar con IA",
        }),
      );

      // Esperar que finalice el procesamiento.
      expect(
        await screen.findByRole(
          "heading",
          {
            name: "Análisis realizado con inteligencia artificial",
            level: 1,
          },
          { timeout: 6000 },
        ),
      ).toBeInTheDocument();

      expect(
        sesionAnalisis.obtener()?.resultado.demo,
      ).toBe(false);

      // Abrir Reportes.
      fireEvent.click(
        screen.getByRole("button", {
          name: "Reportes",
        }),
      );

      expect(
        screen.getByRole("heading", {
          name: "Reportes",
          level: 1,
        }),
      ).toBeInTheDocument();

      // Confirmar que el resultado temporal existe.
      expect(
        sesionAnalisis.obtener(),
      ).not.toBeNull();

      // Ir a Configuración.
      fireEvent.click(
        screen.getByRole("button", {
          name: "Configuración",
        }),
      );

      // Eliminar el resultado y la fotografía temporal.
      fireEvent.click(
        screen.getByRole("button", {
          name: "Eliminar datos de la sesión",
        }),
      );

      expect(
        sesionAnalisis.obtener(),
      ).toBeNull();

      // Regresar a Resultados.
      fireEvent.click(
        screen.getByRole("button", {
          name: "Resultados",
        }),
      );

      // No deben existir resultados disponibles.
      expect(
        screen.getByText("No hay resultados disponibles"),
      ).toBeInTheDocument();
    },
    10000,
  );

  // PRUEBA 8: Página no encontrada
  it("preserves the 404 page", () => {
    renderRoute("/ruta-inexistente");

    expect(
      screen.getByRole("link", {
        name: /volver/i,
      }),
    ).toBeInTheDocument();
  });
});
