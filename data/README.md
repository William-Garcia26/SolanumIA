# Gestión de datos

Fuentes previstas, aún no descargadas:

- PlantVillage: [Kaggle `emmarex/plantdisease`](https://www.kaggle.com/datasets/emmarex/plantdisease).
- Tomato-Village: [Kaggle `mamtag/tomato-village`](https://www.kaggle.com/datasets/mamtag/tomato-village).

Las fotos no se suben a GitHub. Cuando se autorice la descarga, se conservará cada archivo tal como se obtuvo bajo un directorio ignorado, por ejemplo `data/raw/plantvillage/` o `data/raw/tomato-village/`. Antes de transformar o dividir, se ejecutará la inspección de solo lectura de `ml` y se versionará únicamente el manifiesto JSON resultante en `data/manifests/`, junto con la versión/fecha de obtención, licencia y responsable validados en ese momento.

La inspección no inventa etiquetas: captura carpetas, etiquetas originales, formatos, dimensiones, archivos inválidos, SHA-256, duplicados exactos y huellas de similitud candidatas. El manifiesto lleva el identificador y URL de la fuente en cada registro. El filtrado de tomate conserva las etiquetas originales y registra cuáles rutas de otros cultivos se excluyeron.

`raw/`, `interim/`, `processed/` y `external/` están ignorados por Git. No se deben renombrar, descartar ni unificar clases durante la ingesta; el catálogo canónico solo se aprobará tras el inventario real.
