# B3C — Protección del conjunto de prueba

**Estado: NO_AUTORIZADO.** Análisis en memoria de manifiestos y candidatos existentes; no recalcula hashes/similitudes, no modifica fotos, no escribe particiones y no habilita entrenamiento.

## 1. Reproducción

La simulación exploratoria 70/15/15 con semilla `20261024` reconstruye **6,530** candidatos que cruzan prueba/no-prueba, igual que la auditoría B3C-5. Son pares candidatos, no imágenes únicas ni duplicados confirmados.
Los extremos de esos pares comprenden **5,174 fotografías únicas**. Por fuente: `plantvillage-emmarex-plantdisease`=2,966, `tomato-village-mamta-joshi-gehlot-github`=2,208.

## 2. Cola humana prioritaria

La cola contiene 25 pares y ordena, de forma determinista: menor distancia aHash, etiquetas originales contradictorias, más conexiones, cruce entre fuentes y menor soporte de etiqueta. No asigna decisiones humanas.

| # | distancia | etiquetas contradictorias | conexiones | fuentes | candidato |
| ---: | ---: | --- | ---: | --- | --- |
| 1 | 0 | sí | 40 | misma | `tomato-village-mamta-joshi-gehlot-github:train/Early_blight/IMG20220323183200.jpg || tomato-village-mamta-joshi-gehlot-github:train/Nitrogen Deficiency/IMG20220324105807_6.jpg` |
| 2 | 0 | sí | 40 | misma | `tomato-village-mamta-joshi-gehlot-github:train/Early_blight/IMG20220323183200.jpg || tomato-village-mamta-joshi-gehlot-github:train/Late_blight/IMG20220324105427.jpg` |
| 3 | 0 | sí | 40 | misma | `tomato-village-mamta-joshi-gehlot-github:train/Early_blight/IMG20220323183200.jpg || tomato-village-mamta-joshi-gehlot-github:train/Late_blight/IMG20220324105427_7.jpg` |
| 4 | 0 | sí | 17 | misma | `tomato-village-mamta-joshi-gehlot-github:test/Leaf Miner/IMG20220324175312.jpg || tomato-village-mamta-joshi-gehlot-github:train/Magnesium Deficiency/IMG20220324182709_6.jpg` |
| 5 | 0 | sí | 15 | misma | `tomato-village-mamta-joshi-gehlot-github:test/Magnesium Deficiency/IMG20220325110848.jpg || tomato-village-mamta-joshi-gehlot-github:train/Late_blight/IMG20220324105425_6.jpg` |
| 6 | 0 | sí | 14 | distintas | `plantvillage-emmarex-plantdisease:Tomato__Tomato_YellowLeaf__Curl_Virus/6262e790-cfd9-4e45-bbbc-77db5c2064e7___YLCV_NREC 2328.JPG || tomato-village-mamta-joshi-gehlot-github:test/Magnesium Deficiency/IMG20220325135339_6.jpg` |
| 7 | 0 | sí | 14 | misma | `tomato-village-mamta-joshi-gehlot-github:train/Early_blight/IMG20220323183200_5.jpg || tomato-village-mamta-joshi-gehlot-github:train/Late_blight/IMG20220323125930_1.jpg` |
| 8 | 0 | sí | 14 | misma | `tomato-village-mamta-joshi-gehlot-github:test/Magnesium Deficiency/IMG20220325110848.jpg || tomato-village-mamta-joshi-gehlot-github:train/Late_blight/IMG20220324105425_7.jpg` |
| 9 | 0 | sí | 13 | misma | `tomato-village-mamta-joshi-gehlot-github:train/Leaf Miner/IMG20220324105326.jpg || tomato-village-mamta-joshi-gehlot-github:train/Nitrogen Deficiency/IMG20220324110241_7.jpg` |
| 10 | 0 | sí | 13 | misma | `tomato-village-mamta-joshi-gehlot-github:train/Early_blight/IMG20220323183200_5.jpg || tomato-village-mamta-joshi-gehlot-github:val/Late_blight/IMG20220324105427_5.jpg` |
| 11 | 0 | sí | 13 | misma | `plantvillage-emmarex-plantdisease:Tomato_Bacterial_spot/d150fcab-c23c-4dd3-869f-961d3104d850___GCREC_Bact.Sp 3194.JPG || plantvillage-emmarex-plantdisease:Tomato__Tomato_YellowLeaf__Curl_Virus/93e49a6e-2920-4cf5-bb45-75364a2692d8___YLCV_GCREC 2035.JPG` |
| 12 | 0 | sí | 10 | misma | `tomato-village-mamta-joshi-gehlot-github:train/Healthy/IMG20220325142408.jpg || tomato-village-mamta-joshi-gehlot-github:train/Magnesium Deficiency/IMG20220324182652_7.jpg` |
| 13 | 0 | sí | 10 | misma | `tomato-village-mamta-joshi-gehlot-github:train/Early_blight/IMG20220325114801_1.jpg || tomato-village-mamta-joshi-gehlot-github:val/Leaf Miner/IMG20220324114621.jpg` |
| 14 | 0 | sí | 7 | misma | `tomato-village-mamta-joshi-gehlot-github:train/Leaf Miner/IMG20220325113706.jpg || tomato-village-mamta-joshi-gehlot-github:train/Magnesium Deficiency/IMG20220325105743_1.jpg` |
| 15 | 0 | sí | 6 | misma | `tomato-village-mamta-joshi-gehlot-github:test/Spotted Wilt Virus/IMG20220324180245.jpg || tomato-village-mamta-joshi-gehlot-github:train/Nitrogen Deficiency/IMG20220324105732_5.jpg` |
| 16 | 0 | sí | 6 | misma | `tomato-village-mamta-joshi-gehlot-github:test/Spotted Wilt Virus/IMG20220324121520.jpg || tomato-village-mamta-joshi-gehlot-github:train/Magnesium Deficiency/IMG20220323102552.jpg` |
| 17 | 0 | sí | 6 | misma | `plantvillage-emmarex-plantdisease:Tomato_Spider_mites_Two_spotted_spider_mite/1687e54f-583f-4ecb-9b63-c36ea438baba___Com.G_SpM_FL 9577.JPG || plantvillage-emmarex-plantdisease:Tomato__Target_Spot/722e5aaa-dce9-4962-879d-6f23992e58d0___Com.G_TgS_FL 9769.JPG` |
| 18 | 0 | sí | 4 | misma | `tomato-village-mamta-joshi-gehlot-github:train/Leaf Miner/IMG20220324112720.jpg || tomato-village-mamta-joshi-gehlot-github:train/Nitrogen Deficiency/IMG20220324105732_1.jpg` |
| 19 | 0 | sí | 3 | misma | `plantvillage-emmarex-plantdisease:Tomato_Bacterial_spot/99d88c52-3060-4503-a1e8-6ebaf505107b___GCREC_Bact.Sp 6308.JPG || plantvillage-emmarex-plantdisease:Tomato__Tomato_YellowLeaf__Curl_Virus/45415a6c-ce63-417e-8f3f-28ee9681e336___YLCV_GCREC 5504.JPG` |
| 20 | 0 | no | 58 | misma | `tomato-village-mamta-joshi-gehlot-github:test/Early_blight/IMG20220324180351_6.jpg || tomato-village-mamta-joshi-gehlot-github:train/Early_blight/IMG20220324180351.jpg` |
| 21 | 0 | no | 58 | misma | `tomato-village-mamta-joshi-gehlot-github:test/Early_blight/IMG20220324180351_6.jpg || tomato-village-mamta-joshi-gehlot-github:train/Early_blight/IMG20220324180351_5.jpg` |
| 22 | 0 | no | 56 | misma | `tomato-village-mamta-joshi-gehlot-github:test/Early_blight/IMG20220324175323.jpg || tomato-village-mamta-joshi-gehlot-github:test/Early_blight/IMG20220324175323_6.jpg` |
| 23 | 0 | no | 48 | misma | `tomato-village-mamta-joshi-gehlot-github:test/Early_blight/IMG20220324175323_6.jpg || tomato-village-mamta-joshi-gehlot-github:train/Early_blight/IMG20220324175323_5.jpg` |
| 24 | 0 | no | 48 | misma | `tomato-village-mamta-joshi-gehlot-github:train/Early_blight/IMG20220323183200.jpg || tomato-village-mamta-joshi-gehlot-github:train/Early_blight/IMG20220323183200_5.jpg` |
| 25 | 0 | no | 42 | misma | `tomato-village-mamta-joshi-gehlot-github:train/Early_blight/IMG20220323183200.jpg || tomato-village-mamta-joshi-gehlot-github:train/Early_blight/IMG20220323183200_6.jpg` |

