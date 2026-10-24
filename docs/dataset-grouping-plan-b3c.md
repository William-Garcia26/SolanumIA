# Plan de agrupación segura y simulación de particiones (B3C-3)

## Alcance y resultado de esta fase

Este documento especifica una preparación reproducible y auditable para evaluar futuras particiones. No crea CSV de particiones, no asigna imágenes reales a entrenamiento/validación/prueba, no mueve ni modifica fotografías, no recalcula hashes ni revisa masivamente candidatos. La información local B3B se reutiliza sólo cuando un operador autorizado la proporciona como manifiesto y decisiones ya validadas.

El inventario B3B versionado registra 20,536 imágenes: 16,011 de PlantVillage y 4,525 de Tomato-Village. Hay 14 grupos exactos internos en PlantVillage (28 imágenes), ningún grupo exacto entre fuentes, y candidatos aHash que siguen siendo únicamente candidatos. La prueba manual B3C-2 citada para esta fase produjo 48 decisiones pendientes y dos pares de fotografías diferentes: ninguna autoriza una fusión.

## Metodología de agrupación

La identidad estable de cada fila es `(source_id, image_path)`. La utilidad `prepare_grouped_records` construye componentes conexos deterministas y asigna un `group_id` trazable formado por sus identidades ordenadas.

1. Filas con el mismo SHA-256 se unen siempre, incluso entre fuentes.
2. Una relación humana se puede incorporar sólo desde una exportación B3C-2 validada contra los pares candidatos conocidos. Las decisiones `duplicado_confirmado` y `fotografias_relacionadas` unen sus extremos; las relaciones transitivas se preservan.
3. Identificadores de planta o sesión sólo pueden suministrarse como grupos confirmados si esos metadatos realmente existen y se han validado contra las identidades del manifiesto. B3B no proporciona tales metadatos.
4. `fotografias_diferentes`, `pendiente_de_revision` y cualquier semejanza aHash sin decisión positiva no modifican ningún grupo.

No se infieren planta, sesión, parcela ni identidad por nombre de archivo, carpeta, aHash o apariencia visual. Las imágenes originales no se leen para modificar ni se escriben durante este proceso.

## Política conservadora para incertidumbre

Los candidatos pendientes se conservan como riesgo de posible fuga, no como evidencia para fusionar ni como motivo para eliminar imágenes. Antes de una partición definitiva se deben priorizar los candidatos que crucen fuentes o las particiones públicas de Tomato-Village y documentar revisor, fecha y evidencia. Mientras permanezcan pendientes, cualquier métrica se debe describir como potencialmente afectada por relaciones no observadas.

`audit_grouping_risk` informa, sin resolverlos: grupos SHA-256, relaciones humanas aceptadas, candidatos sin revisar o pendientes, categorías bajo un umbral configurable, cobertura insuficiente de categorías por fuente y grupos que contienen más de una etiqueta canónica. Un grupo multietiqueta permanece indivisible y exige revisar la anotación o declarar la ambigüedad; no se escoge automáticamente una etiqueta.

## Simulación, estratificación y reproducibilidad

`simulate_group_split` acepta ratios explícitos (que deben sumar 1), nombres configurables de conjuntos y una semilla fija. Trabaja sólo en memoria. Cada grupo se asigna como unidad indivisible mediante una heurística determinista que reduce la desviación por celda `(categoría canónica, fuente)` y por tamaño total. La salida incluye asignaciones efímeras, advertencias y grupos multietiqueta; `validate_split_assignments` confirma que ni ruta ni grupo cruzan conjuntos.

La semilla, ratios, versión de código, hashes de manifiestos, catálogo de etiquetas, decisiones validadas, umbrales y advertencias deben congelarse para repetir una simulación autorizada. El orden de las filas de entrada no cambia el resultado para la misma semilla. Esta heurística evalúa viabilidad: no constituye un manifiesto definitivo ni sustituye la aprobación científica.

Una categoría con menos grupos independientes que el número de conjuntos solicitados se marca como no viable para cobertura completa. Una categoría presente en pocas fuentes se marca para impedir que una agregación o comparación entre fuentes oculte soporte insuficiente. Las alternativas requieren aprobación: limitarla a entrenamiento/validación, evaluación cruzada agrupada exploratoria, recolectar observaciones independientes o redefinir el objetivo. Aumentos, ponderación y sobremuestreo jamás remedian independencia y, si se autorizan después, pertenecen exclusivamente a entrenamiento.

## Etiquetas y evaluación entre fuentes

Las tres equivalencias propuestas —early blight, late blight y healthy— siguen pendientes de validación fitopatológica y del protocolo de anotación. Mientras tanto se preserva y se puede estratificar por `(source_id, original_label)`; el código no crea equivalencias científicas nuevas. Los conflictos de etiqueta dentro de un grupo son una alarma, no una fusión de clases.

No hay evidencia suficiente para declarar independientes PlantVillage y Tomato-Village, ni las carpetas públicas `train/test/val` de Tomato-Village lo prueban. PlantVillage procede de un entorno de captura controlado; por tanto, una evaluación interna agrupada no demuestra desempeño de campo ni transferencia entre fuentes. Las comparaciones entre fuentes exigirán equivalencias aprobadas, soporte adecuado por fuente y una declaración explícita de sus límites.

## Autorización requerida para particiones definitivas

Antes de permitir una escritura de particiones se requiere: catálogo científico aprobado o estrategia formal de etiquetas originales; decisiones B3C-2 validadas y revisadas; tratamiento aprobado de todos los grupos multietiqueta; evaluación de la cola pendiente y su riesgo residual; ratios, semilla y reglas de exclusión aprobados; factibilidad por clase/fuente aceptada; y una revisión que confirme cero solapamiento de grupos. Sólo entonces podrá implementarse un flujo separado que emita manifiestos, sin modificar originales.
