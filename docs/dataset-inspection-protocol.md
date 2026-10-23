# Protocolo de inspección y separación de datasets (B3A)

Este protocolo se aplica a PlantVillage y Tomato-Village después de obtener copias locales autorizadas. B3A no descarga imágenes, no establece clases definitivas y no crea particiones.

## Inventario reproducible

1. Registrar para cada fuente URL, identificador de publicación, versión disponible, licencia, fecha de adquisición, responsable y ubicación local ignorada por Git.
2. Ejecutar la inspección sin modificar las fotos. Conservar en el manifiesto las rutas relativas, etiqueta original, identificador de fuente, formato, dimensiones, modo, SHA-256 y huella de similitud.
3. Revisar manualmente la estructura encontrada, los archivos inválidos, etiquetas de cultivos excluidos y los grupos de hash idéntico. No inferir cantidades, enfermedades ni equivalencias antes de esta revisión.
4. Crear el catálogo de mapeos revisado. La clave de entrada es siempre `(source_id, original_label)`; una clase canónica compartida mantiene los dos identificadores de fuente.

## Prevención de fugas y errores científicos

- Detectar SHA-256 idénticos dentro de cada fuente y también al combinar manifiestos. Las copias idénticas se excluyen o se mantienen en el mismo grupo, nunca en conjuntos distintos.
- Usar las huellas de similitud únicamente para formar candidatos de casi duplicado. Validarlos visualmente y agruparlos antes de dividir; no asumir que dos fotografías similares sean la misma observación.
- Construir grupos de división con todos los duplicados confirmados, imágenes de la misma planta/sesión si esa información existe y variantes derivadas. Un grupo solo puede pertenecer a entrenamiento, validación o prueba.
- Fijar semilla, ratios, reglas de estratificación y versión/hash de manifiesto en el protocolo del experimento. La prueba queda aislada hasta la evaluación final; no se usa para ajustar arquitectura, umbrales ni calibración.
- No mezclar etiquetas por texto parecido. Cada equivalencia entre fuentes requiere revisión de etiqueta, definición fitopatológica y evidencia documentada. Conservar siempre `original_label` y `source_id` en toda tabla derivada.
- Conservar la procedencia como atributo obligatorio. Informar resultados por fuente, además del total combinado, para detectar sesgos de iluminación, fondo o captura.
- Dividir primero los originales y aplicar aumentos únicamente durante el entrenamiento. Ninguna versión aumentada, recortada, reescalada o normalizada de una imagen de entrenamiento puede pasar a validación o prueba.

## Pendiente tras la inspección real

Validar licencias y versiones, confirmar estructura y conteos, revisar archivos dañados y duplicados entre ambas fuentes, aprobar el catálogo canónico y definir la estrategia de grupos y partición. Solo entonces se podrá configurar procesamiento, aumentos y entrenamiento.
