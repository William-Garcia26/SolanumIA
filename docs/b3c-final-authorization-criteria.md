# B3C-5 — Criterios finales para autorizar particiones reales

## Decisión de esta fase

Este documento convierte la evidencia B3B y B3C-2--B3C-4 en una decisión operativa y auditable. No genera un manifiesto de particiones, no entrena un modelo, no recalcula hashes/aHash y no modifica fotografías.

**Estado al 2026-10-24: no autorizado todavía.** La partición es viable en términos mecánicos, pero faltan decisiones humanas verificadas y la aplicación de la política de candidatos de alto riesgo que se define aquí. La resolución de las tres equivalencias no bloquea una partición que conserve la clave original `(source_id, original_label)`; sí bloquea fusionarlas, agregarlas entre fuentes o usarlas para transferencia entre fuentes.

El responsable de datos puede autorizar una única ejecución de generación sólo cuando todos los criterios obligatorios de la sección siguiente estén marcados como satisfechos en un acta versionada. La autorización no elimina las limitaciones declaradas ni convierte una evaluación interna en evidencia de campo.

## Base revisada y alcance de la autorización

| Elemento | Evidencia B3C disponible | Consecuencia |
| --- | --- | --- |
| Inventario | 20,536 imágenes: 16,011 PlantVillage y 4,525 Tomato-Village; 18 etiquetas originales | Conservar `source_id`, ruta y etiqueta original en cada fila del manifiesto. |
| Grupos confirmados | 20,522 grupos; 14 grupos SHA-256 de dos imágenes, internos a PlantVillage | Cada grupo confirmado es indivisible. |
| Casi duplicados | 24,631 candidatos: 11,617 PV internos, 10,519 TV internos y 2,495 entre fuentes | aHash es sólo una señal de prioridad; no prueba identidad ni relación. |
| Metadatos de adquisición | No hay planta, parcela, sesión ni ráfaga fiables | No se afirma independencia observacional por ruta o carpeta. |
| Viabilidad | 70/15/15 y 80/10/10 cubren las 18 etiquetas originales; 70/15/15 deja 11 ejemplos de potasio en validación y prueba, frente a 7 | Salvo una decisión posterior documentada, usar 70/15/15 como ratio de trabajo. |

La autorización cubre exclusivamente una evaluación interna agrupada, con métricas por fuente y etiqueta original. No cubre una afirmación de desempeño en campo, independencia entre colecciones ni generalización entre fuentes.

## Criterios obligatorios de autorización

| Puerta | Criterio comprobable | Evidencia que debe adjuntarse al acta | Estado actual |
| --- | --- | --- | --- |
| 1. Alcance y trazabilidad | Están congelados los hashes de los dos manifiestos B3B, la versión del catálogo, la versión de código, semilla `20261024`, ratio 70/15/15 y toda exclusión o cuarentena. Cada registro conserva procedencia y etiqueta original. | Hashes, revisión Git y lista de exclusiones/cuarentenas. | Parcial: hashes, semilla y ratio están documentados; faltan exclusiones/cuarentenas finales. |
| 2. Grupos confirmados | Se unen todos los SHA-256 iguales y sólo relaciones humanas positivas validadas (`duplicado_confirmado` o `fotografias_relacionadas`). No hay ruta ni `group_id` en más de un conjunto. | Exportación de decisiones validada, resumen de grupos y resultado de `validate_split_assignments`. | Parcial: SHA-256 listo; no hay relaciones humanas aceptadas. |
| 3. Protección de prueba frente a candidatos | Se aplicó la cola priorizada de abajo a todos los candidatos que, en la asignación efímera vigente, conectan prueba con entrenamiento o validación. Cada uno queda decidido o en cuarentena documentada; ninguno pendiente puede cruzar ese límite. | Cola ordenada, decisiones con revisor/fecha/evidencia y listado de cuarentena. | No satisfecho. |
| 4. Etiquetas | Se elige formalmente una de dos rutas: (a) estratificar, entrenar y reportar las 18 claves originales por fuente; o (b) aprobar cada equivalencia requerida según la sección correspondiente. | Acta de estrategia de etiquetas y, si aplica, dictámenes científicos. | No satisfecho: la ruta original es posible pero no está aprobada en acta. |
| 5. Integridad estadística | La asignación definitiva conserva grupos completos, representa cada clave original en los tres conjuntos y documenta soporte por fuente. Se acepta explícitamente la menor clase (potasio: 72 grupos) y sus conteos finales. | Tabla de conteos por conjunto/fuente/etiqueta y advertencias de estratificación. | Parcial: demostrado sólo en simulación. |
| 6. Riesgo residual y comunicación | Se registra que siguen sin probarse planta/sesión/parcela, independencia entre colecciones y generalización a campo; se decide cómo se presentarán las métricas y qué uso queda prohibido. | Declaración de limitaciones firmada o equivalente versionado. | No satisfecho. |

