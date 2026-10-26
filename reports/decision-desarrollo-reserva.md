# Decisión de desarrollo y reserva — propuesta no autorizada

PV = PlantVillage; TV = Tomato Village. Disponibles son registros de los manifiestos, no fotografías autorizadas. Excluidas son componentes conectados con test, con las relaciones 11, 15, 16, 17 o las siete pendientes, o con grupos de etiquetas en conflicto. Las relaciones aHash disponibles y las 18 propuestas humanas se usan como barreras transitivas, no como identidad confirmada. La cola disponible no garantiza que todas las relaciones posibles estén representadas. No se usan fotografías originales de test en ninguno de los dos conjuntos candidatos.

Los grupos y estados propuestos están en [el archivo de revisión](candidatos-desarrollo-reserva-no-autorizados.csv). Son una bolsa de candidatos, no la selección limitada a 720 fotos ni una partición aprobada. La reserva contiene un grupo candidato por etiqueta cuando es posible; su tamaño es insuficiente para evaluaciones fiables y debe decidirse formalmente. No se acredita independencia de planta o sesión ni evaluación independiente. Diferentes fotografías no prueban independencia.

| Fuente | Etiqueta original | Disponibles | Excluidas | Grupos desarrollo | Fotos desarrollo | Grupos reserva | Fotos reserva | Autorizadas |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| PV | Tomato_Bacterial_spot | 2127 | 1334 | 792 | 792 | 1 | 1 | 0 |
| PV | Tomato_Early_blight | 1000 | 321 | 678 | 678 | 1 | 1 | 0 |
| PV | Tomato_Late_blight | 1909 | 326 | 1574 | 1582 | 1 | 1 | 0 |
| PV | Tomato_Leaf_Mold | 952 | 278 | 673 | 673 | 1 | 1 | 0 |
| PV | Tomato_Septoria_leaf_spot | 1771 | 419 | 1351 | 1351 | 1 | 1 | 0 |
| PV | Tomato_Spider_mites_Two_spotted_spider_mite | 1676 | 649 | 1026 | 1026 | 1 | 1 | 0 |
| PV | Tomato__Target_Spot | 1404 | 418 | 985 | 985 | 1 | 1 | 0 |
| PV | Tomato__Tomato_YellowLeaf__Curl_Virus | 3208 | 808 | 2399 | 2399 | 1 | 1 | 0 |
| PV | Tomato__Tomato_mosaic_virus | 373 | 63 | 309 | 309 | 1 | 1 | 0 |
| PV | Tomato_healthy | 1591 | 183 | 1403 | 1407 | 1 | 1 | 0 |
| TV | Early_blight | 496 | 353 | 142 | 142 | 1 | 1 | 0 |
| TV | Healthy | 216 | 191 | 24 | 24 | 1 | 1 | 0 |
| TV | Late_blight | 904 | 630 | 273 | 273 | 1 | 1 | 0 |
| TV | Leaf Miner | 1024 | 864 | 159 | 159 | 1 | 1 | 0 |
| TV | Magnesium Deficiency | 936 | 621 | 314 | 314 | 1 | 1 | 0 |
| TV | Nitrogen Deficiency | 360 | 269 | 90 | 90 | 1 | 1 | 0 |
| TV | Pottassium Deficiency | 72 | 57 | 14 | 14 | 1 | 1 | 0 |
| TV | Spotted Wilt Virus | 517 | 426 | 90 | 90 | 1 | 1 | 0 |

## Decisiones y evidencia pendientes

- Revisar las relaciones 01–04, 09, 13 y 14 y las propuestas 11, 15–17, sus grupos completos y conflictos de etiquetas; registrar responsable, fecha y evidencia, sin convertir la propuesta en una decisión.
- Acreditar procedencia, derechos de uso, versiones y completitud de manifiestos y colas aHash/pHash; revisar las relaciones restantes y proteger test y sus vínculos potenciales.
- Aprobar explícitamente grupos completos, cuarentenas y una política defendible de reserva; resolver cobertura y tamaño de reserva, procedencia y limitaciones de independencia de planta/sesión.
- Revisar la selección concreta dentro del límite de 720, la cobertura de las 18 etiquetas y la ausencia de cruces; conservar la evidencia en los mecanismos existentes de selección y autorización.
- Cumplir las seis puertas B3C con sus evidencias y obtener autorización explícita y limitada para entrenamiento. Esta hoja y el CSV no cambian puertas ni habilitan el entrenador.

Reproducir desde `ml`: `$env:PYTHONPATH='src'; .\.venv\Scripts\python.exe scripts/prepare_development_proposal.py`. No abre imágenes ni recalcula hashes.
