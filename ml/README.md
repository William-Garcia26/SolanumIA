# Paquete de Machine Learning

## Alcance del entrenamiento académico

Por decisión expresa del responsable, `EXPERIMENTO_ACADEMICO` permite una ejecución local preliminar de la selección fija 485/74 tras sus comprobaciones técnicas, sin exigir las seis puertas B3C de un modelo validado. Esta es una aprobación interna de alcance, no una conclusión sobre derechos de terceros. La revisión de derechos no ha acreditado permiso externo para las copias locales, pero tampoco ha identificado una prohibición expresa de todo uso local; antes de decidir usar cada fuente deben verificarse su licencia, versión, cadena de derechos y condiciones aplicables. Una restricción expresa, licencia incompatible, respuesta negativa o condición no cumplible bloquea o excluye la fuente. La ausencia de evidencia individual no concede por sí sola derechos de uso ni de distribución.

`NO_AUTORIZADO` sigue indicando que las fotografías no están aprobadas para un modelo validado. Solo desarrollo se usa para aprender; evaluación y test quedan fuera. Los artefactos se guardan en `model_artifacts/` como `EXPERIMENTAL_NO_VALIDADO`, sin habilitar API, diagnóstico ni afirmaciones de validez científica. Esta modalidad no autoriza redistribuir fotografías o datasets, ni publicar o distribuir modelos, pesos o resultados: esos actos requieren derechos y condiciones verificadas por separado. `MODELO_VALIDADO` conserva sus seis puertas B3C y aprobaciones; B3C tampoco concede derechos sobre datos ni permiso de distribución. `train_real_selection` sigue bloqueado.

Desde `ml`, con el entorno existente: `$env:PYTHONPATH='src'; .\.venv\Scripts\python.exe scripts/train_academic_experiment.py`. El script verifica la huella fija de la selección, inventarios, componentes, exclusiones y bytes, y no sobrescribe ejecuciones anteriores.

La telemetría está desactivada por defecto: así el entrenamiento no realiza consultas HTTP ni requiere el visualizador privado. Para la experiencia local V5.5 se activa con `--live`; para otro receptor compatible se usa `--telemetry-endpoint URL`. Ambos publican el mismo evento agregado V5.5, incluidas las activaciones muestreadas, sin rutas, píxeles ni pesos.

Este paquete separa la investigación reproducible de la API. Sus módulos no descargan datasets, no cargan pesos desde internet y no entrenan por efecto de importación.

## Inspección técnica de candidatos

`inspect_candidate_manifest` en `solanumia_ml.image_batches` recibe el CSV en bytes y las raíces locales por fuente. Conserva el SHA-256 del CSV, la versión, los identificadores, etiquetas y componentes; valida rutas y asigna los índices originales. `inspect_candidate_batches` decodifica JPEG/PNG de una sola partición en lotes RGB de 224 × 224, con sus registros de trazabilidad. Sus píxeles permanecen en 0–255: la capa interna de MobileNetV2 aplica `preprocess_input` una sola vez. Es una inspección técnica, no una autorización ni una demostración de independencia.

Una entrada para modelo validado deberá verificar una selección aprobada contra los inventarios, las seis puertas B3C y las decisiones de grupos, reservas y cuarentenas. `train_real_selection` y `prepare_image_batches` siguen bloqueados; la modalidad académica separada se describe arriba. La evaluación provisional debe permanecer separada.

## Inspección B3A

`solanumia_ml.datasets` declara las fuentes previstas, incluida su URL original de Kaggle. `solanumia_ml.manifests.inspect_dataset(root, source)` hace una inspección de solo lectura de una copia local ya autorizada:

- descubre las carpetas y conserva la ruta de etiqueta original, sin renombrarla;
- retiene únicamente rutas cuya etiqueta identifica tomate/tomate y registra las etiquetas de otros cultivos excluidas;
- valida cada archivo con extensión de imagen, informa los que no decodifican, y registra formato, tamaño y modo;
- calcula SHA-256 para detectar duplicados exactos (también al combinar registros de fuentes) y un *average hash* para preparar la revisión de posibles casi duplicados;
- conserva `source_id`, nombre y URL de fuente por registro.

`write_inspection_manifest` produce JSON estable: no añade fecha, rutas absolutas ni datos derivados del orden del sistema de archivos. Los manifiestos se escriben en `data/manifests/`; las imágenes permanecen fuera de Git.

`solanumia_ml.labels` permite registrar, después de la revisión científica, el mapeo `(source_id, original_label) → canonical_label`. Un identificador canónico puede estar presente en varias fuentes, sin sustituir las etiquetas ni la procedencia originales. No hay mapeos ni catálogo definitivo incluidos en B3A.

Las particiones y el entrenamiento siguen explícitamente pendientes: deben partir del manifiesto inspeccionado y del protocolo de [inspección de datasets](../docs/dataset-inspection-protocol.md).

## Ejecución B3B

`ml/scripts/inspect_b3b.py` aplica la inspección a una copia local de la variante multiclase de Tomato-Village. Esta fuente se declara como exclusivamente de tomate y su etiqueta es la carpeta hoja; las carpetas publicadas `train`, `test` y `val` se conservan en `image_path`, pero no se aceptan como prueba de independencia para una partición futura.

El script escribe el manifiesto determinista, catálogo propuesto, propiedades de imagen, duplicados y resumen de casi duplicados. La lista completa de candidatos se mantiene fuera de Git; los informes rastreables contienen su conteo, agregación y una muestra de pares que cruzan las particiones publicadas.
