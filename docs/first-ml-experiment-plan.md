# Primer experimento ML de SolanumIA

## Objetivo y alcance

Esta configuración prepara un experimento técnico preliminar, reproducible y local con CPU. No entrena, no descarga pesos, no escribe particiones ni modifica imágenes. Sus 18 salidas son claves de procedencia `(source_id, original_label)`, no 18 condiciones agronómicas distintas ni equivalencias científicas.

## Catálogo y procedencia

`solanumia_ml.experiment.first_experiment_config()` fija el identificador `first-tomato-technical-preliminary`, versión `1.0.0`, semilla `20261024`, y los 18 índices contiguos de `0` a `17`: las 10 etiquetas originales de PlantVillage y las 8 de Tomato-Village, en el orden explícito del contrato. Conserva los hashes de manifiesto B3B de PlantVillage (`a2decf…2193b`) y Tomato-Village (`8eb781…d4db9`) y referencia `reports/b3b_tomato_canonical_catalog.csv` sólo como procedencia; no usa su propuesta canónica para fusionar clases.

La integración `solanumia_ml.preparation.prepare_preliminary_plan` recibe los dos manifiestos originales, asignaciones, aprobaciones y decisiones revisadas. Verifica los bytes de cada manifiesto contra las huellas fijadas en el contrato y utiliza sus registros completos como única entrada del selector protegido. Devuelve un plan en memoria, sin abrir fotografías ni construir o entrenar un modelo. La evidencia de completitud de la cola de similitud es una declaración humana trazable; no demuestra por sí sola que la búsqueda haya encontrado todas las relaciones. El plan siempre permanece no ejecutable, aunque se aporten decisiones y evidencias. La configuración registra CPU, MobileNetV2, pesos aleatorios, TensorFlow 2.21.0 y Keras 3.15.1; no registra métricas reales.

## Contrato de arquitectura y recursos

La arquitectura seleccionable es `MobileNetV2`, `EfficientNetB0` o `ResNet50`. Sus preprocesadores son, respectivamente, los de Keras `mobilenet_v2`, `efficientnet` y `resnet50`. El tamaño por defecto es 224×224, lote 16, tres épocas y CPU con como máximo dos trabajadores y 720 imágenes. El tamaño de salida debe derivarse exclusivamente de `len(config.classes)` cuando una ejecución posterior esté autorizada. Los pesos preentrenados se fijan en `none`; esta fase no construye modelos.

## Selección preliminar y riesgos

La utilidad de selección lee registros de manifiestos sólo en memoria. Agrupa SHA-256 exactos mediante el mecanismo existente, informa clases ausentes, conserva etiqueta y fuente, y declara los candidatos aHash/pHash como riesgo sin resolver: no los convierte en duplicados. Las rutas se validan como relativas y contenidas en la raíz local, sin copiar, mover ni abrir fotografías.

No se emite una lista de entrenamiento. No existe todavía una política aprobada de exclusión para una prueba final independiente; observar registros durante desarrollo podría impedir reutilizarlos como validación final. Cualquier métrica exploratoria futura será técnica, no independiente y no podrá presentarse como rendimiento final.

## Evidencia faltante y autorización

Las seis puertas B3C siguen sin autorizar: falta acta de alcance/cuarentenas, decisiones humanas de relaciones, protección de candidatos que cruzan prueba, elección formal de ruta de etiquetas, conteos de una asignación autorizada y aceptación del riesgo residual. También falta TensorFlow/Keras en `ml/.venv`; no se instalará en esta tarea.

Antes de una primera ejecución debe aprobarse por escrito: la configuración y catálogo de 18 claves; política de exclusión de prueba independiente; decisiones o cuarentenas de la cola B3C; las seis puertas; y un protocolo separado para entrenamiento oficial. El aprendizaje técnico comprueba que el flujo local funciona; la validación científica exige datos independientes, control de fuga y no demuestra por sí sola desempeño en campo.
