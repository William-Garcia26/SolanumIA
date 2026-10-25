# Preparación de particiones con datos reales (B3C-4)

Fecha de evaluación: 2026-10-24. Esta es una evaluación exploratoria en memoria; no crea, escribe ni autoriza particiones definitivas.

## Alcance, procedencia y reproducibilidad

Se leyeron solamente los manifiestos B3B locales, sus metadatos ya calculados, el catálogo y los documentos/procedimientos B3C. No se abrió una fotografía, no se recalculó SHA-256/aHash, no se cargaron listados de pares candidatos y no se modificó un dataset.

| Insumo | SHA-256 del manifiesto | Registros |
| --- | --- | ---: |
| `data/manifests/plantvillage_tomato_inspection.json` | `a2decf801ce32319ceb936b1e215e42373d466092ce7ad7310fde88c1342193b` | 16,011 |
| `data/manifests/tomato_village_inspection.json` | `8eb7815a98fcc62c95578e80ef880127abdd6d569254adaa417a918a651d4db9` | 4,525 |
| **Total** |  | **20,536** |

Los 20,536 pares `(source_id, image_path)` son únicos. Se usó semilla `20261024`, los ratios indicados y `simulate_group_split`; cada ejecución se repitió con los mismos argumentos y devolvió exactamente el mismo resultado. `validate_split_assignments` confirmó que ningún `group_id` ni identificador de registro cruza conjuntos.

Las simulaciones principales preservan las 18 etiquetas originales por fuente: su clave de estratificación es `(source_id, original_label)`. Por ello no dependen de equivalencias científicas pendientes. Se ejecutó además el catálogo propuesto de 15 categorías sólo como control **provisional**; sus asignaciones por etiqueta original y sus totales fueron iguales, pero sus tres categorías compartidas no deben usarse para afirmar comparabilidad entre fuentes.

## Conteos reales y grupos indivisibles

Abreviaturas: PV = `plantvillage-emmarex-plantdisease`; TV = `tomato-village-mamta-joshi-gehlot-github`. La columna «grupos» ya descuenta el efecto de duplicados exactos internos.

| Fuente | Etiqueta original | Imágenes | Grupos |
| --- | --- | ---: | ---: |
| PV | Tomato_Bacterial_spot | 2,127 | 2,127 |
| PV | Tomato_Early_blight | 1,000 | 1,000 |
| PV | Tomato_Late_blight | 1,909 | 1,901 |
| PV | Tomato_Leaf_Mold | 952 | 952 |
| PV | Tomato_Septoria_leaf_spot | 1,771 | 1,771 |
| PV | Tomato_Spider_mites_Two_spotted_spider_mite | 1,676 | 1,676 |
| PV | Tomato__Target_Spot | 1,404 | 1,404 |
| PV | Tomato__Tomato_YellowLeaf__Curl_Virus | 3,208 | 3,208 |
| PV | Tomato__Tomato_mosaic_virus | 373 | 373 |
| PV | Tomato_healthy | 1,591 | 1,585 |
| TV | Early_blight | 496 | 496 |
| TV | Healthy | 216 | 216 |
| TV | Late_blight | 904 | 904 |
| TV | Leaf Miner | 1,024 | 1,024 |
| TV | Magnesium Deficiency | 936 | 936 |
| TV | Nitrogen Deficiency | 360 | 360 |
| TV | Pottassium Deficiency | 72 | 72 |
| TV | Spotted Wilt Virus | 517 | 517 |

Hay 20,522 grupos confirmados: 14 grupos SHA-256 de dos imágenes, todos internos a PlantVillage; ocho pertenecen a `Tomato_Late_blight` y seis a `Tomato_healthy`. No hubo grupos SHA-256 entre fuentes. No se detectó ningún grupo con etiquetas originales ni con categorías canónicas propuestas contradictorias. No hay relaciones humanas confirmadas incorporadas: las 48 decisiones pendientes no se consideraron evidencia de agrupación.

Ninguna clase tiene menos de tres grupos, de modo que la advertencia mecánica de cobertura en tres conjuntos no se activa. `Pottassium Deficiency` (72 grupos), `Healthy` de TV (216) y `Nitrogen Deficiency` (360) son las representaciones más pequeñas y merecen atención: en especial, 80/10/10 deja sólo siete ejemplos de potasio en validación y prueba.

## Simulaciones de viabilidad

Los resultados siguientes son asignaciones efímeras, no manifiestos. Cada celda es `entrenamiento / validación / prueba` y conserva la etiqueta original.

| Fuente / etiqueta | 70 / 15 / 15 | 80 / 10 / 10 |
| --- | ---: | ---: |
| PV Bacterial_spot | 1489 / 319 / 319 | 1701 / 213 / 213 |
| PV Early_blight | 700 / 150 / 150 | 800 / 100 / 100 |
| PV Late_blight | 1336 / 286 / 287 | 1527 / 191 / 191 |
| PV Leaf_Mold | 666 / 143 / 143 | 762 / 95 / 95 |
| PV Septoria_leaf_spot | 1240 / 266 / 265 | 1417 / 177 / 177 |
| PV Spider_mites | 1173 / 252 / 251 | 1341 / 168 / 167 |
| PV Target_Spot | 983 / 210 / 211 | 1123 / 140 / 141 |
| PV YellowLeaf_Curl_Virus | 2246 / 481 / 481 | 2566 / 321 / 321 |
| PV mosaic_virus | 261 / 56 / 56 | 299 / 37 / 37 |
| PV healthy | 1114 / 238 / 239 | 1273 / 159 / 159 |
| TV Early_blight | 347 / 74 / 75 | 397 / 49 / 50 |
| TV Healthy | 151 / 33 / 32 | 173 / 21 / 22 |
| TV Late_blight | 633 / 135 / 136 | 723 / 91 / 90 |
| TV Leaf Miner | 717 / 153 / 154 | 819 / 102 / 103 |
| TV Magnesium Deficiency | 655 / 141 / 140 | 749 / 94 / 93 |
| TV Nitrogen Deficiency | 252 / 54 / 54 | 288 / 36 / 36 |
| TV Pottassium Deficiency | 50 / 11 / 11 | 58 / 7 / 7 |
| TV Spotted Wilt Virus | 362 / 78 / 77 | 413 / 52 / 52 |
| **Total** | **14,375 / 3,080 / 3,081** | **16,429 / 2,053 / 2,054** |

