# Arquitectura de SolanumIA — diseño B2A para revisión

> **Estado: propuesta de diseño; no implementada.** Este documento actualiza el
> alcance de B2A. No habilita rutas, no carga modelos, no crea una base de datos
> y no ejecuta migraciones.

## Objetivo y alcance confirmado

SolanumIA será un prototipo web público, responsivo y de apoyo a la detección
**preliminar** de enfermedades, plagas y deficiencias nutricionales en hojas de
tomate. No requiere registro, cuentas ni roles. Es una herramienta académica y
no sustituye una evaluación agronómica profesional.

La aplicación debe poder usarse desde computadoras, teléfonos y tabletas en
navegadores modernos. La demostración académica principal se realizará desde
una computadora, sin que ello cambie el contrato de la API para otros clientes.

El trabajo de datos y evaluación utilizará PlantVillage y Tomato-Village. Se
compararán MobileNetV2, EfficientNetB0 y ResNet50 bajo un protocolo común. El
catálogo publicado no podrá omitir una categoría de tomate verificada salvo que
un documento científico o el protocolo académico justifique explícitamente la
exclusión; la justificación deberá citar la evidencia, la versión de datos y el
impacto de la decisión.

## Arquitectura objetivo

```text
Navegador moderno (computadora, móvil o tableta)
                 |
                 | mismo contrato HTTP /api/v1
                 v
        FastAPI: validación y orquestación
                 |
                 v
      Puerto/adaptador de inferencia centralizado
                 |
                 +-- artefacto evaluado local y manifiesto de versión
                 |       (MobileNetV2 | EfficientNetB0 | ResNet50 seleccionado)
                 |
                 +-- PostgreSQL opcional, sólo ante necesidad aprobada

PlantVillage + Tomato-Village --> preparación reproducible --> entrenamiento,
comparación y evaluación --> artefactos y reportes versionados localmente
```

- `frontend` consume HTTP y presenta estados responsivos; no implementa reglas
  de inferencia ni dependencias de persistencia.
- `backend` expone FastAPI, valida archivos y centraliza la inferencia. Un
  cliente no carga ni elige pesos del modelo.
- `ml` prepara los datos, entrena y compara las tres arquitecturas, y produce
  artefactos, manifiestos y reportes reproducibles. No expone rutas HTTP.
- El adaptador de inferencia recibe un artefacto evaluado y su manifiesto. La
  respuesta identifica el artefacto que realmente participó; no se permiten
  respuestas pregrabadas, sustitutos ni resultados fabricados.
- Los datos y artefactos se preparan antes de la demostración y no se versionan
  en Git.

## Demostración local sin servicios externos

El perfil de demostración local debe ejecutar en la computadora de presentación
el frontend servido localmente, FastAPI y el artefacto de inferencia ya
preparado. Una vez preparado el entorno, procesar una fotografía no debe exigir
Internet, una API externa, almacenamiento externo ni una base de datos.

La ruta de una fotografía anónima es transitoria:

```text
fotografía -> validación local -> inferencia local -> respuesta HTTP -> descarte
```

No se conserva la imagen, el resultado ni una identidad de usuario por defecto.
Si se necesita almacenamiento temporal para la biblioteca de imágenes, deberá
estar en el equipo local, tener limpieza verificable y no convertirse en
persistencia de producto.

El perfil debe funcionar en CPU; una GPU puede mejorar el tiempo de respuesta,
pero no es un requisito ni una suposición de la presentación. La selección del
modelo para la demostración depende de resultados evaluados y de mediciones de
CPU, no de respuestas simuladas.

## Perfiles de configuración

La configuración se separará por finalidad y nunca mezclará secretos:

| Perfil | Finalidad | Dependencias permitidas durante inferencia |
| --- | --- | --- |
| `development` | Desarrollo y pruebas de integración locales | Servicios explícitamente configurados; no son requisito por defecto. |
| `demo-local` | Presentación reproducible en una computadora | Sólo procesos, artefactos y archivos locales preparados. Sin dependencia externa ni PostgreSQL. |
| `deployment` | Futuro despliegue administrado | Se define después de aprobar operación, seguridad, persistencia y observabilidad. |

