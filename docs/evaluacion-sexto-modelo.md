# Evaluación rigurosa — sexto modelo

**Estado:** `EXPERIMENTAL_NO_VALIDADO`.
**Fecha de revisión:** 2026-10-26.
**Alcance:** auditoría de artefactos y de resultados ya registrados. No se ejecutó entrenamiento ni inferencia sobre la reserva de 74 fotografías o sobre el test original.

## Resultado ejecutivo

El resultado confirmado es **74/97 = 76.29 %** de exactitud en la validación interna congelada, con macro-F1 **0.7371**, exactitud balanceada **0.7444** y pérdida no ponderada **0.621943**. Es una mejora interna frente al quinto experimento (+3.09 puntos de exactitud, +0.0220 macro-F1), pero no acredita generalización a campo ni una evaluación independiente.

La validación es pequeña, fue usada para seleccionar el checkpoint de menor pérdida y no dispone de metadatos de planta, sesión o parcela. Por ello no debe presentarse como prueba independiente ni como rendimiento sobre fotografías reales.

## 1. Integridad e identidad

| Comprobación | Resultado |
| --- | --- |
| Artefacto | `model_artifacts/academico_sexto_20261027T015740001066Z/model.keras` |
| Clasificación | `EXPERIMENTAL_NO_VALIDADO` |
| SHA-256 calculado | `dd60d7c18fb57255b3a2428dc18d4d52a57ab5a2d397f07a9a9531a6de6afa65` |
| Checkpoint seleccionado | `checkpoints/epoch_0006/model.keras`, misma huella |
| Motivo de selección | mínima pérdida de validación entre 8 épocas; época 6 |
| Estructura Keras | archivo ZIP legible con `metadata.json`, `config.json`, `model.weights.h5` |
| Salidas/etiquetas | 18, en el orden índice 0–17 preservado en `metadata.json` |
| Partición registrada | 1,182 entrenamiento y 97 validación; 97 predicciones registradas |

El metadato registra MobileNetV2 con ajuste fino únicamente de `block_16_expand`, `block_16_depthwise`, `block_16_project` y `Conv_1`; BatchNorm quedó congelado. La lista de clases y la identidad de validación coinciden con el quinto experimento según el registro de recuperación.

## 2. Métricas internas por categoría original

Las categorías se mantienen separadas por fuente; no se fusionaron equivalencias científicas pendientes.

| Fuente | Etiqueta | n | Precisión | Recall | F1 |
| --- | --- | ---: | ---: | ---: | ---: |
| PlantVillage | Tomato_Bacterial_spot | 6 | .714 | .833 | .769 |
| PlantVillage | Tomato_Early_blight | 6 | 1.000 | .833 | .909 |
| PlantVillage | Tomato_Late_blight | 6 | .857 | 1.000 | .923 |
| PlantVillage | Tomato_Leaf_Mold | 5 | .625 | 1.000 | .769 |
| PlantVillage | Tomato_Septoria_leaf_spot | 6 | 1.000 | .333 | .500 |
| PlantVillage | Tomato_Spider_mites_Two_spotted_spider_mite | 6 | .857 | 1.000 | .923 |
| PlantVillage | Tomato__Target_Spot | 6 | 1.000 | .833 | .909 |
| PlantVillage | Tomato__Tomato_YellowLeaf__Curl_Virus | 6 | 1.000 | 1.000 | 1.000 |
| PlantVillage | Tomato__Tomato_mosaic_virus | 6 | 1.000 | .833 | .909 |
| PlantVillage | Tomato_healthy | 5 | .833 | 1.000 | .909 |
| Tomato-Village | Early_blight | 5 | .600 | .600 | .600 |
| Tomato-Village | Healthy | 3 | .500 | .333 | .400 |
| Tomato-Village | Late_blight | 5 | .800 | .800 | .800 |
| Tomato-Village | Leaf Miner | 6 | .571 | .667 | .615 |
| Tomato-Village | Magnesium Deficiency | 6 | .750 | .500 | .600 |
| Tomato-Village | Nitrogen Deficiency | 6 | .714 | .833 | .769 |
| Tomato-Village | Pottassium Deficiency | 2 | .500 | .500 | .500 |
| Tomato-Village | Spotted Wilt Virus | 6 | .429 | .500 | .462 |

Desglose de exactitud por fuente: PlantVillage **50/58 = 86.2 %**; Tomato-Village **24/39 = 61.5 %**. Esta diferencia describe la muestra interna; no es una comparación causal ni evidencia de que una fuente sea más difícil en general.

## 3. Errores de la validación interna

Los metadatos retienen `image_id`, clase real y clase predicha, pero **no retienen el vector softmax ni la probabilidad máxima**. No es posible calcular o reconstruir una confianza estimada sin volver a inferir; hacerlo sería una inferencia nueva y no se realizó. La columna de confianza queda explícitamente como “no disponible”.

