# SolanumIA

SolanumIA es un prototipo web público de apoyo para la detección **preliminar** de enfermedades, plagas y deficiencias nutricionales en hojas de tomate, orientado a pequeños productores de Tisma, Masaya, Nicaragua. Es parte de una investigación universitaria; no sustituye la evaluación agronómica profesional.

## Estado actual

Esta rama contiene el diseño base revisado para B2A. No incluye datasets, modelos entrenados, migraciones ejecutadas, credenciales ni resultados de diagnóstico. El entrenamiento y la evaluación compararán MobileNetV2, EfficientNetB0 y ResNet50 con PlantVillage (`emmarex/plantdisease`) y Tomato-Village conforme al protocolo académico. La taxonomía se publicará sólo tras su revisión; una categoría de tomate verificada sólo podrá excluirse con justificación científica documentada.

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
2. Cree un entorno Python 3.11 y, desde `backend/`, instale `requirements-dev.txt` como se indica en la guía de instalación.
3. En `frontend/`, instale dependencias con npm y ejecute los comandos definidos en `package.json`.
4. Consulte [docs/installation.md](docs/installation.md) y [docs/architecture.md](docs/architecture.md).

La API de salud prevista es `GET /api/v1/health`. No requiere PostgreSQL ni un modelo para responder. El flujo futuro de análisis será público, sin registro ni roles, y la demostración local deberá ejecutar la inferencia real con artefactos locales preparados, sin depender de servicios externos.

## Fuentes de datos previstas

- PlantVillage, version Kaggle `emmarex/plantdisease`.
- Tomato-Village.

Antes de incorporarlos se documentaran licencia, version, checksum, etiquetas originales, procedencia, inventario y particiones. Los directorios de datos y pesos estan excluidos de Git.

## Limites y pendientes

- Revisar el protocolo academico como fuente normativa.
- Inspeccionar datos reales antes de fijar clases, cantidades o mapeos.
- Definir, sólo si se justifica, retención de imágenes y persistencia; el flujo anónimo no requiere base de datos.
- Comprobar mediante pruebas la compatibilidad real en navegadores modernos, el rendimiento en CPU y la operación sin conexión externa.
- Implementar inferencia solo con un modelo evaluado y versionado.
