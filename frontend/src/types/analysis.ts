import type { AnalysisResponse } from "../services/analysisTypes";

export interface Consentimiento {
    guardarHistorial: boolean;
    guardarImagenes: boolean;
    respondido: boolean;
}

export type Categoria =
    | "sana"
    | "enfermedad_fungica"
    | "enfermedad_bacteriana"
    | "plaga"
    | "deficiencia_nutricional"
    | "no_concluyente";

export interface ResultadoDemostracion {
    id: string;
    fecha: string;
    categoria: Categoria;
    etiqueta: string;
    confianza: number;
    incertidumbre: number;
    concluyente: boolean;
    demo: true;
}

export interface ResultadoExperimental {
    id: string;
    fecha: string;
    categoria: "no_concluyente";
    etiqueta: string;
    confianza: number;
    incertidumbre: number;
    concluyente: false;
    demo: false;
    respuesta: AnalysisResponse;
}

export type ResultadoAnalisis = ResultadoDemostracion | ResultadoExperimental;
