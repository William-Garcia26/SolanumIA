# SolanumIA

SolanumIA es un sistema web de apoyo para la deteccion **preliminar** de enfermedades, plagas y deficiencias nutricionales en hojas de tomate, orientado a pequenos productores de Tisma, Masaya, Nicaragua. Es parte de una investigacion universitaria; no sustituye la evaluacion agronomica profesional.

## Estado actual

Esta rama contiene la arquitectura base. No incluye datasets, modelos entrenados, migraciones ejecutadas, credenciales ni resultados de diagnostico. La taxonomia de clases se definira solamente despues de inspeccionar PlantVillage (`emmarex/plantdisease`) y Tomato-Village conforme al protocolo academico.

## Estructura

```text
frontend/       Aplicacion React, TypeScript y Vite
backend/        API FastAPI y futura capa de persistencia
ml/             Paquete independiente de datos y experimentacion
data/           Documentacion, manifiestos y ubicaciones ignoradas de datos
notebooks/      Exploracion reproducible (sin datos versionados)
configs/        Configuracion no secreta
model_artifacts/ Artefactos locales ignorados por Git
reports/        Informes y metricas reproducibles
docs/           Arquitectura y decisiones
infrastructure/ Dockerfiles y Compose declarativo
```

## Inicio local (cuando se autorice instalar dependencias)

1. Copie `.env.example` a `.env` y complete solo valores locales necesarios.
2. Cree un entorno Python 3.11 e instale `backend/requirements-dev.txt`.
3. En `frontend/`, instale dependencias con npm y ejecute los comandos definidos en `package.json`.
4. Consulte [docs/installation.md](docs/installation.md) y [docs/architecture.md](docs/architecture.md).

La API de salud prevista es `GET /api/v1/health`. No requiere PostgreSQL ni un modelo para responder.

## Fuentes de datos previstas

- PlantVillage, version Kaggle `emmarex/plantdisease`.
- Tomato-Village.

Antes de incorporarlos se documentaran licencia, version, checksum, etiquetas originales, procedencia, inventario y particiones. Los directorios de datos y pesos estan excluidos de Git.

## Limites y pendientes

- Revisar el protocolo academico como fuente normativa.
- Inspeccionar datos reales antes de fijar clases, cantidades o mapeos.
- Definir retencion de imagenes, autenticacion y despliegue.
- Implementar inferencia solo con un modelo evaluado y versionado.
