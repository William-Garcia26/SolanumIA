# Integración de fotografías: React y FastAPI

Esta guía describe el contrato existente en el commit `e58db18`. La ruta valida la fotografía, pero **todavía no realiza análisis**: una imagen válida recibe HTTP 503 con `analysis_unavailable`. No se deben mostrar enfermedades, porcentajes ni resultados simulados. `AnalysisResponse` es un esquema para una capacidad futura, no una respuesta exitosa de esta operación. OpenAPI marca la operación como `validation_only` y no documenta un 200.

## Solicitud y límites

`POST /api/v1/diagnoses`, con cuerpo `multipart/form-data`:

| Campo | Tipo | Obligatorio | Uso |
| --- | --- | --- | --- |
| `image` | Archivo binario | Sí | Fotografía JPEG o PNG. |
| `client_request_id` | Texto | No | Identificador de correlación definido por el cliente; actualmente el servidor lo descarta. |

El nombre, el MIME declarado y el contenido deben coincidir: `.jpg` o `.jpeg` con `image/jpeg`, o `.png` con `image/png`. No se aceptan HEIC, WebP ni otros formatos en esta ruta. El servidor comprueba y decodifica la imagen completa. Cada dimensión debe estar entre 32 y 20 000 píxeles, inclusive, y el producto no debe superar 20 000 000 píxeles.

El límite predeterminado del archivo es **10 MiB (10 485 760 bytes)**. `IMAGE_MAX_BYTES` puede configurarse en el backend entre 1 byte y 50 MiB; acuerden el valor del entorno antes de fijar una validación en el cliente. Además, el cuerpo multipart completo está limitado a ese valor más 64 KiB para separadores, cabeceras y campos. La validación del navegador es orientativa: el servidor sigue siendo la autoridad y puede rechazar un archivo corrupto, con dimensiones inválidas o metadatos incompatibles.

La URL base existente es `VITE_API_BASE_URL`; el cliente usa por defecto `http://localhost:8000/api/v1`. La ruta se agrega como `/diagnoses`, sin repetir `/api/v1`. La variable puede definirse en `frontend/.env.local` según el entorno; no incluye una barra final en la convención actual. El cliente `frontend/src/services/http/client.ts` expone `getJson` solo para GET y no admite cuerpos multipart ni conserva el sobre de error; no debe usarse para esta solicitud sin ampliarlo posteriormente. El ejemplo siguiente usa la misma URL base con `fetch`.

**No establezcan manualmente `Content-Type: multipart/form-data`**: el navegador debe añadir el `boundary` correspondiente al `FormData`.

## Flujo recomendado

1. Ofrecer selección desde galería mediante `input type="file"` con `accept="image/jpeg,image/png"`.
2. Ofrecer captura cuando el dispositivo lo permita, por ejemplo con otro input y `capture="environment"`. `accept` y `capture` son sugerencias: no garantizan apertura directa de cámara ni comportamiento uniforme en todos los dispositivos o navegadores.
3. Mostrar vista previa con texto alternativo y permitir elegir otra fotografía. Liberar la URL de objeto al sustituirla o desmontar el componente.
4. Antes de enviar, comprobar selección, tamaño, extensión y MIME; explicar que el backend también verifica contenido y dimensiones. No renombrar un HEIC como JPEG para intentar convertirlo.
5. Informar del envío con un estado de carga accesible y evitar envíos duplicados. Permitir cancelar mediante `AbortController` cuando sea compatible; abortar la petición del navegador no garantiza detener el trabajo que ya llegó al servidor.
6. Mostrar errores comprensibles y conservar la opción de seleccionar otra fotografía. Usar etiquetas asociadas a los controles, foco visible, mensajes anunciables con `role="status"` o `role="alert"`, y controles utilizables con teclado y tacto. Adaptar vista previa y botones al ancho disponible sin desbordamiento.

## Ejemplo TypeScript: envío y errores

El límite del ejemplo corresponde al valor predeterminado; sustitúyanlo por el valor acordado para el entorno si se configura otro. El tiempo de espera es una decisión de interfaz, no un límite anunciado por el backend. El código trata cualquier respuesta exitosa inesperada como cambio de contrato, sin inventar resultados.

