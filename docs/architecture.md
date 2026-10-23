# Arquitectura de SolanumIA

## Objetivo

Separar la experiencia web, la API, la persistencia y la experimentacion para que una actualizacion de modelo no modifique la interfaz ni acople el servidor a un notebook.

```text
React/Vite --HTTP--> FastAPI (/api/v1) --futura interfaz--> adaptador de inferencia
                         |                                  |
                         +-- futura capa repositorio --------+-- artefacto versionado
                         |
                         +-- PostgreSQL (solo cuando se configure)

ml/ -- manifiestos y particiones --> entrenamiento/evaluacion/exportacion --> model_artifacts/
```

## Responsabilidades

- `frontend`: rutas, componentes, cliente HTTP, tipos y presentacion. No contiene reglas de entrenamiento ni consultas SQL.
- `backend`: contratos HTTP, configuracion, servicios y puertos de persistencia/inferencia. No carga un modelo al iniciar.
- `ml`: validacion y catalogacion de datos, experimentos reproducibles y exportacion. No expone rutas HTTP.
- `data`: documentacion y manifiestos; los datos descargados permanecen ignorados.
- `infrastructure`: imagenes y Compose declarativos; no incluye secretos.

## Restricciones de fase

La API funciona sin base de datos y la interfaz no pide un diagnostico. Alembic y SQLAlchemy estan preparados estructuralmente, pero no se han creado tablas ni migraciones. Todo mapeo de etiquetas y toda afirmacion de rendimiento queda pendiente de los datos reales y el protocolo.
