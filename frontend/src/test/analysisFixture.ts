import { sesionAnalisis } from "../services/analysisSession";
import type { ResultadoAnalisis } from "../types/analysis";

export function guardarDemostracion(nombre = "hoja-prueba.png") {
  const archivo = new File([new Uint8Array(12 * 1024)], nombre, { type: "image/png" });
  const resultado: ResultadoAnalisis = {
    id: "demo-prueba",
    fecha: "2026-10-25T12:00:00.000Z",
    categoria: "no_concluyente",
    etiqueta: "Sin diagnóstico: demostración",
    confianza: 0,
    incertidumbre: 1,
    concluyente: false,
    demo: true,
  };
  sesionAnalisis.guardar(resultado, archivo);
  return { archivo, resultado };
}