Una puerta no satisfecha impide escribir el manifiesto final. Los resultados de la revisión pueden obligar a rehacer sólo la asignación efímera y sus conteos; no autorizan a alterar fotografías ni a recalcular el inventario.

## Política para duplicados y candidatos de alta similitud

### Estados y efecto de agrupación

| Estado | Evidencia mínima | Efecto antes de dividir |
| --- | --- | --- |
| Duplicado exacto confirmado | Mismo SHA-256 en manifiestos auditados | Agrupar obligatoriamente, incluso entre fuentes. |
| Fotografías relacionadas confirmadas | Revisión humana registrada y validada: misma planta, sesión, ráfaga, captura o variante derivada; o relación visual inequívoca con esa justificación | Agrupar obligatoriamente y conservar la decisión original. No se elimina ninguna fotografía. |
| Candidato de alta similitud pendiente | Pareja existente de la cola B3B, sin decisión positiva | No agrupa ni se declara duplicado. Se prioriza para revisión o, si afecta prueba, se pone en cuarentena temporal. |
| Fotografías confirmadas como diferentes | Revisión humana registrada que descarta identidad/relación relevante | No agrupa; conserva la decisión para no reabrirla sin evidencia nueva. |
| Información insuficiente | Imagen no visible, evidencia contradictoria o decisión sin justificación | Permanece pendiente; no se infiere identidad por aHash, nombre, carpeta o parecido textual. |

Una relación positiva es transitiva para formar grupos, pero no convierte por sí misma etiquetas en equivalentes. Un grupo con etiquetas incompatibles se mantiene indivisible y exige revisión de anotación; no se elige una etiqueta de forma automática.

### Priorización limitada y conservadora

La meta no es revisar indiscriminadamente los 24,631 candidatos ni presentar riesgo cero. Para evitar que la revisión se prolongue sin mejorar la prueba, se sigue este orden usando sólo la cola ya calculada:

1. Tras una asignación efímera de grupos confirmados, revisar primero cada candidato que conecte un registro propuesto para **prueba** con uno de entrenamiento o validación. Dentro de ellos, priorizar parejas entre fuentes, cruces de carpetas públicas `train/test/val` de Tomato-Village, menor distancia aHash y componentes con muchos vecinos.
2. Revisar después candidatos dentro de prueba que puedan reducir de manera material el número efectivo de observaciones, con las mismas prioridades.
3. Revisar los restantes candidatos que crucen entrenamiento y validación sólo si afectan selección/calibración; los demás permanecen como riesgo residual cuantificado y descrito, no como duplicados.

Para cada pareja se guarda `candidate_id`, identificadores estables de ambos extremos, decisión, revisor, fecha y una breve evidencia. Una decisión positiva reagrupa y obliga a repetir la asignación efímera. Una decisión negativa no reagrupa. Si el caso de prioridad 1 no puede resolverse con evidencia suficiente, se pone **en cuarentena temporal** el componente mínimo de registros ambiguos: no entra en entrenamiento, validación ni prueba de esa ejecución. La acta debe indicar sus IDs, causa, tamaño, etiquetas/fuentes afectadas y el cambio de soporte. No se extiende la cuarentena a clases, carpetas o candidatos no conectados, ni se usa como mecanismo para mejorar métricas.

