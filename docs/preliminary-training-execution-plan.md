# Plan de ejecución preliminar de entrenamiento

## Decisión interna del responsable — 2026-10-25

El responsable del proyecto confirma el uso previsto de las fotografías locales de PlantVillage y Tomato-Village para desarrollar el prototipo académico SolanumIA y solicita una primera ejecución exploratoria CPU con las 18 etiquetas originales, condicionada a demostrar la elegibilidad de desarrollo y la protección de reservas y pendientes. Esta es una autorización interna de intención y alcance; no acredita licencia ni permiso concedido por terceros. Las condiciones de derechos documentadas siguen pendientes.

La ejecución solicitada no pudo iniciarse: los insumos disponibles no acreditan grupos aprobados de desarrollo ni identifican reservas y cuarentenas finales. Los grupos sin decisión permanecen pendientes y fuera de la selección. La decisión no aprueba ninguna puerta B3C ni modifica el bloqueo del entrenamiento oficial; tampoco convierte una simulación en reserva aprobada.

**Estado: bloqueado.** No se ha seleccionado un subconjunto real ni se ha entrenado. B3C sigue NO_AUTORIZADO; ninguna de sus seis puertas se declara aprobada. Las métricas futuras serán exploratorias, nunca evaluación final ni diagnóstico.

## Contrato

Experimento `first-tomato-technical-preliminary`, semilla 20261024, MobileNetV2 con pesos aleatorios (`weights=None`), CPU, máximo 720 imágenes, tres épocas y lote de 16. Las 18 clases `(source_id, original_label)` y hashes esperados de los manifiestos B3B están en `first_experiment_config`; las 15 categorías canónicas no fusionan clases. Sin descarga de pesos. El modelo incluye el preprocesamiento MobileNetV2; el cargador entrega RGB 224×224 en rango 0–255 por lotes. La compilación prevista usa Adam y entropía cruzada categórica dispersa. Los bloques preparados no ejecutan `fit`.

## Selección propuesta

Leer los manifiestos B3B congelados con `load_inspection_manifest_records`, verificar sus hashes, aplicar decisiones humanas validadas y `prepare_grouped_records` sobre el inventario completo. Identificar y excluir los grupos que contengan cualquier imagen reservada o en cuarentena; una exclusión de un miembro excluye todo su grupo. Requiere una política aprobada que identifique y aísle futuros datos de prueba antes de seleccionar. Barajar grupos elegibles ordenados con la semilla y seleccionar grupos completos que quepan en 720; omitir grupos que excedan el espacio restante, sin partirlos. `choose_whole_groups` es solo el mecanismo de empaquetado, no aplica esas comprobaciones ni emite una selección real. Registrar soporte por clase y fuente, grupos omitidos y cualquier clase ausente; el método no garantiza equilibrio. No se generan particiones.

La selección y el entrenamiento permanecen bloqueados porque aún no existe una política aprobada de aislamiento de la prueba futura. Los candidatos aHash/pHash pendientes no se consideran duplicados confirmados; la falta de metadatos de planta, sesión y parcela impide afirmar independencia. Debe conservarse procedencia y riesgos en cualquier registro posterior. No se copian ni modifican originales.

## Separación y requisitos para habilitar B

A. Construcción e inferencia sintética para comprobar interfaces: permitidas sin ajuste ni diagnóstico público.

B. Entrenamiento preliminar real: bloqueado incondicionalmente por `run_preliminary_training`; `training_authorized=True` no lo desbloquea. Antes de modificar ese punto se requiere: política escrita y aprobada de aislamiento de futuros datos de prueba y reservas; exclusiones y cuarentenas identificadas por grupo; manifiestos y catálogo verificados; revisión de grupos y riesgos aHash/pHash; selección y soporte auditables; aprobación explícita, fechada y acotada de una ejecución preliminar por responsable competente; revisión del código que implemente ejecución CPU secuencial, límites y registro. El registro deberá guardar configuración, hashes, versiones, selección, riesgos y métricas realmente obtenidas, marcadas exploratorias, sin evaluar con datos finales. La autorización debe especificar destino de artefactos separado de los originales. `exploratory_metadata` prepara metadatos y deja las métricas vacías; todavía no hay registro de ejecución ni bucle de entrenamiento habilitado.

C. Entrenamiento oficial y evaluación final: siguen bloqueados independientemente mediante `train_experiment` y requieren sus propias autorizaciones y protocolos. No se usan resultados preliminares como evaluación final.