```ts
const apiBaseUrl = import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000/api/v1";
const maxBytes = 10 * 1024 * 1024;

export function validarArchivo(file: File): string | null {
  if (file.size === 0) return "La fotografía está vacía.";
  if (file.size > maxBytes) return "La fotografía supera el límite de 10 MiB.";
  const extension = file.name.toLowerCase().match(/\.(jpg|jpeg|png)$/)?.[1];
  const mimeEsperado = extension === "png" ? "image/png" :
    extension === "jpg" || extension === "jpeg" ? "image/jpeg" : null;
  if (!mimeEsperado || file.type.toLowerCase() !== mimeEsperado) {
    return "Elige una fotografía JPEG o PNG con extensión y formato compatibles.";
  }
  return null;
}

function codigoError(body: unknown): string | undefined {
  if (typeof body !== "object" || body === null || !("error" in body)) return;
  const error = body.error;
  if (typeof error !== "object" || error === null || !("code" in error)) return;
  return typeof error.code === "string" ? error.code : undefined;
}

function mensajeHttp(status: number, code?: string): string {
  if (status === 503 && code === "analysis_unavailable") {
    return "Recibimos tu fotografía, pero el análisis con inteligencia artificial todavía no está disponible.";
  }
  switch (status) {
    case 400: return "La imagen no es válida o sus dimensiones no son compatibles. Elige otra fotografía.";
    case 413: return "La fotografía o la solicitud supera el tamaño permitido.";
    case 415: return "El formato de la fotografía no es compatible. Usa JPEG o PNG.";
    case 422: return "La solicitud está incompleta o no es válida. Selecciona una fotografía e inténtalo de nuevo.";
    case 503: return "El servicio de análisis no está disponible en este momento.";
    case 500: return "Ocurrió un error inesperado. Inténtalo más tarde.";
    default: return "No se pudo procesar la solicitud. Inténtalo más tarde.";
  }
}

export async function enviarFotografia(
  file: File,
  signal: AbortSignal,
  clientRequestId?: string,
): Promise<string> {
  const problema = validarArchivo(file);
  if (problema) return problema;

  const form = new FormData();
  form.append("image", file);
  if (clientRequestId) form.append("client_request_id", clientRequestId);
  // AbortError y errores de red se propagan para distinguirlos en la interfaz.
  const response = await fetch(`${apiBaseUrl}/diagnoses`, {
    method: "POST",
    headers: { Accept: "application/json" },
    body: form,
    signal,
  });
  if (response.ok) return "El servicio devolvió una respuesta inesperada; revisa el contrato.";
  const body: unknown = await response.json().catch(() => null);
  return mensajeHttp(response.status, codigoError(body));
}
```

Los errores de aplicación usan `{ "error": { "code": string, "message": string, "details": object } }`. En 422, `error.code` es `validation_error` y `error.details.issues` contiene elementos con `loc`, `msg` y `type`. Por ejemplo, si falta el archivo, la ubicación puede ser `["body", "image"]`. El cuerpo puede no ser JSON si falla un intermediario; no supongan que siempre existe el sobre. Los códigos 413 pueden ser `file_too_large` o `request_too_large`. El texto del servidor puede servir para diagnóstico técnico, pero la interfaz debe usar mensajes seguros y comprensibles.

## Ejemplo React: selección, vista previa y cancelación

Este componente usa las funciones anteriores desde el mismo módulo. La selección repetida del mismo archivo funciona porque se limpia el valor del input después de leerlo. El temporizador y la cancelación distinguen timeout, cancelación voluntaria y fallo de red; una petición abortada no se presenta como fallo de red.

