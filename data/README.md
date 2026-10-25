# Gestión de datos

Fuentes aprobadas:

- PlantVillage: [Kaggle `emmarex/plantdisease`](https://www.kaggle.com/datasets/emmarex/plantdisease).
- Tomato-Village: [repositorio original `mamta-joshi-gehlot/Tomato-Village`](https://github.com/mamta-joshi-gehlot/Tomato-Village), variante `Variant-a(Multiclass Classification)`.

Las fotos no se suben a GitHub. Cuando se autorice la descarga, se conservará cada archivo tal como se obtuvo bajo un directorio ignorado, por ejemplo `data/raw/plantvillage/` o `data/raw/tomato_village/`. Antes de transformar o dividir, se ejecutará la inspección de solo lectura de `ml`. Los manifiestos detallados, con un registro por imagen, quedan locales en `data/manifests/`; los informes B3B ligeros y versionables quedan en `reports/`, junto con la versión/fecha de obtención, licencia y responsable validados en ese momento.

La inspección no inventa etiquetas: captura carpetas, etiquetas originales, formatos, dimensiones, archivos inválidos, SHA-256, duplicados exactos y huellas de similitud candidatas. El manifiesto lleva el identificador y URL de la fuente en cada registro. El filtrado de tomate conserva las etiquetas originales y registra cuáles rutas de otros cultivos se excluyeron.

`raw/`, `interim/`, `processed/` y `external/` están ignorados por Git. No se deben renombrar, descartar ni unificar clases durante la ingesta; el catálogo canónico solo se aprobará tras el inventario real.

## Estado B3B

El 2026-10-23 se obtuvo la variante multiclase de Tomato-Village bajo `data/raw/tomato_village/`, fijada al commit `dfc246014558293987b381c1edb49398d9f570ac`, y el ZIP local de PlantVillage bajo `data/raw/plantvillage/archive.zip`. El ZIP se conserva intacto y se extrae solo a `data/raw/plantvillage/PlantVillage/`; ambos directorios están ignorados por Git.

Para repetir la inspección local sin modificar las imágenes, ejecute desde la raíz del repositorio:

```powershell
& 'ml/.venv/Scripts/python.exe' 'ml/scripts/inspect_b3b_combined.py' --plant-root 'data/raw/plantvillage/PlantVillage' --tomato-root 'data/raw/tomato_village/Variant-a(Multiclass Classification)' --archive 'data/raw/plantvillage/archive.zip' --output-root .
```

El listado completo de candidatos de casi duplicado se mantiene localmente en `data/manifests/*_near_duplicate_candidates.full.csv` y se ignora para no versionar un archivo pesado. Los resúmenes y la muestra revisable sí quedan en `reports/`.

## Condiciones de licencia pendientes

- PlantVillage, distribución Kaggle `emmarex/plantdisease`: Kaggle indica `Unknown`; están pendientes de acreditar las condiciones para el uso previsto.
- Tomato-Village, variante multiclase del repositorio citado: todavía no se ha acreditado una licencia explícita para el uso previsto.

La identificación de estas fuentes no autoriza su uso para entrenamiento.
