# ADR-0001: Monorepo modular con frontera explicita de ML

**Estado:** Aceptado para Fase 1  
**Fecha:** 2026-10-22  
**Decisores:** Equipo SolanumIA y protocolo academico

## Contexto

La investigacion necesita una interfaz React, una API FastAPI, experimentos TensorFlow/Keras y persistencia futura, sin ejecutar modelos ni bases de datos durante la preparacion inicial.

## Decision

Se adopta un repositorio unico con directorios `frontend`, `backend` y `ml` independientes. La API consume una interfaz de inferencia, no implementaciones de entrenamiento. SQLAlchemy y Alembic se mantienen en el backend, con inicializacion diferida.

## Alternativas consideradas

| Opcion | Ventajas | Desventajas |
| --- | --- | --- |
| Monorepo modular | Trazabilidad comun, contratos cercanos, onboarding simple | Requiere disciplina de limites |
| Repositorios separados | Aislamiento total | Coordinacion y versionado inicial mas costosos |
| ML dentro de FastAPI | Inicio rapido aparente | Acopla dependencias pesadas y ciclos experimentales al servidor |

## Consecuencias

- Se pueden probar frontend y salud de API sin datos, PostgreSQL ni TensorFlow.
- El versionado del modelo y la taxonomia deben documentarse antes de conectar inferencia.
- Los artefactos pesados y datos no se versionan en Git.
