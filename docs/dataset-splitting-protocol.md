# Protocolo de preparación y partición de datasets (B3C)

## Estado y alcance

Este protocolo especifica cómo se prepararán futuras particiones de PlantVillage y Tomato-Village. No crea una partición, no entrena modelos y no modifica fotos. Parte de los manifiestos B3B locales e ignorados por Git y de los informes versionados. La semilla propuesta para un experimento aprobado es `20261024`; todo manifiesto, catálogo de etiquetas, definición de grupos, ratios y versión de código deberá quedar registrado junto con esa semilla.

## Inventario auditado

| Fuente | Imágenes tomate | Etiquetas originales | Duplicados exactos internos | Candidatos a casi duplicado internos |
| --- | ---: | ---: | ---: | ---: |
| PlantVillage | 16,011 | 10 | 14 grupos (28 imágenes) | 11,617 |
| Tomato-Village | 4,525 | 8 | 0 | 10,519 |
| Entre fuentes | 20,536 total | 18 total | 0 grupos | 2,495 |

Los manifiestos contienen ruta relativa, `source_id`, etiqueta original, dimensiones, formato, modo de color, SHA-256 y aHash. No contienen identificadores fiables de planta, parcela, sesión ni captura. Las carpetas publicadas `train/test/val` de Tomato-Village se conservan como parte de la ruta, pero no prueban independencia. Los candidatos aHash son una cola limitada de revisión visual y no evidencia de que dos imágenes sean la misma observación.

## Definiciones y aislamiento

- **Entrenamiento:** único conjunto que alimenta la optimización y los aumentos estocásticos.
- **Validación:** se usa para elegir arquitectura, hiperparámetros, parada temprana, calibración y umbrales; nunca actualiza pesos.
- **Prueba:** evaluación final bloqueada. No participa en selección de modelo, aumentos, normalización ajustada, umbrales, calibración ni análisis que motive cambios. Si se consulta para una decisión, deja de ser una prueba independiente y debe sustituirse o declararse exploratoria.

Primero se agrupan los originales; después se asignan grupos completos; solamente después se aplican transformaciones. Aumentos, recortes y copias derivadas conservan el conjunto de su original y solo se generan durante entrenamiento. Estadísticos de preprocesamiento se ajustan exclusivamente con entrenamiento y se aplican congelados a validación/prueba.

## Formación de grupos y revisión

1. Validar que cada fila tenga `(source_id, image_path)` único y conservar `original_label` y procedencia en toda salida.
2. Unir automáticamente en un grupo todas las filas con el mismo SHA-256, aun entre fuentes. Un grupo confirmado nunca puede cruzar conjuntos.
3. Revisar visualmente los candidatos aHash existentes, priorizando los que cruzan las particiones publicadas de Tomato-Village y las parejas entre fuentes. Documentar decisión, revisor, fecha, evidencia y `group_id`; no convertir automáticamente candidatos en duplicados.
4. Si se obtiene evidencia de misma planta, parcela, sesión, ráfaga, captura o variante derivada, unir esas filas al mismo `group_id`. Como hoy no existen esos metadatos, no se asume independencia por nombre o carpeta: se registra esta limitación y se mantiene una evaluación de sensibilidad tras la revisión.
5. Antes de aprobar una división, validar que no haya rutas repetidas ni `group_id` repartidos entre entrenamiento, validación y prueba.

No se repetirá aHash ni la comparación masiva sin evidencia adicional. La revisión de los 22,136 candidatos internos y 2,495 entre fuentes requiere inspección humana; su coste depende de la herramienta y muestreo acordados. Si hiciera falta recomputar comparaciones exhaustivas, se estimarán hardware, método y tiempo antes de ejecutarlas.

## Estrategia de división cuando sea aprobada

La unidad de asignación será `group_id`, no una imagen. Sobre grupos confirmados se usará una asignación aleatoria reproducible y estratificada por etiqueta canónica solo cuando el número y la composición de grupos lo permitan. La utilidad B3C únicamente produce un orden determinista de grupos y avisos de viabilidad; la asignación de ratios está deliberadamente bloqueada hasta revisión.

Una clase con menos grupos independientes que conjuntos solicitados no puede estar representada en cada conjunto sin violar el aislamiento. Se comunicará como no viable, no se duplicará ni se hará sobremuestreo antes de dividir. Las alternativas a aprobar son: reservar la clase para entrenamiento/validación y reportarla sin métrica de prueba, usar evaluación cruzada agrupada para exploración, ampliar datos independientes o redefinir el objetivo científico. Cualquier reponderación, sobremuestreo o aumento se limita al entrenamiento posterior.

La auditoría de cada división aprobada incluirá hash de manifiestos, hash del catálogo, semilla, ratios, versión de código, grupos, exclusiones, cantidades por clase y fuente, advertencias de estratificación, y comprobación de solapamiento nulo.

## Catálogo y decisiones científicas pendientes

Hay 18 etiquetas originales que se conservan con su `source_id`; el catálogo B3B propone 15 IDs canónicos sin fusionar imágenes ni etiquetas. Las equivalencias pendientes son propuestas, no hechos operativos:

| Equivalencia propuesta | Etiquetas originales | Evidencia necesaria antes de aprobar |
| --- | --- | --- |
| `tomato_early_blight` | PlantVillage `Tomato_Early_blight`; Tomato-Village `Early_blight` | Definición fitopatológica, documentación de anotación, revisión de ejemplos y confirmación experta de que la unidad/criterio diagnóstico coincide. |
| `tomato_late_blight` | PlantVillage `Tomato_Late_blight`; Tomato-Village `Late_blight` | La misma evidencia, incluyendo comprobación de diferenciales visuales y protocolo de etiquetado. |
| `tomato_healthy` | PlantVillage `Tomato_healthy`; Tomato-Village `Healthy` | Criterio de “sano”, exclusión de estrés/deficiencia/subclínico, población y condiciones de captura comparables. |

Hasta entonces, los análisis estratificados deben poder usar la clave original `(source_id, original_label)`. No se fusiona ninguna clase ni se modifica el catálogo provisional sin esa evidencia.

## Métricas y generalización

Para cada evaluación se publicarán matriz de confusión, precisión/recobrado/F1 por clase, macro-F1 y exactitud global, además de soporte por clase. Macro-F1 evita que las clases grandes oculten fallos; exactitud global se conserva como complemento. Se desglosarán todas las métricas por fuente y por las etiquetas originales mientras las equivalencias sigan pendientes.

La evaluación interna agrupada no demuestra transferencia. Tras congelar el diseño, se planearán experimentos de generalización de fuente (entrenar en una fuente y evaluar en la otra solo para clases con equivalencia aprobada) y una evaluación externa posterior en fotografías reales de campo, con plantas/sesiones/parcelas no vistas. Resultados de PlantVillage —captura controlada— no se presentarán como desempeño de campo.

## Interfaz B3C

`solanumia_ml.splitting` ofrece `load_inspection_manifest_records` para leer los manifiestos locales, `prepare_grouped_records` (valida etiquetas y une SHA-256/grupos revisados), `preview_group_split` (orden reproducible y recuentos), `stratification_warnings`, `validate_split_assignments` y `assignment_statistics`. No lee ni escribe fotografías, no calcula aHash y no crea una partición definitiva. `plan_group_split` continúa lanzando una excepción hasta que se aprueben protocolo, catálogo y grupos revisados.
