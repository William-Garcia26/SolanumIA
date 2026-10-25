# B3C — Piloto controlado de pHash

## Alcance

Se evaluaron **50 pares** candidatos ya existentes y **81 fotografías únicas**. La selección conserva las 25 decisiones humanas validadas y completa de forma determinista, en rondas por distancia aHash, hasta el máximo de 50 pares. Las referencias originales (`source_id:image_path`) se mantienen en memoria para resolver cada imagen; este informe no expone rutas locales personales ni fotografías.

La exportación humana tiene **23 pendientes**, cubre **41 fotografías diferentes** y contiene **0 relaciones confirmadas** (`duplicado_confirmado` o `fotografias_relacionadas`). Las decisiones pendientes se incluyen sólo como pares sin etiqueta verificada.

## Método reproducible

pHash experimental implementado localmente con Pillow ya instalado: corrección EXIF, conversión a escala de grises `L`, redimensionado Lanczos a 32×32, DCT-II ortonormal explícita, bloque superior izquierdo 8×8 (64 coeficientes, incluido DC), mediana de esos coeficientes y un bit por coeficiente estrictamente mayor que la mediana. La distancia pHash es Hamming sobre 64 bits. Sólo se abrieron las fotografías únicas de la muestra; no se recalculó aHash ni se recorrió el conjunto completo.

## Comparación

Las 50 distancias aHash existentes se compararon con 50 distancias pHash. aHash en la muestra: 0–4; pHash: 0–32.

## Resultados por decisión humana

| Decisión humana | Pares | aHash: mín–máx | pHash: mín–máx |
| --- | ---: | ---: | ---: |
| duplicado_confirmado | 0 | — | — |
| fotografias_relacionadas | 0 | — | — |
| fotografias_diferentes | 2 | 0–0 | 18–26 |
| pendiente_de_revision | 23 | 0–0 | 0–26 |

Los pares confirmados como `fotografias_diferentes` tienen distancias pHash 18–26. Esto es evidencia descriptiva de sólo dos pares negativos; no hay relaciones positivas confirmadas para medir separación entre clases.

## Limitaciones y recomendación

La muestra es pequeña, no aleatoria y está sesgada hacia candidatos aHash. Con dos decisiones verificadas, ambas negativas, no se puede estimar precisión, recuperación, umbrales ni superioridad frente a aHash. No se establecen umbrales ni se generan grupos o particiones.

Recomendación: **ampliar sólo tras obtener una revisión humana balanceada con relaciones positivas y negativas confirmadas**, manteniendo una muestra acotada y predefinida. Por ahora pHash no debe sustituir aHash ni habilitar decisiones automáticas.