Por fuente, 70/15/15 entrega PV `11,208 / 2,401 / 2,402` y TV `3,167 / 679 / 679`; 80/10/10 entrega PV `12,809 / 1,601 / 1,601` y TV `3,620 / 452 / 453`. Las desviaciones de una imagen obedecen a redondeo y a los 14 grupos indivisibles. No hubo solapamiento conocido ni conflictos multietiqueta en ninguno de los dos escenarios.

La implementación de la simulación necesitó una corrección técnica: el criterio anterior comparaba el error absoluto posterior y podía favorecer indefinidamente un conjunto pequeño ya cercano a su meta frente a entrenamiento vacío. Ahora compara el cambio de desviación cuadrática normalizada para cada asignación, incluyendo tamaño total; una prueba de 100 grupos verifica exactamente 70/15/15. El cambio no añade decisiones científicas ni habilita una partición final.

## Etiquetas canónicas: alcance provisional

El catálogo conserva las 18 etiquetas originales y propone 15 IDs. Sólo `tomato_early_blight`, `tomato_late_blight` y `tomato_healthy` cubrirían dos fuentes; las seis etiquetas originales correspondientes siguen pendientes de validación fitopatológica y de protocolo de anotación. En consecuencia:

- Los conteos, grupos, integridad, solapamiento y simulaciones de la tabla son válidos sin aprobar equivalencias, porque se estratificaron por etiqueta original y fuente.
- Cualquier métrica agregada entre fuentes, fusión de esas seis etiquetas o experimento de transferencia para Early Blight, Late Blight o Healthy sería provisional hasta que se aprueben las tres equivalencias.
- Las otras 12 categorías canónicas sólo cuentan con una fuente. No sustentan por sí mismas una comparación entre fuentes.

## Riesgo de fuga y limitaciones

| Riesgo | Evidencia disponible | Implicación |
| --- | --- | --- |
| Duplicados exactos confirmados | 14 grupos / 28 imágenes de PV; cero entre fuentes | Están contenidos en un único grupo y no cruzan las simulaciones, pero no prueban independencia observacional. |
| Relaciones humanas confirmadas | Ninguna; 48 decisiones del visor siguen pendientes | No se fusionaron. Si se validan relaciones positivas, deberán reagruparse y repetirse las simulaciones. |
| Casi duplicados sin revisar | 11,617 PV internos, 10,519 TV internos, 2,495 entre fuentes (24,631 en total) | No son duplicados confirmados y no se fusionaron automáticamente; siguen siendo posible fuga, con prioridad para los que cruzan fuentes o carpetas públicas TV. |
| Metadatos de adquisición | No hay planta, parcela, sesión ni ráfaga fiables | Una división por archivo no garantiza independencia de planta/sesión. |
| Dependencia de conjuntos publicados | TV mantiene `train/test/val` en su ruta, sin prueba de independencia | No usar esos nombres como evidencia de separación científica. |
| Generalización entre fuentes/campo | PV es de captura controlada; no se confirmó independencia entre datasets | Una prueba interna agrupada no demuestra transferencia entre fuentes ni desempeño en campo. |

Por tanto, «cero solapamiento de grupos conocidos» no significa riesgo cero: sólo cubre SHA-256 y ninguna relación humana aceptada. Tampoco se ha revisado la posible dependencia de las colecciones publicadas.

## Recomendación antes de autorizar una partición

La viabilidad mecánica es buena para ambas proporciones: todas las 18 clases originales tienen representación en los tres conjuntos, no hay conflicto de etiqueta confirmado y los duplicados SHA-256 pueden permanecer indivisibles. Para una evaluación con más soporte minoritario, 70/15/15 es preferible a 80/10/10: conserva 11 ejemplos de `Pottassium Deficiency` en validación y prueba frente a 7.

No se recomienda autorizar todavía una partición definitiva. Antes se requiere: (1) decidir y documentar una estrategia de etiquetas originales o aprobar científicamente las tres equivalencias; (2) validar las decisiones B3C-2 y revisar de forma priorizada la cola de candidatos, especialmente los 2,495 entre fuentes y los que cruzan carpetas TV; (3) decidir el tratamiento de dependencia sin metadatos de planta/sesión; (4) aprobar ratio, semilla, exclusiones y criterios de riesgo residual; y (5) repetir esta comprobación con las relaciones aceptadas, antes de un flujo separado que pueda escribir un manifiesto final.

## Ejecución verificable

El análisis reproducible está en `ml/scripts/evaluate_dataset_readiness_b3c.py` y sólo imprime JSON a salida estándar. Se ejecutó con:

```powershell
Set-Location ml
$env:PYTHONPATH = 'src'
.\.venv\Scripts\python.exe scripts\evaluate_dataset_readiness_b3c.py
```

No se produjo CSV, JSON ni directorio de partición.
