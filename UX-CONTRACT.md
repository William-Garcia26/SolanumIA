# Contrato de experiencia inicial

Este contrato cubre la aplicación base; se ampliará cuando el protocolo defina
los flujos públicos de carga y presentación de resultados. El historial queda
fuera del alcance B2A.

## Fuentes de contexto

| Tema | Fuente actual | Estado |
| --- | --- | --- |
| Proposito y poblacion | Solicitud de Fase 1 | Confirmado |
| Protocolo academico | Pendiente de incorporar al repositorio | Bloqueante para reglas clinicas/agronomicas |
| Persistencia y retención | No requerida para el flujo anónimo; condicionada a necesidad aprobada | Pendiente si se justifica |
| Registro, autenticación y permisos | Fuera de alcance público B2A | No implementar |

## Navegacion y estados

- La ruta inicial informa alcance y limites, sin mostrar predicciones.
- Enlaces internos usan anclas o rutas reales; acciones futuras no se simulan.
- Las pantallas reutilizan `LoadingState`, `ErrorState` y `EmptyState` para conservar mensajes, geometria y accesibilidad.
- Los errores tecnicos se traducen a un mensaje de recuperacion; no se muestran detalles internos al usuario.
- La aplicacion tiene un unico idioma inicial: espanol. Las etiquetas accesibles estan en espanol.

## Decisiones diferidas

No se definen aún los detalles de carga de imágenes, consentimiento,
presentación de resultados, recomendaciones o eliminación. El flujo B2A no
incluye cuentas, roles, historial ni persistencia por defecto. Una futura
persistencia exige fuente académica y política de privacidad antes de una
implementación de interfaz.
