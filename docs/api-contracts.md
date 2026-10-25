# Contratos API — diseño B2A para revisión

## Alcance y estado

La especificación vigente se publica en `GET /openapi.json` y su interfaz está
en `GET /docs`. `GET /api/v1/health` está operativo; `POST /api/v1/diagnoses`
recibe y valida fotografías, pero todavía no realiza análisis: una imagen válida recibe 503.

Este es el contrato objetivo de B2A, pendiente de implementación completa.
Las operaciones de negocio aún marcadas `planned` no tienen handler: invocarlas
ahora devuelve `404`, y no deben presentarse como capacidades funcionales.

## Operaciones planificadas

| Ruta | Entrada prevista | Respuesta prevista | Codigos futuros documentados |
| --- | --- | --- | --- |
| `POST /api/v1/diagnoses` | `multipart/form-data`; `image` requerido y `client_request_id` opcional | Validación técnica; análisis no disponible | 400, 413, 415, 422, 503, 500 |
| `GET /api/v1/catalog` | Sin cuerpo | `CatalogResponse` | 200, 503 |

Los códigos futuros describen el comportamiento esperado al implementar cada operación.

El alcance B2A es público: no contempla registro, inicio de sesión, historial,
roles ni permisos. Las entradas heredadas de OpenAPI para esas capacidades se
retirarán del contrato planificado al implementarlo; no se activarán ni se
sustituirán por una autorización simulada. Todos los clientes —computadora,
teléfono y tableta— usan estas mismas rutas, cuerpos, respuestas y códigos.

En concreto, `POST /api/v1/auth/register`, `POST /api/v1/auth/login`,
`GET /api/v1/users/me/history` y
`GET /api/v1/admin/permissions/{subject_id}` son contratos B1 heredados que
siguen sin handler y devuelven `404` en el estado actual. Para B2A están fuera
de alcance y no deben anunciarse como operaciones disponibles; la futura
alineación de OpenAPI los retirará, no los implementará.

## Recepción de fotografías

```sh
curl -X POST http://localhost:8000/api/v1/diagnoses \
  -F "image=@hoja.jpg;type=image/jpeg" -F "client_request_id=ejemplo"
```

Se aceptan JPEG (`.jpg`, `.jpeg`, `image/jpeg`) y PNG (`.png`, `image/png`),
con extensión, MIME y contenido coherentes. El límite predeterminado es 10 MiB,
configurable mediante `IMAGE_MAX_BYTES` (1 a 50 MiB). Cada dimensión debe ser
al menos 32 y como máximo 20 000 píxeles; el total no puede superar 20 millones.
Se comprueba y decodifica el archivo completo y se convierte a RGB en memoria.
La imagen no se conserva; el formulario temporal se cierra tras la solicitud.

La entrada ASGI limita el cuerpo completo a `IMAGE_MAX_BYTES` más 64 KiB
para límites multipart, cabeceras de partes y campos; cuenta los bytes recibidos
sin depender de `Content-Length`. El archivo se comprueba además por separado.
Starlette puede usar archivos temporales mientras procesa las partes, que se
cierran al terminar o rechazar la solicitud. Este límite no evita por sí solo
el agotamiento por muchas solicitudes concurrentes, conexiones lentas o buffers
del servidor. En producción se necesitan límites de concurrencia, tiempos y
recursos en la infraestructura de despliegue.

Una imagen vacía, corrupta o con dimensiones inválidas recibe 400; el tamaño
excesivo recibe 413; el formato o metadatos incompatibles reciben 415. Si falta
`image`, se responde 422 con `validation_error` y `details.issues`. Una imagen
válida recibe 503 `analysis_unavailable`. Los errores inesperados reciben 500
sin detalles internos. Todos usan el sobre `error` documentado abajo.

La futura interfaz de cámara o galería puede enviar el archivo con este mismo
formulario y su MIME real. No existe aún diagnóstico funcional ni historial.

## Diagnostico y catalogo

El contrato interno `DetectorResult` identifica el artefacto detector y distingue
`TOMATO_LEAF`, `NOT_TOMATO_LEAF` e `INCONCLUSIVE`, con mensajes en español.
Un detector validado es condición previa para enviar `TOMATO_LEAF` al clasificador;
los otros resultados deben pedir otra fotografía. La conexión futura deberá conservar
la identidad de ambos modelos y la fotografía en la trazabilidad. Actualmente no hay
detector ni clasificador conectados y la ruta devuelve `analysis_unavailable` después de validar la imagen.

`AnalysisResponse` conserva la fotografia observada (`PhotoMetadata`), la
identidad/version del artefacto (`ModelIdentity` cuando aplique), advertencias
y limitaciones. El resultado discriminado puede ser `preliminary` o
`inconclusive`. Una conclusion preliminar solo transporta la etiqueta original
del modelo, una referencia de catalogo ya revisada y una observacion de
confianza con escala declarada, si estas existen.

No se han fijado nombres de clases, metricas, umbrales, bandas de confianza ni
afirmaciones de rendimiento. El ejemplo de OpenAPI devuelve un resultado no
concluyente sin hallazgos cientificos.

`CatalogResponse` admite exclusivamente las familias de interfaz `disease`,
`pest`, `nutritional_deficiency` y `healthy_leaf`. Sus entradas concretas,
nombres cientificos y version se publicaran despues de inspeccionar
PlantVillage, Tomato-Village y el protocolo academico.

## Errores

Todo error de aplicacion usa `ErrorResponse`: `error.code`, `error.message` y
`error.details`. Los errores de validacion HTTP 422 usan el mismo sobre con
`details.issues`; cada elemento contiene `loc`, `msg` y `type`. Los detalles no
deben incluir secretos.

## Ejecución local y datos pendientes

La futura operación de análisis ejecutará inferencia centralizada en FastAPI
con un artefacto evaluado disponible localmente en el perfil de demostración.
No puede devolver un resultado pregrabado ni uno inventado si el artefacto no
está disponible: en ese caso aplica el error de servicio del contrato.

No hay credenciales, sesiones, tokens, base de datos ni autorización simulada.
Una fotografía anónima se procesa de manera transitoria, salvo que una futura
necesidad de almacenamiento sea aprobada y documentada. Faltan por decidir la
taxonomía revisada, el artefacto elegido tras comparar MobileNetV2,
EfficientNetB0 y ResNet50, y las pruebas reales de compatibilidad, rendimiento
y operación sin conexión externa.
