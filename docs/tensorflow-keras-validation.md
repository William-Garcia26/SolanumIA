# Validación reproducible de TensorFlow/Keras

La construcción de arquitecturas se validó en Windows 10 (CPU) con Python
3.11.9, TensorFlow 2.21.0 y Keras 3.15.1. `ml/pyproject.toml` fija las dos
versiones para que el entorno sea reproducible; esta validación no actualiza ni
instala dependencias.

Desde la raíz del repositorio, las comprobaciones son:

```powershell
& ml/.venv/Scripts/python.exe -m pip check
& ml/.venv/Scripts/python.exe -c "import tensorflow as tf; import keras; print(tf.__version__); print(keras.__version__)"
& ml/.venv/Scripts/python.exe -m pytest
```

Las fábricas construyen individualmente MobileNetV2, EfficientNetB0 y ResNet50
con entrada `(224, 224, 3)`, `weights=None` y un número de salidas explícito.
Las pruebas usan únicamente un tensor sintético de ceros de tamaño
`(1, 224, 224, 3)`, comprueban 18 salidas y liberan la sesión entre modelos.
No se leen imágenes, no se crean particiones y no se entrena ningún modelo.

El entrenamiento continúa bloqueado por `ExperimentalStepPending` en
`solanumia_ml.training.train_experiment()` mientras B3C permanezca
`NO_AUTORIZADO`.