## 3. Alternativas

| Alternativa | Pares cruzados pendientes | Fotos únicas afectadas | Limitación |
| --- | ---: | ---: | --- |
| A. Simulación original | 6,530 | 5,174 | Riesgo sin resolver. |
| B. Revisar 25 pares | 6,530 mientras no existan decisiones humanas | 5,174 | Revisar 25 no resuelve los 6,530 candidatos. |
| C. Cuarentena simulada limitada | 6,311 | 19 registros propuestos | Sólo aparta grupos confirmados completos y no se aplica. |

La alternativa C propuesta elimina 219 pares de la comparación por retirar el extremo de prueba de hasta 25 registros; no es recomendación de exclusión masiva.

## 4. Impacto por clase y fuente

Los pares (con repetición por conexión, no fotos únicas) más afectados por etiqueta original: `Tomato_Bacterial_spot`=2,793, `Leaf Miner`=1,476, `Late_blight`=1,431, `Early_blight`=955, `Magnesium Deficiency`=938, `Tomato_Spider_mites_Two_spotted_spider_mite`=837, `Tomato__Tomato_YellowLeaf__Curl_Virus`=764, `Spotted Wilt Virus`=552, `Tomato_Septoria_leaf_spot`=449, `Healthy`=440.

Cuarentena simulada por `(fuente, etiqueta)`: `plantvillage-emmarex-plantdisease:Tomato__Target_Spot`=1, `plantvillage-emmarex-plantdisease:Tomato__Tomato_YellowLeaf__Curl_Virus`=2, `tomato-village-mamta-joshi-gehlot-github:Early_blight`=3, `tomato-village-mamta-joshi-gehlot-github:Late_blight`=4, `tomato-village-mamta-joshi-gehlot-github:Leaf Miner`=2, `tomato-village-mamta-joshi-gehlot-github:Magnesium Deficiency`=5, `tomato-village-mamta-joshi-gehlot-github:Nitrogen Deficiency`=2.

Advertencias de representación: ninguna con el umbral conservador de 3 registros.

## 5. Riesgo residual y siguiente paso

Quedan candidatos pendientes, no hay identificadores fiables de planta/sesión y aHash no prueba identidad. Generar el HTML B3C-2 sólo con raíces reales declaradas por el operador; no se versionan HTML ni fotos. Revisar y registrar decisiones para la cola, o aprobar una cuarentena documentada, antes de repetir únicamente esta simulación. **No se debe generar una partición real.**
