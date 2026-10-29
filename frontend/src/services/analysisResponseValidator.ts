import type { AnalysisResponse } from "./analysisTypes";

// Comprobar que un valor sea un objeto.
function esObjeto(valor: unknown): valor is Record<string, unknown> {
  return typeof valor === "object" && valor !== null && !Array.isArray(valor);
}

function esTexto(valor: unknown): valor is string {
  return typeof valor === "string";
}

function esTextoONulo(valor: unknown): boolean {
  return valor === null || esTexto(valor);
}

function esNumeroONulo(valor: unknown, minimo: number): boolean {
  return (
    valor === null ||
    (typeof valor === "number" && Number.isInteger(valor) && valor >= minimo)
  );
}

// Comprobar las advertencias del análisis.
function esAdvertencia(valor: unknown): boolean {
  return esObjeto(valor) && esTexto(valor.code) && esTexto(valor.message);
}

function esListaAdvertencias(valor: unknown): boolean {
  return Array.isArray(valor) && valor.every(esAdvertencia);
}

// Comprobar los datos de la fotografía.
function esFoto(valor: unknown): boolean {
  if (!esObjeto(valor)) return false;

  return (
    esTextoONulo(valor.original_filename) &&
    esTextoONulo(valor.content_type) &&
    esNumeroONulo(valor.size_bytes, 0) &&
    esNumeroONulo(valor.width_px, 1) &&
    esNumeroONulo(valor.height_px, 1) &&
    esTextoONulo(valor.sha256)
  );
}

// Comprobar la identidad del modelo.
function esModelo(valor: unknown): boolean {
  if (valor === null) return true;

  return esObjeto(valor) && esTexto(valor.model_id) && esTexto(valor.model_version) &&
    (valor.classification === undefined || valor.classification === null ||
      valor.classification === "EXPERIMENTAL_NO_VALIDADO");
}

// Comprobar un hallazgo preliminar.
function esHallazgo(valor: unknown): boolean {
  if (!esObjeto(valor)) return false;

  if (!esTexto(valor.model_output_label)) {
    return false;
  }

  const catalogo = valor.catalog_reference;

  if (
    catalogo !== null &&
    !(
      esObjeto(catalogo) &&
      esTexto(catalogo.catalog_id) &&
      esTexto(catalogo.category) &&
      esTexto(catalogo.display_name)
    )
  ) {
    return false;
  }

  const confianza = valor.confidence;

  if (
    confianza !== null &&
    !(
      esObjeto(confianza) &&
      typeof confianza.value === "number" &&
      Number.isFinite(confianza.value) &&
      esTexto(confianza.scale)
    )
  ) {
    return false;
  }

  return true;
}

function esProbabilidad(valor: unknown): boolean {
  return esObjeto(valor) && esTexto(valor.source_id) && esTexto(valor.original_label) &&
    typeof valor.probability === "number" && Number.isFinite(valor.probability) &&
    valor.probability >= 0 && valor.probability <= 1;
}

// Comprobar el resultado del análisis.
function esResultado(valor: unknown): boolean {
  if (!esObjeto(valor)) return false;

  if (!esListaAdvertencias(valor.limitations)) {
    return false;
  }

  if (valor.status === "inconclusive") {
    return true;
  }

  if (valor.status === "preliminary") {
    return Array.isArray(valor.findings) && valor.findings.every(esHallazgo) &&
      Array.isArray(valor.probabilities) && valor.probabilities.every(esProbabilidad);
  }

  return false;
}

// Validación completa de la respuesta.
export function esRespuestaAnalisis(datos: unknown): datos is AnalysisResponse {
  if (!esObjeto(datos)) {
    return false;
  }

  return (
    esTexto(datos.analysis_id) &&
    esFoto(datos.photo) &&
    esModelo(datos.model) &&
    esResultado(datos.result) &&
    esListaAdvertencias(datos.warnings)
  );
}
