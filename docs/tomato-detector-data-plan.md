# Plan de datos para el detector de hojas de tomate

Estado: propuesta para revisión, sin selección ejecutable ni autorización de entrenamiento. Base: `8e761fc`. Los recuentos se contrastaron con los registros de `data/manifests/*_inspection.json` y `reports/b3b_inspection_summary.json`, sin leer fotografías ni recalcular hashes.

## Positivos inventariados y derechos

Los manifiestos contienen **20.536 registros candidatos**, no positivos verificados individualmente ni autorizados: 16.011 de PlantVillage (Kaggle `emmarex/plantdisease`) y 4.525 de Tomato-Village variante A. Sus etiquetas originales describen condiciones, no una verificación independiente de que cada imagen sea adecuada para el detector.

| PlantVillage: etiqueta original | Registros | Tomato-Village: etiqueta original | Registros |
| --- | ---: | --- | ---: |
| Tomato_Bacterial_spot | 2.127 | Early_blight | 496 |
| Tomato_Early_blight | 1.000 | Healthy | 216 |
| Tomato_Late_blight | 1.909 | Late_blight | 904 |
| Tomato_Leaf_Mold | 952 | Leaf Miner | 1.024 |
| Tomato_Septoria_leaf_spot | 1.771 | Magnesium Deficiency | 936 |
| Tomato_Spider_mites_Two_spotted_spider_mite | 1.676 | Nitrogen Deficiency | 360 |
| Tomato__Target_Spot | 1.404 | Pottassium Deficiency | 72 |
| Tomato__Tomato_YellowLeaf__Curl_Virus | 3.208 | Spotted Wilt Virus | 517 |
| Tomato__Tomato_mosaic_virus | 373 | — | — |
| Tomato_healthy | 1.591 | — | — |

