# Auditoría operativa de autorización B3C-5

**Estado global: NO_AUTORIZADO.** Este informe usa los manifiestos, CSV e informes ya existentes; no abre fotografías, no recalcula hashes/aHash, no crea una partición ni entrena un modelo.

## Evidencia automática reutilizada

- 20,536 registros y 20,536 claves `(source_id, image_path)` únicas; identidades incompletas: 0.
- 14 grupos exactos SHA-256; la simulación efímera 70/15/15 conserva 20,536 asignaciones en memoria.
- 24,631 candidatos aHash existentes; 6,530 conectan prueba con otro conjunto en esa simulación. Son candidatos, no duplicados confirmados.
- Cobertura de las 18 claves originales en la simulación: True. Directorios de particiones finales encontrados: [].

## Seis puertas B3C-5

| Puerta | Resultado | Evidencia disponible | Motivo / acción pendiente | Aprobación humana |
| --- | --- | --- | --- | --- |
| 1. Alcance y trazabilidad | PARCIAL | Manifiestos B3B, catálogo y semilla/ratio de B3C-4 disponibles; no hay acta final de exclusiones o cuarentenas. | Falta congelar y aprobar la lista final de exclusiones o cuarentenas. Crear y aprobar el acta con versiones, semilla, ratio y lista final. | Sí |
| 2. Grupos confirmados | PARCIAL | 14 grupos SHA-256 y simulación sin cruce de grupos; no hay exportación humana validada. | Los duplicados exactos están controlados, pero faltan decisiones humanas validadas. Validar exportaciones B3C-2 y reagrupar sólo decisiones positivas. | Sí |
| 3. Protección de prueba frente a candidatos | NO_CUMPLIDA | 24631 candidatos disponibles; 6530 cruzan prueba en la simulación efímera; sin decisiones/cuarentenas validadas. | La cola crítica aún no ha sido revisada ni puesta en cuarentena. Revisar la cola prioritaria o documentar cuarentena mínima y repetir sólo la simulación. | Sí |
| 4. Etiquetas | NO_CUMPLIDA | Ruta original disponible con 18 claves; ruta canónica con 15 IDs y 6 filas pendientes. | No existe acta de estrategia; las equivalencias siguen pendientes científicamente. Aprobar la ruta original o aportar dictámenes para Early Blight, Late Blight y Healthy. | Sí |
| 5. Integridad estadística | PARCIAL | 20536 identidades únicas, 0 incompletas, mínimo 72 grupos por clave y cobertura 70/15/15=True; no hay asignación final. | La cobertura se demostró sólo para la simulación, no para un manifiesto autorizado. Aceptar conteos finales tras las decisiones y cuarentenas de las puertas 2 y 3. | Sí |
| 6. Riesgo residual y comunicación | NO_CUMPLIDA | Las limitaciones están documentadas en B3C, pero no existe declaración de aceptación aprobada. | No hay aceptación humana del riesgo residual ni de los usos prohibidos. Aprobar la declaración de limitaciones y presentación de métricas por fuente/etiqueta. | Sí |

## Cola limitada de revisión prioritaria

La cola siguiente toma sólo candidatos existentes que cruzan el límite prueba/no-prueba de la simulación efímera. El orden reutiliza distancia aHash, riesgo entre fuentes/cruce de carpetas publicadas y el ID estable; no prueba duplicación. Debe revisarse o ponerse en cuarentena el componente mínimo antes de una partición final.

