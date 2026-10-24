# B3B — inspección conjunta de PlantVillage y Tomato-Village

## Integridad y extracción

- PlantVillage ZIP: `data/raw/plantvillage/archive.zip`, 689512690 bytes, SHA-256 `31503970274c82dd26ddb1decb8cf3e7d49bc0420b4281b23abc0201bffce097`.
- CRC de todos los miembros validado antes de la extracción; 41278 archivos y 684461446 bytes sin comprimir.
- El ZIP contiene la raíz `PlantVillage/`, sin rutas absolutas ni `..`. Incluye además una copia anidada `PlantVillage/PlantVillage/`; el manifiesto usa exclusivamente las carpetas de clase directas y registra la copia anidada como artefacto de empaquetado, sin borrarla. Se extrajo exclusivamente bajo `data/raw/plantvillage/`, sin ejecutar miembros ni sobrescribir archivos. El ZIP original se conserva.

## Distribución de tomate

| Fuente | Imágenes tomate | Etiquetas tomate | Archivos inválidos | Grupos exactos internos | Candidatos casi duplicados internos |
| --- | ---: | ---: | ---: | ---: | ---: |
| PlantVillage | 16011 | 10 | 0 | 14 | 11617 |
| Tomato-Village | 4525 | 8 | 0 | 0 | 10519 |

PlantVillage contiene 5 etiquetas originales de otros cultivos, excluidas solo del manifiesto de tomate y conservadas intactas en el origen.

Las búsquedas de casi duplicados se limitan a 50 comparaciones y 5 pares por imagen, y a 100,000 pares por ámbito. El resultado es una cola reproducible de revisión, no un conteo exhaustivo.

## Comparación entre fuentes

- Duplicados exactos entre fuentes: **0** grupos / **0** archivos.
- Candidatos de casi duplicado entre fuentes: **2495**. Son una cola de revisión visual, no evidencia de observación idéntica.
- Las propiedades de imágenes están en `reports/b3b_plantvillage_image_properties.csv` y `reports/b3b_tomato_image_properties.csv`. No se presupone comparabilidad: PlantVillage procede de captura controlada y Tomato-Village incluye su propia estructura `train/test/val` y condiciones no documentadas de forma suficiente.

## Catálogo canónico propuesto (sin fusión)

| Fuente | Etiqueta original | Tipo | ID canónico propuesto | Imágenes | Estado de equivalencia |
| --- | --- | --- | --- | ---: | --- |
| PlantVillage | Tomato_Bacterial_spot | disease | tomato_bacterial_spot | 2127 | unique |
| PlantVillage | Tomato_Early_blight | disease | tomato_early_blight | 1000 | pending_scientific_approval |
| PlantVillage | Tomato_Late_blight | disease | tomato_late_blight | 1909 | pending_scientific_approval |
| PlantVillage | Tomato_Leaf_Mold | disease | tomato_leaf_mold | 952 | unique |
| PlantVillage | Tomato_Septoria_leaf_spot | disease | tomato_septoria_leaf_spot | 1771 | unique |
| PlantVillage | Tomato_Spider_mites_Two_spotted_spider_mite | pest | tomato_two_spotted_spider_mite | 1676 | unique |
| PlantVillage | Tomato__Target_Spot | disease | tomato_target_spot | 1404 | unique |
| PlantVillage | Tomato__Tomato_YellowLeaf__Curl_Virus | disease | tomato_yellow_leaf_curl_virus | 3208 | unique |
| PlantVillage | Tomato__Tomato_mosaic_virus | disease | tomato_mosaic_virus | 373 | unique |
| PlantVillage | Tomato_healthy | healthy_leaf | tomato_healthy | 1591 | pending_scientific_approval |
| Tomato-Village | Early_blight | disease | tomato_early_blight | 496 | pending_scientific_approval |
| Tomato-Village | Healthy | healthy_leaf | tomato_healthy | 216 | pending_scientific_approval |
| Tomato-Village | Late_blight | disease | tomato_late_blight | 904 | pending_scientific_approval |
| Tomato-Village | Leaf Miner | pest | tomato_leaf_miner | 1024 | unique |
| Tomato-Village | Magnesium Deficiency | nutritional_deficiency | tomato_magnesium_deficiency | 936 | unique |
| Tomato-Village | Nitrogen Deficiency | nutritional_deficiency | tomato_nitrogen_deficiency | 360 | unique |
| Tomato-Village | Pottassium Deficiency | nutritional_deficiency | tomato_potassium_deficiency | 72 | unique |
| Tomato-Village | Spotted Wilt Virus | disease | tomato_spotted_wilt_virus | 517 | unique |

Las filas con `pending_scientific_approval` usan una propuesta de ID común únicamente para facilitar la revisión fitopatológica. Las etiquetas originales y `source_id` permanecen obligatorios; no se han fusionado clases ni imágenes.

## Riesgos científicos y siguiente decisión

- Hay desbalance sustancial por clase y por fuente; informar métricas por fuente y por clase, no solo una media combinada.
- Los candidatos perceptuales, los duplicados exactos y posibles variantes de una misma planta/sesión deben quedar en un único grupo antes de crear cualquier partición.
- Ninguna equivalencia propuesta por nombre (incluidos sano, tizón temprano y tizón tardío) debe aprobarse sin revisión científica de definición, criterios visuales y procedencia.
- PlantVillage representa condiciones de captura controladas; no permite por sí solo afirmar generalización a campo. No se entrenó ningún modelo ni se alteraron contratos del backend.
