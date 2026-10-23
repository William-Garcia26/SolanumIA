# Contratos API - Fase B1

## Alcance y estado

La especificacion se publica en `GET /openapi.json` y su interfaz esta en
`GET /docs`. Solo `GET /api/v1/health` esta operativo en esta fase.

Las operaciones de negocio aparecen en OpenAPI para que el frontend pueda
generar tipos e integrar sus pantallas, pero todas incluyen
`x-solanumia-implementation-status: planned`. No tienen handler: invocarlas
ahora devuelve `404`, y no deben presentarse como capacidades funcionales.

## Operaciones planificadas

| Ruta | Entrada prevista | Respuesta prevista | Codigos futuros documentados |
| --- | --- | --- | --- |
| `POST /api/v1/diagnoses` | `multipart/form-data`; archivo binario `image` requerido, mas `client_request_id` opcional | `AnalysisResponse` | 200, 400, 415, 422, 503 |
| `GET /api/v1/catalog` | Sin cuerpo | `CatalogResponse` | 200, 503 |
| `POST /api/v1/auth/register` | `RegistrationRequest` | `UserProfile` | 201, 409, 422 |
| `POST /api/v1/auth/login` | `LoginRequest` | `AuthenticationResponse` | 200, 401, 422 |
| `GET /api/v1/users/me/history` | Identidad futura | `HistoryResponse` | 200, 401, 403 |
| `GET /api/v1/admin/permissions/{subject_id}` | Identidad y permiso administrativo futuros | `PermissionResponse` | 200, 401, 403, 404 |

Los codigos de la tabla describen el comportamiento esperado una vez que se
implemente cada operacion, no el comportamiento presente de rutas ausentes.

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

## Autorizacion y datos pendientes

Registro, login, historial y permisos son contratos de comunicacion, no una
implementacion de identidad. No hay credenciales, sesiones, tokens, base de
datos ni autorizacion simulada. Faltan por decidir la politica de autenticacion,
roles/permisos, retencion de fotografias e historial, y la taxonomia revisada.
