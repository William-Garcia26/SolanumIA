// Información de la fotografía recibida.
export interface PhotoMetadata {
  original_filename: string | null;
  content_type: string | null;
  size_bytes: number | null;
  width_px: number | null;
  height_px: number | null;
  sha256: string | null;
}

// Modelo de inteligencia artificial utilizado.
export interface ModelIdentity {
  model_id: string;
  model_version: string;
  classification?: "EXPERIMENTAL_NO_VALIDADO" | null;
}

// Referencia a una categoría revisada.
export interface CatalogReference {
  catalog_id: string;
  category: string;
  display_name: string;
}

// Confianza proporcionada por el modelo.
// No se presupone una escala de 0 a 100.
export interface ConfidenceObservation {
  value: number;
  scale: string;
}

// Hallazgo preliminar de la IA.
export interface PreliminaryFinding {
  source_id?: string | null;
  model_output_label: string;
  catalog_reference: CatalogReference | null;
  confidence: ConfidenceObservation | null;
}

export interface ClassProbability {
  source_id: string;
  original_label: string;
  probability: number;
}

// Advertencias o limitaciones.
export interface WarningOrLimitation {
  code: string;
  message: string;
}

// Resultado preliminar.
export interface PreliminaryResult {
  status: "preliminary";
  findings: PreliminaryFinding[];
  limitations: WarningOrLimitation[];
  probabilities: ClassProbability[];
}

// Resultado no concluyente.
export interface InconclusiveResult {
  status: "inconclusive";
  limitations: WarningOrLimitation[];
}

// Tipos de resultados admitidos.
export type AnalysisResult = PreliminaryResult | InconclusiveResult;

// Respuesta completa de FastAPI.
export interface AnalysisResponse {
  analysis_id: string;
  photo: PhotoMetadata;
  model: ModelIdentity | null;
  result: AnalysisResult;
  warnings: WarningOrLimitation[];
}