| # | Imagen (sufijo) | Real → predicha | Confianza |
| ---: | --- | --- | --- |
| 1 | `GCREC_Bact.Sp 3713.JPG` | PV Bacterial spot → PV Late blight | no disponible |
| 2 | `RS_Erly.B 7449.JPG` | PV Early blight → PV Leaf Mold | no disponible |
| 3 | `JR_Sept.L.S 8427.JPG` | PV Septoria → PV Leaf Mold | no disponible |
| 4 | `Matt.S_CG 6576.JPG` | PV Septoria → PV Leaf Mold | no disponible |
| 5 | `Matt.S_CG 0923.JPG` | PV Septoria → PV Bacterial spot | no disponible |
| 6 | `Matt.S_CG 2464.JPG` | PV Septoria → PV Bacterial spot | no disponible |
| 7 | `Com.G_TgS_FL 1032.JPG` | PV Target Spot → PV healthy | no disponible |
| 8 | `PSU_CG 2208.JPG` | PV mosaic virus → PV spider mites | no disponible |
| 9 | `IMG20220323103125_5.jpg` | TV Early blight → TV Spotted Wilt Virus | no disponible |
| 10 | `IMG20220323101005.jpg` | TV Healthy → TV Leaf Miner | no disponible |
| 11 | `IMG20220324112350.jpg` | TV Healthy → TV Leaf Miner | no disponible |
| 12 | `IMG20220323101649.jpg` | TV Leaf Miner → TV Early blight | no disponible |
| 13 | `IMG20220325141824.jpg` | TV Leaf Miner → TV Healthy | no disponible |
| 14 | `IMG20220324111249_3.jpg` | TV Magnesium deficiency → TV Nitrogen deficiency | no disponible |
| 15 | `IMG20220324115028_6.jpg` | TV Magnesium deficiency → TV Nitrogen deficiency | no disponible |
| 16 | `IMG20220325110427_3.jpg` | TV Magnesium deficiency → TV Pottassium deficiency | no disponible |
| 17 | `IMG20220324105728_3.jpg` | TV Nitrogen deficiency → TV Late blight | no disponible |
| 18 | `IMG20220324115014_2.jpg` | TV Pottassium deficiency → TV Spotted Wilt Virus | no disponible |
| 19 | `IMG20220323101958.jpg` | TV Spotted Wilt Virus → TV Early blight | no disponible |
| 20 | `IMG20220323105431.jpg` | TV Spotted Wilt Virus → TV Leaf Miner | no disponible |
| 21 | `IMG20220324110957.jpg` | TV Spotted Wilt Virus → TV Magnesium deficiency | no disponible |
| 22 | `IMG20220323100545_4.jpg` | TV Early blight → TV Spotted Wilt Virus | no disponible |
| 23 | `IMG20220324104734_4.jpg` | TV Late blight → TV Spotted Wilt Virus | no disponible |

Las confusiones repetidas son: Septoria→Bacterial spot (2), Septoria→Leaf Mold (2), Healthy→Leaf Miner (2), Early blight→Spotted Wilt Virus (2) y Magnesium→Nitrogen deficiency (2). Los fallos se concentran en Tomato-Village (15/23), particularmente en Healthy, Magnesium/Pottassium deficiency y Spotted Wilt Virus. No hubo error directo entre las tres parejas nominalmente equivalentes entre fuentes (Early blight, Late blight, Healthy), pero eso **no valida** tales equivalencias: siguen siendo clases distintas y pendientes de dictamen científico.

## 4. Incertidumbre

Para la exactitud, el intervalo binomial Wilson 95 % condicional a 97 observaciones IID es **66.9 %–83.6 %**. Por fuente, los mismos intervalos condicionales son PlantVillage **75.1 %–92.8 %** (50/58) y Tomato-Village **45.9 %–75.1 %** (24/39).

Macro-F1 y exactitud balanceada son estadísticas multiclase; un intervalo bootstrap estratificado por `group_id` sería apropiado únicamente después de disponer de grupos independientes y suficientes por clase. No se informa un IC numérico engañoso: los 97 registros son muestras de imagen, no unidades de planta/sesión confirmadas, y además la misma validación sirvió para elegir época/checkpoint. Por tanto, incluso el Wilson es descriptivo bajo una suposición IID no demostrada y probablemente optimista si existen fotografías correlacionadas.

## 5. Separación, duplicados y riesgos de fuga

