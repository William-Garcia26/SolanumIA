# Prueba técnica de entrenamiento sintético

Esta prueba comprueba un paso real de entrenamiento y la recuperación de un modelo MobileNetV2 en CPU. Solo genera tensores artificiales en memoria; no recibe rutas, fotografías ni conjuntos de datos. Sus resultados son exclusivamente técnicos y carecen de significado diagnóstico.

Se reutilizan la configuración preliminar y la construcción existente: entrada RGB 224 × 224 con valores sintéticos entre 0 y 255, 18 salidas, preprocesamiento integrado, pesos aleatorios (`weights=None`), base congelada y clasificador entrenable. Se usa una imagen, una etiqueta artificial, semilla fija y un solo paso Adam. Se comprueban pérdida y gradientes finitos, gradiente no nulo, modificación de parámetros y forma de salida. El modelo se guarda en un directorio temporal, se libera antes de cargarlo, y se compara la salida recuperada. La carga recibe explícitamente la función de preprocesamiento existente. El directorio se elimina y se libera la sesión Keras al terminar, incluso ante errores. No se descargan pesos ni se conservan modelos.

Desde `ml`, con el entorno ya instalado:

```powershell
.\.venv\Scripts\python.exe -m pytest tests/test_synthetic_smoke.py -m tensorflow -q -s -p no:cacheprovider
```

En la ejecución verificada: pérdida 2.8903718, norma global de gradientes 0.9718254, cambio máximo de parámetro 0.00099999, salida `(1, 18)` y diferencia máxima de salida tras la carga 0. Estos valores solo evidencian funcionamiento técnico; pueden variar según plataforma. El proceso terminó correctamente; no se midió el pico de memoria. La suite ligera pasó con 66 pruebas y Ruff no encontró errores. Keras emitió advertencias de deprecación de NumPy durante la serialización.

Esto no evalúa aprendizaje útil, calidad de datos, precisión diagnóstica, generalización, independencia ni rendimiento con fotografías reales. La base congelada no se entrena en esta prueba. Antes de utilizar fotografías reales siguen siendo necesarias las decisiones y evidencias de elegibilidad, protección de reservas, revisión de conexiones y autorización separada descritas en [la revisión de elegibilidad](first-training-eligibility-review.md). Las seis puertas B3C y los bloqueos de entrenamiento preliminar y oficial no cambian.

## Integración con imágenes temporales

La prueba `tests/test_image_training_integration.py` genera imágenes RGB temporales para las 18 clases, construye un inventario y una selección sintéticos y los pasa por el adaptador. Verifica la correspondencia entre cada imagen y su etiqueta, y ejecuta un paso en CPU con MobileNetV2, `weights=None`, comprobando pérdida, gradientes y actualización de parámetros. No usa imágenes de los conjuntos reales ni concede autorización para entrenarlos.

```powershell
.\.venv\Scripts\python.exe -m pytest tests/test_image_training_integration.py -m tensorflow -q -s -p no:cacheprovider
```

Referencias de los conjuntos estudiados:

- Mohanty, S. P., Hughes, D. P. y Salathé, M. (2016). [Using Deep Learning for Image-Based Plant Disease Detection](https://doi.org/10.3389/fpls.2016.01419). *Frontiers in Plant Science*, 7, 1419.
- Gehlot, M. et al. (2023). [“Tomato-Village”: a dataset for end-to-end tomato disease detection in a real-world environment](https://doi.org/10.1007/s00530-023-01158-y). *Multimedia Systems*, 29, 3305–3328.

La cita reconoce la procedencia académica; no constituye una licencia ni autorización de uso de los datos. Las condiciones de uso requieren verificación independiente.

## Ejecutor sintético de varias épocas

`run_synthetic_training(epochs=2, batch_size=2)` crea dos imágenes artificiales en un directorio temporal, las procesa por el adaptador existente y ejecuta hasta tres épocas en CPU con lotes de uno o dos elementos. Solo acepta esos dos argumentos enteros; no admite rutas, datos ni planes. Devuelve las pérdidas medias por época, el cambio máximo de pesos, la diferencia tras guardar y recuperar el modelo, la configuración, la semilla y la versión. Comprueba pérdidas, gradientes y parámetros finitos. El artefacto y las imágenes se eliminan al terminar; no se mide el pico de memoria, pero el número de imágenes y el tamaño del lote están acotados. La base permanece congelada y el clasificador se actualiza.

Esta ejecución es una prueba técnica, no un modelo diagnóstico validado. No autoriza el uso de fotografías reales ni modifica las seis puertas B3C o los bloqueos oficiales.
