# Política propuesta de reservas y exclusiones preliminares

**Estado: propuesta para revisión, no autorizada.** La reserva interna es provisional: no es una prueba independiente garantizada. Esta política no crea particiones definitivas, no autoriza entrenamiento ni produce una lista ejecutable. La situación inicial sin decisiones documentadas deja todos los grupos pendientes.

## Estados y asignación

Cada registro conserva fuente, ruta relativa, etiqueta original y motivo; cada grupo completo recibe exactamente uno de: `DESARROLLO_CANDIDATO`, `RESERVADO_EVALUACION`, `CUARENTENA` o `PENDIENTE_DECISION`. Los tres últimos se excluyen del desarrollo. Las intenciones se asignan por grupo y los casos sin evidencia suficiente permanecen pendientes. La cuarentena requiere motivo documentado y afecta al grupo confirmado completo, sin borrar registros. Se registran responsable, fecha y evidencia de las decisiones humanas; los conflictos se rechazan.

Se agrupan hashes SHA-256 iguales ya existentes y relaciones humanas positivas verificadas, transitivamente, antes de asignar estados. Una decisión positiva incompatible con el agrupamiento o una negativa dentro de un grupo confirmado bloquea la propuesta. Una relación de similitud aHash/pHash es un candidato, no una prueba ni una fusión. Los candidatos pendientes entre reserva y desarrollo dejan ambos grupos pendientes, salvo que una cuarentena documentada ya excluya uno de ellos. Debe revisarse la cola pertinente o documentarse la cuarentena; nunca se declara independencia completa a partir de esta comprobación. Las decisiones deben contrastarse con el candidato y exportación revisados, y acompañarse de revisor, fecha y evidencia; el código no verifica por sí mismo la calidad científica de esa evidencia.

## Representación y propuesta experimental

Una simulación determinista puede identificar candidatos a reserva, cuantificar conexiones y comparar soporte por `(source_id, original_label)` y estado. No se eligen reservas para mejorar métricas. Cualquier pérdida de una categoría minoritaria del desarrollo bloquea una propuesta: se revisan las decisiones o la cuarentena, sin partir grupos ni eliminar registros. También se bloquea si la reserva no es defendible o no hay suficientes grupos elegibles; no se rellenan automáticamente huecos con grupos excluidos. La selección de hasta 720 imágenes sólo puede proponerse en memoria tras identificar grupos elegibles y examinar la cobertura de las 18 etiquetas; antes de aprobación humana no se escribe una selección ejecutable. La simulación 70/15/15 previa es una hipótesis de auditoría, no una partición.

## Evidencia necesaria

El responsable debe revisar y aprobar una política de reservas, decisiones y cuarentenas trazables, procedencia y versiones de manifiestos y catálogo, revisión de similitudes, soporte por fuente y etiqueta, conservación de grupos, ausencia de cruces pendientes relevantes, semilla y código, riesgos residuales y selección experimental. Las seis puertas B3C requieren acta y evidencia propia; además se requiere autorización explícita, fechada y limitada para la ejecución preliminar y revisión del código de entrenamiento. Hasta entonces `run_preliminary_training()` y `train_experiment()` permanecen bloqueados.

No se dispone de identificadores fiables de planta, parcela o sesión, ni prueba de independencia entre colecciones. La reserva interna puede compartir condiciones de adquisición y no demuestra generalización a campo. Una evaluación externa independiente exige datos obtenidos y documentados por un proceso independiente, con procedencia y protocolo apropiados; no se puede inferir esa independencia de la reserva interna ni de hashes distintos.

## Reproducción sin imágenes

Desde `ml`, con las dependencias existentes: `PYTHONPATH=src python scripts/analyze_reservation_policy.py` (en PowerShell, establecer `$env:PYTHONPATH='src'` primero). El análisis usa los manifiestos y candidatos existentes, calcula únicamente agregados en memoria y comprueba la reproducción con orden inverso. No recalcula hashes ni accede a imágenes. La cola aHash disponible no demuestra que se hayan cubierto todos los candidatos pHash posibles; cualquier cola pHash existente debe incorporarse y revisarse antes de aprobación.