La implementación comprueba que ningún `component_id` conocido cruza entrenamiento y validación. La selección reducida que originó la reserva contiene componentes unitarios y excluyó los 10 componentes ambiguos (32 fotografías) identificados entonces. Para la ampliación del quinto/sexto se excluyeron duplicados SHA-256, extremos de candidatos aHash, relaciones humanas propuestas, rutas `test` y los 559 registros protegidos; también se valida que sus componentes no entren a la validación congelada.

Eso es una barrera técnica útil, no una prueba de independencia. Los inventarios documentan 14 grupos de duplicados exactos internos de PlantVillage (28 fotografías), ninguno en Tomato-Village, y 0 grupos exactos entre fuentes; también quedan 11,617 candidatos aHash en PlantVillage, 10,519 en Tomato-Village y 2,495 entre fuentes. Los nombres, hashes distintos y carpetas `train/val/test` no identifican plantas, sesiones, ráfagas ni parcelas. Fotografías distintas pueden seguir siendo del mismo espécimen o sesión.

PlantVillage se describe como captura controlada/de laboratorio; Tomato-Village aporta fotografías con procedencia y condiciones distintas, incluidas plagas y deficiencias. Esa diferencia de dominio, junto a la ausencia de metadatos de captura y de definición científica común para Early/Late blight y Healthy, impide trasladar este resultado a fotos de campo.

## 6. Reserva de 74 y test original: inventario y elegibilidad

No se leyó ni se evaluó contenido visual, y no se ejecutó inferencia sobre estos conjuntos.

La reserva provisional contiene 74 fotografías: 39 PlantVillage y 35 Tomato-Village, 74 componentes unitarios conocidos, estado `NO_AUTORIZADO`, semilla `20261024` y versión `candidatos-503-90-v1`. Sus soportes incluyen solo 1 imagen de PV Late blight, 1 de TV Early blight, 1 de TV Late blight y 3 de TV Pottassium deficiency. No tiene tamaño ni independencia demostrada para evaluación final.

El inventario identifica 461 registros en rutas publicadas `test`, excluidos de la ampliación. El informe de protección B3C documenta 6,530 pares candidatos que cruzan prueba/no-prueba y 5,174 fotografías únicas implicadas; no se han resuelto como duplicados ni se han cerrado los grupos de planta/sesión. Por tanto, **no existe actualmente un conjunto independiente apto para una evaluación final única**. La reserva de 74 y el test original permanecen protegidos y no elegibles.

## 7. Protocolo para una evaluación final futura

1. Congelar antes de recolectar: 18 etiquetas originales, criterios de inclusión/exclusión, métricas primarias, política de abstención, procedimiento de anotación ciega y análisis por clase/fuente/sitio.
2. Capturar fotos externas nuevas de productores, parcelas, fechas, dispositivos y condiciones de luz no representados en entrenamiento. Registrar ID de planta, parcela, sesión, fecha, dispositivo y fotógrafo; un mismo espécimen o ráfaga recibe un único `group_id`.
3. Muestrear consecutivamente por visita o mediante lista de plantas predefinida; no seleccionar por “nitidez”, severidad obvia, predicción conocida ni resultado favorable. Conservar y explicar exclusiones técnicas predefinidas.
4. Etiquetar con un protocolo fitopatológico y, cuando sea posible, doble anotación ciega/adjudicación experta. Mantener “indeterminado/no evaluable” como resultado permitido, no forzar una de las 18 clases.
5. Deduplicar por hash y revisar ráfagas/casi duplicados; asignar grupos completos al conjunto externo. Mantener el conjunto inaccesible hasta congelar el séptimo modelo, umbrales y calibración.
6. Dimensionar por clase según precisión objetivo y reportar IC agrupados por planta/sesión/sitio. Si una clase no alcanza suficientes grupos, declararla sin estimación concluyente.

## 8. Recomendación concreta para el séptimo entrenamiento

No entrenar hasta cerrar un manifiesto nuevo agrupado y la política anterior. Para el séptimo diseño: conservar intacta la validación interna de 97 y las reservas; incorporar únicamente fotos adicionales con procedencia, etiqueta y grupos revisados; sobrerrepresentar en **entrenamiento solamente** las debilidades observadas (TV Healthy, Pottassium deficiency, Spotted Wilt Virus, Magnesium deficiency y PV Septoria); auditar visualmente confusiones Septoria↔Leaf Mold/Bacterial spot, deficiencias Mg↔N↔K y Healthy↔Leaf Miner. No fusionar clases homónimas entre fuentes sin la evidencia científica pendiente. Comparar candidatos con validación agrupada y congelar arquitectura, augmentations, calibración y umbral antes de la única evaluación externa.

La evidencia aún faltante para afirmar generalización a fotografías reales es: fotos externas nuevas con unidad independiente conocida, anotación experta trazable, cobertura de clases suficiente, revisión de duplicados/ráfagas y una evaluación final ciega sobre un conjunto bloqueado.