Después de cada ronda, se recalculan únicamente grupos, conteos y la asignación efímera con los insumos congelados. La puerta 3 se satisface cuando no queda un candidato pendiente que conecte prueba con otro conjunto; pueden persistir candidatos de menor prioridad fuera de ese límite si están contados y la puerta 6 los declara. Esto protege la comparación final sin fingir que la independencia de planta/sesión ha quedado demostrada.

## Equivalencias propuestas: decisión científica, no coincidencia textual

Las seis etiquetas originales y su procedencia se conservan aunque se apruebe una equivalencia. El catálogo actual propone IDs comunes pero marca las tres equivalencias como `pending_scientific_approval`; no aporta por sí mismo la evidencia para aceptarlas.

| Propuesta | Aceptar sólo si | Rechazar si | Mantener provisional si / evidencia faltante |
| --- | --- | --- | --- |
| Early Blight: `Tomato_Early_blight` / `Early_blight` | Documentación de anotación de ambas fuentes, definición fitopatológica coincidente, revisión experta de ejemplos y confirmación de la misma unidad y criterio diagnóstico. | El agente, la definición, el criterio diagnóstico o la población objetivo difieren. | Falta la ficha/protocolo de alguna fuente, ejemplos trazables o dictamen experto. Mantener separado por fuente. |
| Late Blight: `Tomato_Late_blight` / `Late_blight` | Lo anterior y comprobación experta de diferenciales visuales y de que el protocolo distingue diagnósticos competidores de modo compatible. | Hay ambigüedad diagnóstica, diferenciales no comparables o anotación de una fuente no verificable. | Falta protocolo, conjunto de ejemplos trazables o dictamen de diferenciales. Mantener separado por fuente. |
| Healthy: `Tomato_healthy` / `Healthy` | Definición explícita de sano en ambas fuentes, exclusión compatible de estrés, deficiencias y enfermedad subclínica, y población/condición de captura suficientemente caracterizadas. | Una etiqueta significa ausencia visual de lesión y la otra exige evaluación más amplia, o sus exclusiones son incompatibles. | Faltan reglas de exclusión, población/condiciones de captura o revisión experta. Mantener separado por fuente. |

Una aprobación exige evidencia trazable de ambos conjuntos y una conclusión fechada de un revisor competente; los nombres semejantes, el ID canónico propuesto, los conteos o unas pocas fotos parecidas nunca bastan. Si no se puede decidir, no se crean etiquetas nuevas ni se fusionan las existentes: se adopta la ruta de etiquetas originales de la puerta 4.

## Acta mínima y verificación antes de escribir

El acta de autorización debe nombrar responsable y fecha, enlazar los insumos congelados y responder cada puerta con «sí/no» y evidencia. Antes de habilitar un flujo de escritura se ejecutará, sobre la asignación candidata, esta lista:

- `validate_split_assignments` confirma que no se repiten rutas ni `group_id` entre entrenamiento, validación y prueba.
- Se comprueban los conteos por `(split, source_id, original_label)`, incluidos los cambios por grupos aceptados o cuarentenas, y se registran advertencias.
- Se verifica que la cola prioritaria no tenga candidatos pendientes que crucen prueba con otro conjunto y que toda cuarentena esté documentada.
- Se verifica que no se haya agregado una métrica entre fuentes para Early Blight, Late Blight o Healthy sin su dictamen correspondiente.
- Se adjuntan hashes de manifiestos y catálogo, semilla, ratio, revisión Git, decisiones humanas y declaración de limitaciones.

La verificación automática demuestra sólo aislamiento de los grupos conocidos. La revisión humana y la aceptación explícita del riesgo residual siguen siendo condiciones de autorización, no resultados que el código pueda inferir.

## Resultado esperado al autorizar

La autorización habilitará un flujo posterior y separado para escribir un manifiesto reproducible 70/15/15. No habilita entrenamiento, selección de modelo, uso de prueba para ajustar decisiones, ni afirmaciones de transferencia o desempeño en campo. Si cambian manifiestos, catálogo, decisiones positivas, cuarentenas, semilla, ratio o código de agrupación, el acta caduca y se repite esta verificación antes de escribir otra partición.
