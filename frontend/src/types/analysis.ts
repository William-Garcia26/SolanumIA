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

export interface ResultadoAnalisis {
    id: string;
    fecha: string;
    categoria: Categoria;
    etiqueta: string;
    confianza: number;
    incertidumbre: number;
    concluyente: boolean;
    demo: true;
}
