# Prueba técnica de entrenamiento sintético

Esta prueba comprueba un paso real de entrenamiento y la recuperación de un modelo MobileNetV2 en CPU. Solo genera tensores artificiales en memoria; no recibe rutas, fotografías ni conjuntos de datos. Sus resultados son exclusivamente técnicos y carecen de significado diagnóstico.

Se reutilizan la configuración preliminar y la construcción existente: entrada RGB 224 × 224 con valores sintéticos entre 0 y 255, 18 salidas, preprocesamiento integrado, pesos aleatorios (`weights=None`), base congelada y clasificador entrenable. Se usa una imagen, una etiqueta artificial, semilla fija y un solo paso Adam. Se comprueban pérdida y gradientes finitos, gradiente no nulo, modificación de parámetros y forma de salida. El modelo se guarda en un directorio temporal, se libera antes de cargarlo, y se compara la salida recuperada. La carga recibe explícitamente la función de preprocesamiento existente. El directorio se elimina y se libera la sesión Keras al terminar, incluso ante errores. No se descargan pesos ni se conservan modelos.

Desde `ml`, con el entorno ya instalado:

```powershell
.\.venv\Scripts\python.exe -m pytest tests/test_synthetic_smoke.py -m tensorflow -q -s -p no:cacheprovider
```

En la ejecución verificada: pérdida 2.8903718, norma global de gradientes 0.9718254, cambio máximo de parámetro 0.00099999, salida `(1, 18)` y diferencia máxima de salida tras la carga 0. Estos valores solo evidencian funcionamiento técnico; pueden variar según plataforma. El proceso terminó correctamente; no se midió el pico de memoria. La suite ligera pasó con 66 pruebas y Ruff no encontró errores. Keras emitió advertencias de deprecación de NumPy durante la serialización.

Esto no evalúa aprendizaje útil, calidad de datos, precisión diagnóstica, generalización, independencia ni rendimiento con fotografías reales. La base congelada no se entrena en esta prueba. Antes de utilizar fotografías reales siguen siendo necesarias las decisiones y evidencias de elegibilidad, protección de reservas, revisión de conexiones y autorización separada descritas en [la revisión de elegibilidad](first-training-eligibility-review.md). Las seis puertas B3C y los bloqueos de entrenamiento preliminar y oficial no cambian.