La [revisión de derechos](dataset-usage-rights-review.md) registra procedencia y concluye que el permiso de la copia Kaggle es insuficiente y el de Tomato-Village debe confirmarse con sus titulares. Por tanto, **ninguno de estos 20.536 registros está autorizado para entrenamiento** por la evidencia actual. La ficha de [PlantVillage en Hugging Face](https://huggingface.co/datasets/mohanty/PlantVillage) declara CC BY-SA 3.0 para esa distribución; no demuestra que cubra la copia local ni la identidad de sus archivos. Confirmar alcance, autoridad y derechos de terceros antes de usar una alternativa. La disponibilidad pública y la cita no sustituyen permisos. Conservar `(source_id, original_label)`; las equivalencias de sano y tizones entre fuentes siguen pendientes de aprobación científica.

## Negativos e inconclusos

Definir la unidad como imagen completa: un negativo requiere evidencia suficiente de que **no contiene una hoja de tomate**; una escena mixta que sí la contenga es candidata positiva si se verifica. Resolver y documentar antes de anotar el tratamiento de hojas diminutas o parcialmente visibles.

- Hojas de otras especies, especialmente solanáceas visualmente similares como papa y pimiento, y otras plantas de campo. Las cinco etiquetas no tomate de PlantVillage están excluidas del manifiesto de tomate: son candidatas a inventariar, sin recuento ni autorización acreditados aquí.
- Objetos y escenas sin plantas: suelo, herramientas, paredes, envases y escenas cotidianas.
- Frutos, tallos, flores y otras partes sin hojas de tomate; frutos de tomate solos son negativos para este objetivo.
- Múltiples objetos, otras plantas y fondos complejos sin hoja de tomate verificable, con diversidad de iluminación y contexto. Evitar que fuente o fondo predigan la clase.

Fuentes públicas candidatas, no aprobaciones ni instrucciones de descarga:

1. [PlantVillage de Hugging Face](https://huggingface.co/datasets/mohanty/PlantVillage/raw/main/README.md): clases de otros cultivos y licencia declarada CC BY-SA 3.0; verificar versión, derechos y atributos por archivo, y posibles relaciones con los positivos.
2. [iNaturalist](https://help.inaturalist.org/en/support/solutions/articles/151000169918): observaciones de otras especies y partes de plantas; la licencia pertenece a cada fotografía y puede incluir restricciones comerciales o copyright reservado. Conservar autor, URL, licencia y evidencia taxonómica; revisar cada imagen y sus condiciones para el uso previsto.
3. [Caltech-256](https://data.caltech.edu/records/nyy15-4j048): objetos y fondos complejos; la ficha describe imágenes recopiladas de buscadores. Verificar derechos de cada imagen y autorización para el uso previsto: la ficha y la disponibilidad no bastan para aprobar el conjunto.

Registrar como `inconclusive` desenfoque, recorte u ocultación, iluminación insuficiente, ambigüedad taxonómica o evidencia insuficiente, con motivo y evidencia concreta; estas condiciones no implican por sí solas una especie. Revisión humana puede resolver un caso solo con evidencia suficiente; de lo contrario queda pendiente. Mantenerlos fuera de etiquetas binarias y evaluar por separado la abstención, sin considerarlos automáticamente una tercera verdad biológica. Fallos técnicos de formato, tamaño o decodificación se registran aparte: `detector.py` devuelve `INCONCLUSIVE` y `UNAVAILABLE`, no un diagnóstico de especie.

## Inventario, protección y separación

Reutilizar `DetectorExample`: `source`, `label` (`positive`, `negative`, `inconclusive`), `partition` (`development`, `evaluation`), `usage_rights`, `restrictions` y `group_or_session` opcional. Añadir en metadatos vinculados, sin alterar el contrato: identidad `(source_id, image_path)` o identificador estable, URL y versión de origen, autor y evidencia de licencia/permiso y usos cubiertos, etiqueta original y evidencia de hoja/especie, motivo de incertidumbre, revisor y fecha, relaciones confirmadas, estado y motivo de exclusión. No asignar `partition` a registros pendientes solo para satisfacer el contrato: crear `DetectorExample` únicamente cuando exista decisión documentada de partición y derechos.

Aplicar la [política de reservas existente](preliminary-data-reservation-policy.md), aún propuesta y no autorizada: `DESARROLLO_CANDIDATO`, `RESERVADO_EVALUACION`, `CUARENTENA` y `PENDIENTE_DECISION`; los tres últimos quedan fuera de desarrollo. Agrupar transitivamente hashes iguales ya registrados y relaciones humanas positivas verificadas; planta o sesión solo con metadatos confirmados. Los candidatos perceptuales no prueban relación: revisar los cruces pertinentes o mantener pendientes ambos grupos, salvo cuarentena documentada que excluya uno. El validador de `detector_examples.py` impide cruzar grupos conocidos entre desarrollo y evaluación; un grupo desconocido no demuestra independencia.

Proteger especialmente los 14 grupos exactos internos de PlantVillage (28 imágenes), las relaciones pendientes entre fuentes y entre las carpetas públicas `train/test/val` de Tomato-Village, y categorías minoritarias como `Pottassium Deficiency` (72). Los 2.495 pares candidatos entre fuentes son una cola limitada, no duplicados confirmados ni una búsqueda exhaustiva. B3B carece de identificadores fiables de planta y sesión. No presumir independencia por hashes distintos, nombre de archivo o partición pública; una reserva interna no demuestra generalización a campo. Mantener grupos completos también en categorías múltiples y revisar conflictos de etiqueta.

## Primer conjunto experimental y decisiones previas

Actualmente **no hay conjunto real listo para entrenar**. La primera propuesta viable sería un piloto pequeño y equilibrado por clase binaria, con positivos de una distribución con derechos acreditados y negativos revisados de especies similares, objetos, partes y escenas variadas; reservar además casos inconclusos para medir abstención. Combinar fuentes y condiciones en ambas clases cuando sea posible, preservar cobertura de las etiquetas originales y reportar soporte y resultados por fuente y categoría. Fijar tamaño y proporciones solo tras conocer grupos independientes y permisos; no reutilizar automáticamente el límite de 720 del experimento fitopatológico para este detector. Reservar evaluación por grupos antes de cualquier ajuste, y prever evaluación externa de campo independiente.

Antes de entrenar, el responsable debe:

1. Acreditar derechos y versión de cada fuente y archivo, decidir si obtener permisos de las copias locales o evaluar otra distribución, y documentar atribución, restricciones y usos de resultados y artefactos.
2. Aprobar la definición de presencia de hoja, revisar evidencia de especie y calidad, y recolectar o identificar negativos e inconclusos con permisos verificables. Resolver desacuerdos humanos sin inventar etiquetas.
3. Confirmar grupos conocidos, revisar las colas aHash/pHash pertinentes y su completitud, aplicar reservas y cuarentenas por grupo y documentar riesgos residuales y soporte; no convertir similitud en identidad. Evaluar especialmente las categorías escasas y los cruces entre fuentes y particiones públicas.
4. Aprobar protocolo, particiones y métricas de positivos, negativos y abstención, incluida prueba externa independiente. Cumplir las seis puertas B3C y obtener autorización específica para cualquier uso real aplicable; los derechos no las sustituyen. Documentar la decisión de entrenamiento del detector y revisar su implementación antes de ejecutarla.
