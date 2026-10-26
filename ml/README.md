# Paquete de Machine Learning

Este paquete separa la investigación reproducible de la API. Sus módulos no descargan datasets, no cargan pesos desde internet y no entrenan por efecto de importación.

## Inspección técnica de candidatos

`inspect_candidate_manifest` en `solanumia_ml.image_batches` recibe el CSV en bytes y las raíces locales por fuente. Conserva el SHA-256 del CSV, la versión, los identificadores, etiquetas y componentes; valida rutas y asigna los índices originales. `inspect_candidate_batches` decodifica JPEG/PNG de una sola partición en lotes RGB de 224 × 224, con sus registros de trazabilidad. Sus píxeles permanecen en 0–255: la capa interna de MobileNetV2 aplica `preprocess_input` una sola vez. Es una inspección técnica, no una autorización ni una demostración de independencia.

Una futura entrada de entrenamiento deberá verificar una selección aprobada contra los inventarios, las seis puertas B3C y las decisiones de grupos, reservas y cuarentenas, y vincular esa evidencia y el SHA-256 a la ejecución antes de consumir lotes de desarrollo. Este adaptador no realiza esa autorización; `train_real_selection` y `prepare_image_batches` siguen bloqueados para cualquier entrada, incluidos manifiestos `NO_AUTORIZADO`. La evaluación provisional debe permanecer separada.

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
