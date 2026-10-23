# Persistencia PostgreSQL — diseño B2A para revisión

> **Estado: propuesta de alcance.** Este documento no crea una base de datos,
> tablas, modelos SQLAlchemy ni migraciones.

## Decisión

PostgreSQL permanece disponible en la arquitectura como una capacidad futura,
pero no es un requisito para analizar una fotografía anónima. En el flujo
principal de B2A no se crea una cuenta, historial, rol, sesión, fotografía
persistida ni resultado persistido.

```text
fotografía anónima -> validación -> inferencia local/centralizada -> respuesta
                                      |
                                      +-> descarte al finalizar la solicitud
```

Por tanto, una demostración local preparada puede funcionar sin PostgreSQL,
Docker, migraciones ni conectividad externa.

## Criterio para habilitar persistencia

No se conectará PostgreSQL sólo porque esté disponible. Antes de diseñar o
activar una tabla se debe registrar y aprobar una necesidad concreta, su mínimo
de datos, responsable, retención, controles de acceso y prueba de que no puede
resolverse con artefactos o reportes locales versionados.

Necesidades que podrían justificar una propuesta posterior incluyen:

- retención aprobada de resultados para investigación;
- catálogo publicado y administrado con trazabilidad que no pueda mantenerse
  de forma segura como manifiesto versionado;
- auditoría operativa exigida por una política aprobada.

No son una justificación por sí mismas: registro de personas, roles, historial
de navegación, persistencia por defecto de fotografías ni simulación de un
servicio de producción.

## Condiciones de una futura propuesta

Una propuesta de persistencia debe ser aditiva y revisable antes de implementar
modelos de persistencia o una migración. Como mínimo deberá definir:

1. La finalidad específica y por qué el flujo transitorio no es suficiente.
2. Qué información se guarda y qué información, especialmente la fotografía,
   queda excluida.
3. Consentimiento, seguridad, acceso, retención, supresión y recuperación ante
   fallos, cuando corresponda.
4. La relación con el contrato público de API sin introducir registro, roles ni
   resultados falsos.
5. Pruebas de actualización y reversión en PostgreSQL efímero, separadas de la
   demostración local.

Las fotografías no se almacenarán por defecto. Su almacenamiento requeriría una
decisión posterior y explícita de privacidad, no una tabla precreada. Una base
de datos tampoco contiene los pesos de los modelos ni sustituye los manifiestos
de datos, artefactos y evaluación.

## Estado de esta revisión

No se ejecutaron migraciones, no se creó una base de datos y no se modificó la
configuración de conexión. Cualquier estructura anterior que asumiera cuentas,
RBAC, historial o conservación de fotografías queda fuera del alcance público
confirmado para B2A y no debe implementarse sin una nueva decisión de alcance.
