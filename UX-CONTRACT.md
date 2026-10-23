# Contrato de experiencia inicial

Este contrato cubre la aplicacion base; se ampliara cuando el protocolo defina flujos de carga, historial y diagnostico.

## Fuentes de contexto

| Tema | Fuente actual | Estado |
| --- | --- | --- |
| Proposito y poblacion | Solicitud de Fase 1 | Confirmado |
| Protocolo academico | Pendiente de incorporar al repositorio | Bloqueante para reglas clinicas/agronomicas |
| Persistencia y retencion | No definida | Pendiente |
| Autenticacion y permisos | No definida | Pendiente |

## Navegacion y estados

- La ruta inicial informa alcance y limites, sin mostrar predicciones.
- Enlaces internos usan anclas o rutas reales; acciones futuras no se simulan.
- Las pantallas reutilizan `LoadingState`, `ErrorState` y `EmptyState` para conservar mensajes, geometria y accesibilidad.
- Los errores tecnicos se traducen a un mensaje de recuperacion; no se muestran detalles internos al usuario.
- La aplicacion tiene un unico idioma inicial: espanol. Las etiquetas accesibles estan en espanol.

## Decisiones diferidas

No se define aun carga de imagenes, consentimiento, resultados, recomendaciones, eliminacion, cuentas ni persistencia. Esas capacidades requieren fuente academica y politica de privacidad antes de una implementacion de interfaz.