```tsx
import { useEffect, useRef, useState, type ChangeEvent } from "react";

export function SelectorFotografia() {
  const [file, setFile] = useState<File | null>(null);
  const [preview, setPreview] = useState<string | null>(null);
  const [mensaje, setMensaje] = useState("");
  const [cargando, setCargando] = useState(false);
  const controller = useRef<AbortController | null>(null);

  useEffect(() => {
    if (!file) { setPreview(null); return; }
    const url = URL.createObjectURL(file);
    setPreview(url);
    return () => URL.revokeObjectURL(url);
  }, [file]);

  useEffect(() => () => { controller.current?.abort(); }, []);

  function seleccionar(event: ChangeEvent<HTMLInputElement>) {
    const elegido = event.currentTarget.files?.[0] ?? null;
    event.currentTarget.value = "";
    if (!elegido) return;
    setFile(elegido);
    setMensaje(validarArchivo(elegido) ?? "");
  }

  async function enviar() {
    if (!file || controller.current) return;
    const active = new AbortController();
    controller.current = active;
    let timeout = false;
    const timer = window.setTimeout(() => { timeout = true; active.abort(); }, 30_000);
    setCargando(true);
    setMensaje("");
    try {
      setMensaje(await enviarFotografia(file, active.signal));
    } catch {
      setMensaje(active.signal.aborted
        ? (timeout ? "La solicitud agotó el tiempo de espera." : "Envío cancelado.")
        : "No se pudo conectar con el servicio. Revisa tu conexión e inténtalo de nuevo.");
    } finally {
      window.clearTimeout(timer);
      if (controller.current === active) controller.current = null;
      setCargando(false);
    }
  }

  return (
    <section>
      <label htmlFor="galeria">Elegir fotografía de la galería</label>
      <input id="galeria" type="file" accept="image/jpeg,image/png" onChange={seleccionar} disabled={cargando} />
      <label htmlFor="camara">Tomar fotografía</label>
      <input id="camara" type="file" accept="image/jpeg,image/png" capture="environment" onChange={seleccionar} disabled={cargando} />
      {preview && <img src={preview} alt="Vista previa de la fotografía seleccionada" style={{ maxWidth: "100%" }} />}
      <button type="button" onClick={enviar} disabled={!file || cargando}>Enviar fotografía</button>
      {cargando && <button type="button" onClick={() => controller.current?.abort()}>Cancelar envío</button>}
      <p role="status" aria-live="polite">{cargando ? "Enviando fotografía…" : mensaje}</p>
    </section>
  );
}
```

## CORS y dispositivos

El backend permite por defecto el origen `http://localhost:5173`; `CORS_ORIGINS` acepta una lista de orígenes explícitos separados por comas, sin `*`. Un origen comprende esquema, host y puerto: el origen desde el que se abre el frontend en el dispositivo debe estar autorizado. Se permiten los métodos `GET`, `POST`, `PUT`, `PATCH`, `DELETE` y `OPTIONS`, y las cabeceras `Accept`, `Authorization`, `Content-Type` y `X-Request-ID`; no se habilitan credenciales CORS.

En celular o tablet, `localhost` apunta al propio dispositivo, no a la computadora del backend. Usen una URL del backend realmente accesible desde ese dispositivo y configuren `VITE_API_BASE_URL` con `/api/v1`; acuerden la dirección y el origen reales del entorno con quien lo administre. Revisen conectividad, firewall y compatibilidad de esquema: una página HTTPS puede bloquear llamadas HTTP por contenido mixto. CORS no sustituye la conectividad y un fallo de CORS puede aparecer en `fetch` como error de red. Los cambios de configuración y el arranque de servicios requieren coordinación con el equipo.

## Matriz de pruebas manuales para el equipo

Pendientes de ejecución; registrar dispositivo, versión de navegador, entorno, resultado y evidencia. Una imagen válida actualmente debe terminar en 503 `analysis_unavailable`, no en diagnóstico.

| Caso | Comprobación esperada |
| --- | --- |
| Android Chrome | Galería, opción de cámara, vista previa, envío y controles táctiles. |
| iPhone Safari | Galería y cámara según disponibilidad; comprobar JPEG/PNG y comunicar formatos no admitidos. |
| iPad Safari | Mismo flujo y distribución en orientación vertical y horizontal. |
| Navegador de computadora | Selección de archivo, teclado, foco, vista previa y adaptación al ancho. |
| JPEG válido | `.jpg` o `.jpeg`, MIME y contenido JPEG coherentes; respuesta 503 `analysis_unavailable`. |
| PNG válido | `.png`, MIME y contenido PNG coherentes; respuesta 503 `analysis_unavailable`. |
| Archivo inválido | Formato o MIME incompatible: bloqueo local o 415; imagen corrupta o dimensiones inválidas: 400 del servidor. |
| Archivo superior al límite | Aviso local con el límite configurado; si se envía, 413. |
| Cancelación | Durante un envío aún pendiente, cancelar y mostrar el estado sin confundirlo con error de red. |
| Servidor no disponible | Mostrar error de conexión, sin resultado inventado. |
| Respuesta 503 | Mostrar el mensaje de análisis no disponible; no mostrar diagnóstico. |
| Selección repetida | Sustituir varias imágenes y volver a elegir el mismo archivo; vista previa actualizada y sin acumulación de URL de objeto. |

Verificar también una solicitud sin `image` (422), una respuesta 500 y el tiempo de espera mediante un entorno controlado. No se han ejecutado estas pruebas de dispositivos en la preparación de esta guía.