| # | Riesgo | Distancia aHash | Asignación efímera | `candidate_id` |
| ---: | --- | ---: | --- | --- |
| 1 | entre_fuentes | 0 | train / test | `plantvillage-emmarex-plantdisease:Tomato__Tomato_YellowLeaf__Curl_Virus/6262e790-cfd9-4e45-bbbc-77db5c2064e7___YLCV_NREC 2328.JPG || tomato-village-mamta-joshi-gehlot-github:test/Magnesium Deficiency/IMG20220325135339_6.jpg` |
| 2 | cruza_particiones_publicadas | 0 | train / test | `tomato-village-mamta-joshi-gehlot-github:test/Early_blight/IMG20220324122018_5.jpg || tomato-village-mamta-joshi-gehlot-github:train/Early_blight/IMG20220324122018_7.jpg` |
| 3 | cruza_particiones_publicadas | 0 | validation / test | `tomato-village-mamta-joshi-gehlot-github:test/Early_blight/IMG20220324175323.jpg || tomato-village-mamta-joshi-gehlot-github:train/Early_blight/IMG20220324175323_7.jpg` |
| 4 | cruza_particiones_publicadas | 0 | test / train | `tomato-village-mamta-joshi-gehlot-github:test/Early_blight/IMG20220324175323_6.jpg || tomato-village-mamta-joshi-gehlot-github:train/Early_blight/IMG20220324175323_5.jpg` |
| 5 | cruza_particiones_publicadas | 0 | train / test | `tomato-village-mamta-joshi-gehlot-github:test/Early_blight/IMG20220324175919_5.jpg || tomato-village-mamta-joshi-gehlot-github:train/Early_blight/IMG20220324175919_2.jpg` |
| 6 | cruza_particiones_publicadas | 0 | test / train | `tomato-village-mamta-joshi-gehlot-github:test/Early_blight/IMG20220324180351_6.jpg || tomato-village-mamta-joshi-gehlot-github:train/Early_blight/IMG20220324180351.jpg` |
| 7 | cruza_particiones_publicadas | 0 | test / train | `tomato-village-mamta-joshi-gehlot-github:test/Early_blight/IMG20220324180351_6.jpg || tomato-village-mamta-joshi-gehlot-github:train/Early_blight/IMG20220324180351_5.jpg` |
| 8 | cruza_particiones_publicadas | 0 | validation / test | `tomato-village-mamta-joshi-gehlot-github:test/Early_blight/IMG20220324184123_6.jpg || tomato-village-mamta-joshi-gehlot-github:val/Early_blight/IMG20220324184123_5.jpg` |
| 9 | cruza_particiones_publicadas | 0 | train / test | `tomato-village-mamta-joshi-gehlot-github:test/Early_blight/IMG20220325133411_7.jpg || tomato-village-mamta-joshi-gehlot-github:train/Early_blight/IMG20220325133411.jpg` |
| 10 | cruza_particiones_publicadas | 0 | train / test | `tomato-village-mamta-joshi-gehlot-github:test/Early_blight/IMG20220325133411_7.jpg || tomato-village-mamta-joshi-gehlot-github:train/Early_blight/IMG20220325133411_6.jpg` |
| 11 | cruza_particiones_publicadas | 0 | test / train | `tomato-village-mamta-joshi-gehlot-github:test/Late_blight/IMG20220323122853_7.jpg || tomato-village-mamta-joshi-gehlot-github:train/Late_blight/IMG20220323122853.jpg` |
| 12 | cruza_particiones_publicadas | 0 | test / train | `tomato-village-mamta-joshi-gehlot-github:test/Late_blight/IMG20220323122853_7.jpg || tomato-village-mamta-joshi-gehlot-github:val/Late_blight/IMG20220323122853_5.jpg` |
| 13 | cruza_particiones_publicadas | 0 | test / train | `tomato-village-mamta-joshi-gehlot-github:test/Late_blight/IMG20220323122853_7.jpg || tomato-village-mamta-joshi-gehlot-github:val/Late_blight/IMG20220323122853_6.jpg` |
| 14 | cruza_particiones_publicadas | 0 | train / test | `tomato-village-mamta-joshi-gehlot-github:test/Late_blight/IMG20220323130006_3.jpg || tomato-village-mamta-joshi-gehlot-github:train/Late_blight/IMG20220323130006_6.jpg` |
| 15 | cruza_particiones_publicadas | 0 | validation / test | `tomato-village-mamta-joshi-gehlot-github:test/Late_blight/IMG20220323130006_7.jpg || tomato-village-mamta-joshi-gehlot-github:train/Late_blight/IMG20220323130006_6.jpg` |
| 16 | cruza_particiones_publicadas | 0 | test / train | `tomato-village-mamta-joshi-gehlot-github:test/Late_blight/IMG20220323181018_5.jpg || tomato-village-mamta-joshi-gehlot-github:train/Late_blight/IMG20220323181018_6.jpg` |
| 17 | cruza_particiones_publicadas | 0 | test / train | `tomato-village-mamta-joshi-gehlot-github:test/Late_blight/IMG20220323181018_5.jpg || tomato-village-mamta-joshi-gehlot-github:train/Late_blight/IMG20220323181018_7.jpg` |
| 18 | cruza_particiones_publicadas | 0 | test / validation | `tomato-village-mamta-joshi-gehlot-github:test/Late_blight/IMG20220323181018_5.jpg || tomato-village-mamta-joshi-gehlot-github:val/Late_blight/IMG20220323181018.jpg` |
| 19 | cruza_particiones_publicadas | 0 | train / test | `tomato-village-mamta-joshi-gehlot-github:test/Late_blight/IMG20220323185218_5.jpg || tomato-village-mamta-joshi-gehlot-github:train/Late_blight/IMG20220323185218_6.jpg` |
| 20 | cruza_particiones_publicadas | 0 | train / test | `tomato-village-mamta-joshi-gehlot-github:test/Late_blight/IMG20220323185218_5.jpg || tomato-village-mamta-joshi-gehlot-github:train/Late_blight/IMG20220323185218_7.jpg` |
| 21 | cruza_particiones_publicadas | 0 | train / test | `tomato-village-mamta-joshi-gehlot-github:test/Late_blight/IMG20220324105453.jpg || tomato-village-mamta-joshi-gehlot-github:train/Late_blight/IMG20220324105453_5.jpg` |
| 22 | cruza_particiones_publicadas | 0 | test / train | `tomato-village-mamta-joshi-gehlot-github:test/Late_blight/IMG20220324105858.jpg || tomato-village-mamta-joshi-gehlot-github:train/Late_blight/IMG20220324105858_6.jpg` |
| 23 | cruza_particiones_publicadas | 0 | test / validation | `tomato-village-mamta-joshi-gehlot-github:test/Late_blight/IMG20220324105858.jpg || tomato-village-mamta-joshi-gehlot-github:val/Late_blight/IMG20220324105858_7.jpg` |
| 24 | cruza_particiones_publicadas | 0 | validation / test | `tomato-village-mamta-joshi-gehlot-github:test/Late_blight/IMG20220324120919_5.jpg || tomato-village-mamta-joshi-gehlot-github:train/Late_blight/IMG20220324120919_7.jpg` |
| 25 | cruza_particiones_publicadas | 0 | test / validation | `tomato-village-mamta-joshi-gehlot-github:test/Late_blight/IMG20220324121427.jpg || tomato-village-mamta-joshi-gehlot-github:val/Late_blight/IMG20220324121427_6.jpg` |

## Rutas de etiquetas

- **A. Original:** las 18 claves `(source_id, original_label)` son técnicamente viables y preservan procedencia. Falta el acta humana que adopte esta ruta; no supone equivalencias científicas.
- **B. Canónica provisional:** hay 15 IDs propuestos y 6 filas con `pending_scientific_approval`. Early Blight, Late Blight y Healthy no pueden fusionarse, agregarse entre fuentes ni utilizarse para transferencia hasta contar con documentación de anotación, definición fitopatológica y dictamen experto trazable.

## Ruta recomendada

1. Aprobar formalmente la ruta A por etiquetas originales para no bloquear la partición por equivalencias pendientes.
2. Revisar o poner en cuarentena documentada la cola crítica prueba/no-prueba; validar decisiones B3C-2 positivas y repetir sólo la simulación en memoria.
3. Congelar el acta de trazabilidad y aceptar los conteos 70/15/15, incluidas exclusiones/cuarentenas y soporte por fuente/etiqueta.
4. Aprobar la declaración de riesgo residual: sin metadatos de planta/sesión/parcela, sin independencia demostrada entre fuentes y sin inferencia de campo.

Mientras una puerta no esté CUMPLIDA, B3C-5 impide generar una partición definitiva.
