# Reconciliación de decisiones de auditoría visual

**Resultado:** los 50 registros del archivo facilitado pasan la validación estructural y de referencias; esto no autoriza selección ni entrenamiento. Se leyó `C:/Users/Will/Downloads/solanumia-visual-audit-decisions.json` directamente, sin modificarlo ni copiarlo al repositorio. El archivo declara `schema_version: 1` y contiene 65 identificadores de fotografía distintos.

| Resultado para los 50 registros | Cantidad |
| --- | ---: |
| `fotografias_diferentes` | 2 |
| `pendiente_de_revision` | 48 |
| `duplicado_confirmado` o `fotografias_relacionadas` | 0 |
| Candidatos desconocidos, extremos no coincidentes o valores no permitidos | 0 |
| IDs duplicados o pares repetidos sin considerar el orden | 0 |
| Negativas con SHA-256 iguales ya registrados | 0 |

El validador existente `ml/scripts/validate_visual_audit_decisions.py` contrastó cada ID y sus extremos con los dos manifiestos B3B y las tres colas completas de candidatos existentes: aceptó 50 registros. Todos tienen distancia aHash existente 0, incluidas las dos negativas; esa señal no demuestra identidad y no contradice por sí sola una revisión negativa. No se detectaron contradicciones entre registros ni entre las negativas y los hashes exactos registrados. No se recalcularon hashes ni se abrieron fotografías. La validación comprueba estructura y correspondencia, no la calidad científica de la revisión.

El JSON sólo contiene versión y decisiones con IDs y valores: no aporta revisor, fecha ni justificación individual. En consecuencia las dos negativas son decisiones recuperadas y técnicamente válidas, pero falta su evidencia humana trazable para satisfacer los contratos de reservas y selección. Los 48 pendientes no son decisiones negativas ni autorizaciones. No hay una decisión en este archivo para los demás candidatos; no se infiere su estado de revisión.

## Relación con evidencia anterior

El [piloto pHash](../reports/b3c_phash_pilot.md) describe una exportación de **25** decisiones validadas: dos negativas y 23 pendientes, sobre 41 fotografías; además describe una **muestra de 50 pares** para el piloto. El archivo recuperado contiene 50 decisiones, dos negativas y 48 pendientes, sobre 65 fotografías. Por tanto no es la exportación de 25 descrita tal como figura en el informe. La muestra de 50 del piloto y esta exportación de 50 no deben asumirse idénticas: el informe agregado no permite comprobar la identidad ni el solapamiento de pares, ni que las dos negativas sean las mismas. Recuperar la exportación de 25 y su evidencia si se necesita esa reconciliación. La auditoría anterior sin exportación validada refleja otra etapa; no modifica los resultados posteriores.

## Próxima acción

El responsable debe aportar o registrar revisor, fecha y evidencia de las dos negativas, validar esa evidencia y revisar los 48 pendientes según corresponda, así como cualquier otro candidato pertinente. Mantener reservas y grupos pendientes protegidos; no interpretar esta exportación como aprobación de grupo. Los requisitos y bloqueos de [elegibilidad](first-training-eligibility-review.md), las seis puertas B3C y la autorización separada permanecen vigentes. El selector exige decisiones resueltas para toda la cola suministrada y evidencia por decisión; esta exportación parcial no satisface esa condición.

Validación realizada: ejecutado el validador sobre los 50 registros y `ml/.venv/Scripts/python.exe -m pytest ml/tests/test_visual_audit.py -q -p no:cacheprovider` (5 pruebas aprobadas). No se modificó código ni se ejecutó TensorFlow.
