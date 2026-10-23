# Contratos API — diseño B2A para revisión

## Alcance y estado

La especificación vigente se publica en `GET /openapi.json` y su interfaz está
en `GET /docs`. Solo `GET /api/v1/health` está operativo en esta fase.

Este es el contrato objetivo de B2A, pendiente de implementación y de alinear
la especificación OpenAPI. Por ello no cambia handlers ni respuestas actuales.
Las operaciones de negocio aún marcadas `planned` no tienen handler: invocarlas
ahora devuelve `404`, y no deben presentarse como capacidades funcionales.

## Operaciones planificadas

| Ruta | Entrada prevista | Respuesta prevista | Codigos futuros documentados |
| --- | --- | --- | --- |
| `POST /api/v1/diagnoses` | `multipart/form-data`; archivo binario `image` requerido, mas `client_request_id` opcional | `AnalysisResponse` | 200, 400, 415, 422, 503 |
| `GET /api/v1/catalog` | Sin cuerpo | `CatalogResponse` | 200, 503 |

Los codigos de la tabla describen el comportamiento esperado una vez que se
implemente cada operacion, no el comportamiento presente de rutas ausentes.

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

## Diagnostico y catalogo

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
