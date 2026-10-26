    const API_BASE_URL =
    import.meta.env.VITE_API_BASE_URL || "http://localhost:8000";

    export interface ErrorApi {
    error?: {
        code?: string;
        message?: string;
    };
    }

    export class ErrorAnalisisApi extends Error {
    constructor(
        mensaje: string,
        public readonly status: number,
        public readonly codigo?: string,
    ) {
        super(mensaje);
        this.name = "ErrorAnalisisApi";
    }
    }

    export async function enviarFotografiaApi(
    archivo: File,
    signal?: AbortSignal,
    ): Promise<unknown> {
    if (!archivo) {
        throw new ErrorAnalisisApi("Debes seleccionar una fotografía.", 400);
    }

    const tiposPermitidos = ["image/jpeg", "image/png"];

    if (!tiposPermitidos.includes(archivo.type)) {
        throw new ErrorAnalisisApi("Selecciona una fotografía JPG o PNG.", 415);
    }

    const formulario = new FormData();
    formulario.append("image", archivo);

    let respuesta: Response;

    try {
        respuesta = await fetch(`${API_BASE_URL}/api/v1/diagnoses`, {
        method: "POST",
        body: formulario,
        signal,
        });
    } catch (error) {
        if (signal?.aborted) {
        throw error;
        }

        throw new ErrorAnalisisApi(
        "No fue posible conectar con el servidor de SolanumIA.",
        0,
        );
    }

    if (!respuesta.ok) {
        const datos = (await respuesta.json().catch(() => ({}))) as ErrorApi;

        throw new ErrorAnalisisApi(
        datos.error?.message || "No fue posible procesar la fotografía.",
        respuesta.status,
        datos.error?.code,
        );
    }

    return respuesta.json();
    }
