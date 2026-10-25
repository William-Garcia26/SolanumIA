# Revisión de elegibilidad para el primer entrenamiento técnico

**Resultado: NO AUTORIZABLE actualmente.** En los insumos locales revisados no se encontró ninguna aprobación real de grupo para desarrollo: **0 grupos autorizados**, cobertura acreditada **0 de 18** etiquetas, y ninguna reserva o cuarentena con acta localizada. Esto no demuestra que no existan decisiones fuera del repositorio. La ausencia de una decisión no autoriza usar el grupo.

## Procedencia y decisiones

Se reutilizaron los dos manifiestos B3B y las tres colas completas aHash locales, con `prepare_grouped_records` y `propose_reservations`: sin intenciones aprobadas, los 20.522 grupos conocidos quedan `PENDIENTE_DECISION`. Se usaron los SHA-256 ya registrados, sin recalcularlos ni abrir imágenes. Los 14 grupos exactos conocidos se mantienen indivisibles. No se aportaron estados ni aprobaciones sintéticas. El resultado es una propuesta conservadora en memoria, no un cambio oficial de estados.

El [piloto pHash](../reports/b3c_phash_pilot.md) informa una exportación humana validada de 25 pares: dos decisiones `fotografias_diferentes`, 23 pendientes y ninguna relación positiva confirmada. Es evidencia agregada de una validación previa; no se localizó aquí la exportación real ni evidencia individual de revisor, fecha y justificación para volver a validarla o aplicarla. Las demás decisiones no documentadas en ese informe son ausentes o desconocidas, no negativas. El JSON localizado en `data/visual-audit-decisions-synthetic.json` es sintético y no acredita decisión humana. La [auditoría B3C](../reports/b3c_authorization_audit.md) anterior señalaba ausencia de exportación validada; debe reconciliarse con el piloto y sus insumos originales.

Hay 24.631 candidatos aHash existentes. En la simulación B3C, 6.530 cruzaban prueba/no-prueba; son candidatos, no duplicados confirmados ni cruces de una reserva aprobada. La propuesta inicial sin intenciones devuelve cero cruces desarrollo/reserva porque no hay estados de ese tipo, no porque la similitud esté resuelta. El piloto pHash no establece umbrales ni demuestra completitud; la protección requiere revisar las colas pertinentes y sus límites.

## Resumen por fuente y etiqueta

Los números son **grupos**, no imágenes. «Pendientes» describe la propuesta inicial ante ausencia de actas, no una decisión humana; «excluidos» cuenta reservas y cuarentenas documentadas localizadas, no todos los grupos actualmente inutilizables. El motivo común es falta de aprobación de grupo y de aislamiento documentado de prueba. PV = PlantVillage; TV = Tomato-Village. La pertenencia se cuenta por etiqueta: una relación humana positiva futura podría cambiar los grupos y conteos.

| Fuente | Etiqueta original | Elegibles acreditados | Pendientes | Reservados o cuarentena acreditados | Bloqueo principal |
| --- | --- | ---: | ---: | ---: | --- |
| PV | `Tomato_Bacterial_spot` | 0 | 2127 | 0 | Sin aprobación |
| PV | `Tomato_Early_blight` | 0 | 1000 | 0 | Sin aprobación |
| PV | `Tomato_Late_blight` | 0 | 1901 | 0 | Sin aprobación |
| PV | `Tomato_Leaf_Mold` | 0 | 952 | 0 | Sin aprobación |
| PV | `Tomato_Septoria_leaf_spot` | 0 | 1771 | 0 | Sin aprobación |
| PV | `Tomato_Spider_mites_Two_spotted_spider_mite` | 0 | 1676 | 0 | Sin aprobación |
| PV | `Tomato__Target_Spot` | 0 | 1404 | 0 | Sin aprobación |
| PV | `Tomato__Tomato_YellowLeaf__Curl_Virus` | 0 | 3208 | 0 | Sin aprobación |
| PV | `Tomato__Tomato_mosaic_virus` | 0 | 373 | 0 | Sin aprobación |
| PV | `Tomato_healthy` | 0 | 1585 | 0 | Sin aprobación |
| TV | `Early_blight` | 0 | 496 | 0 | Sin aprobación |
| TV | `Healthy` | 0 | 216 | 0 | Sin aprobación |
| TV | `Late_blight` | 0 | 904 | 0 | Sin aprobación |
| TV | `Leaf Miner` | 0 | 1024 | 0 | Sin aprobación |
| TV | `Magnesium Deficiency` | 0 | 936 | 0 | Sin aprobación |
| TV | `Nitrogen Deficiency` | 0 | 360 | 0 | Sin aprobación |
| TV | `Pottassium Deficiency` | 0 | 72 | 0 | Sin aprobación |
| TV | `Spotted Wilt Virus` | 0 | 517 | 0 | Sin aprobación |

Los 18 valores de pendiente suman 20.522. La presencia de cada etiqueta en el inventario y su cobertura en una simulación no prueban que exista un subconjunto autorizado de hasta 720 imágenes.

## Decisiones mínimas y siguiente acción

El responsable de datos debe localizar la exportación humana original y su evidencia, validarla contra las colas, reconciliarla con los informes y documentar las decisiones positivas, negativas y pendientes. Debe identificar reservas expresamente protegidas y el aislamiento de prueba futura; aprobar por grupo los estados de desarrollo, reserva, cuarentena o pendiente con responsable, fecha y evidencia; resolver los conflictos pertinentes o aplicar cuarentena documentada, sin usar grupos pendientes. Después debe verificar agregados de elegibilidad y cobertura de las 18 claves originales dentro del límite, conservando grupos completos. No se debe completar una clase con grupos excluidos.

Para la prueba desechable también se necesita un acta limitada que adopte las 18 claves originales, declare que toda imagen utilizada es desarrollo y nunca prueba independiente posterior, acepte riesgos residuales y autorice una única ejecución con configuración y trazabilidad. La [política de reservas](preliminary-data-reservation-policy.md) y el [plan de autorización](first-technical-training-authorization.md) exigen además las seis puertas B3C y autorización separada. El [selector](../ml/src/solanumia_ml/selection.py) exige la cola suministrada completa sin decisiones pendientes y aprobación de todos los grupos; no se puede omitir información para satisfacerlo. La [preparación](../ml/src/solanumia_ml/preparation.py) verifica manifiestos y evidencia declarada de completitud, pero no la demuestra por sí misma; ambos planes son no ejecutables. El entrenamiento permanece bloqueado en código. La compatibilidad de cualquier adaptación futura debe revisarse expresamente sin debilitar esos invariantes.

La evaluación científica definitiva requiere además una partición y protocolo propios, protección de prueba, soporte y aceptación de sus seis puertas según [B3C-5](b3c-final-authorization-criteria.md), y datos independientes apropiadamente documentados para afirmar independencia. La prueba técnica sólo comprobaría funcionamiento, sin precisión diagnóstica ni generalización. B3C-5 no autoriza entrenamiento por sí mismo; sus seis puertas y estados no se modifican aquí.

Conservar actas, versiones de manifiestos y colas, hashes existentes, decisiones y evidencias individuales, estados y exclusiones, conteos, revisión de código y riesgos. Una futura ejecución autorizada debe registrar exactamente los datos usados y sus relaciones conocidas. Esta revisión no selecciona fotografías ni genera particiones.
