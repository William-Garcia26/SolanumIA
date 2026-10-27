    const API_BASE_URL =
    import.meta.env.VITE_API_BASE_URL || "http://localhost:8000";

    const MAX_SIZE = 8 * 1024 * 1024;

    const TIPOS_PERMITIDOS = [
    "image/jpeg",
    "image/png",
    ];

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

    // Validar la fotografía antes de enviarla.
    function validarFotografia(archivo: File): void {
    if (!archivo) {
        throw new ErrorAnalisisApi(
        "Debes seleccionar una fotografía.",
        400,
        "image_required",
        );
    }

    if (!TIPOS_PERMITIDOS.includes(archivo.type)) {
        throw new ErrorAnalisisApi(
        "La API solamente acepta fotografías JPG o PNG.",
        415,
        "unsupported_media_type",
        );
    }

    if (archivo.size > MAX_SIZE) {
        throw new ErrorAnalisisApi(
        "La fotografía no debe superar los 8 MB.",
        413,
        "image_too_large",
        );
    }
    }

    // Crear un error estándar de cancelación.
    function errorCancelacion(): DOMException {
    return new DOMException(
        "La solicitud fue cancelada.",
        "AbortError",
    );
    }

    // Enviar una fotografía al backend FastAPI.
    export async function enviarFotografiaApi(
    archivo: File,
    signal?: AbortSignal,
    ): Promise<unknown> {
    validarFotografia(archivo);

    // Evitar enviar solicitudes previamente canceladas.
    if (signal?.aborted) {
        throw errorCancelacion();
    }

    const formulario = new FormData();
    formulario.append("image", archivo);

    let respuesta: Response;

    try {
        respuesta = await fetch(
        `${API_BASE_URL}/api/v1/diagnoses`,
        {
            method: "POST",
            body: formulario,
            signal,
        },
        );
    } catch (error) {
        // No convertir una cancelación en error de conexión.
        if (signal?.aborted) {
        throw error;
        }

        throw new ErrorAnalisisApi(
        "No fue posible conectar con el servidor de SolanumIA.",
        0,
        "connection_error",
        );
    }

    // Comprobar si se canceló mientras llegaba la respuesta.
    if (signal?.aborted) {
        throw errorCancelacion();
    }

    // Leer la respuesta del servidor.
    let datos: unknown;

    try {
        datos = await respuesta.json();
    } catch (error) {
        // Distinguir cancelación de JSON no válido.
        if (signal?.aborted) {
        throw error;
        }

        datos = {};
    }

    // Evitar procesar resultados de una solicitud cancelada.
    if (signal?.aborted) {
        throw errorCancelacion();
    }

    if (!respuesta.ok) {
        const errorApi = datos as ErrorApi;

        throw new ErrorAnalisisApi(
        errorApi?.error?.message ||
            "No fue posible procesar la fotografía.",
        respuesta.status,
        errorApi?.error?.code,
        );
    }

    // La API todavía no devuelve un diagnóstico real.
    return datos;
    }