Cada perfil deberá declarar como mínimo el origen permitido del cliente, la
ubicación local o administrada del artefacto, su manifiesto/versionado y si la
persistencia está habilitada. El perfil `demo-local` fallará de forma explícita
si falta el artefacto evaluado; no podrá degradarse a una respuesta ficticia.
Estos perfiles son una decisión de diseño: sus variables y cargadores concretos
no se añaden en esta revisión.

## Contrato único y disponibilidad

Todos los dispositivos llaman al mismo prefijo y contratos `/api/v1`. Las
diferencias de tamaño de pantalla, cámara o selección de archivo se resuelven
en el cliente; no cambian esquemas, taxonomía, semántica de errores ni el modelo
servido por la API. La inferencia es centralizada en FastAPI para que la versión
del artefacto y las validaciones sean consistentes.

El servicio debe devolver sólo un resultado derivado de la imagen recibida y
del artefacto cargado. Si no hay un artefacto disponible, si la imagen no es
válida o si no se puede concluir con el protocolo aprobado, debe devolver el
estado y error/no-conclusión del contrato, nunca un diagnóstico inventado.

## Persistencia

PostgreSQL se mantiene como una capacidad arquitectónica opcional, no como una
dependencia del análisis anónimo. Se habilitará únicamente mediante una
necesidad documentada —por ejemplo, una política aprobada de retención,
auditoría o administración de catálogos— y su diseño, privacidad y migración
serán revisados antes de activarse. La propuesta específica está en
`docs/database-design.md`.

## Compatibilidad y validación pendiente

La compatibilidad, el rendimiento y la operación sin conexión externa son
objetivos que requieren evidencia de pruebas; este diseño no afirma que ya se
hayan conseguido. Antes de aceptar B2A se debe ejecutar y registrar:

1. Pruebas de carga, envío y lectura de respuesta en navegadores modernos de
   computadora, Android y iOS, con tamaños de pantalla representativos.
2. Una demostración completa con la red externa deshabilitada después de
   preparar el entorno y los artefactos locales.
3. Mediciones de arranque, inferencia y memoria en CPU de la computadora de
   presentación, usando fotografías de prueba autorizadas y el modelo elegido.
4. Comparación reproducible de MobileNetV2, EfficientNetB0 y ResNet50 con
   PlantVillage y Tomato-Village, incluyendo cobertura de categorías, versión
   de datos y criterios de selección.
5. Revisión del inventario de categorías de tomate y de toda exclusión
   justificada científicamente.

Hasta completar esas pruebas no se deben prometer compatibilidad real,
rendimiento, precisión ni disponibilidad sin conexión.

## Diferencias con requisitos académicos y validación docente

El protocolo académico y el inventario formal de requisitos originales no están
incorporados en este repositorio. En consecuencia, B2A no declara cumplimiento
total ni atribuye al profesor decisiones que no se han recibido por escrito. La
siguiente comparación registra el alcance confirmado y los puntos que requieren
validación explícita del profesor antes de implementarse:

| Tema | Alcance B2A confirmado | Validación pendiente del profesor |
| --- | --- | --- |
| Acceso | Público, sin cuentas, registro, roles ni historial | Confirmar que sustituye cualquier requisito previo de identidad o seguimiento de usuario. |
| Fotografía y resultados | Procesamiento temporal; no se guardan por defecto | Confirmar si la investigación requiere retener imágenes o resultados y, de ser así, aprobar finalidad, privacidad y persistencia. |
| Demostración | Ejecución local preparada, inferencia real en CPU y sin dependencia externa | Confirmar el equipo objetivo, el escenario de prueba y los criterios aceptables de tiempo y memoria. |
| Modelos y datos | Comparación futura de MobileNetV2, EfficientNetB0 y ResNet50 con PlantVillage y Tomato-Village | Aprobar protocolo de evaluación, criterio de selección, inventario de clases y toda exclusión científicamente justificada. |
| Compatibilidad | Objetivo para PC, celular y tableta mediante navegadores modernos | Aprobar matriz de navegadores/dispositivos y evidencia mínima de prueba. |
| Persistencia y despliegue | PostgreSQL y `deployment` son futuros y opcionales | Confirmar si se requieren para la evaluación académica; B2A no los implementa. |

Estas decisiones delimitan el prototipo. No prueban que exista un modelo
entrenado, que se haya medido su desempeño o que la inferencia funcional ya
esté disponible.
