# Auditoría visual local B3C

Esta herramienta del módulo ML genera un HTML local para revisar una muestra de candidatos B3B. No es parte del frontend, no inicia un servidor y no transmite fotos. Un candidato aHash sólo es una prioridad de revisión: **no es un duplicado confirmado**.

Con el entorno ya existente, genere una cola pequeña (50 por defecto) indicando las dos raíces locales autorizadas. Las rutas de cada fotografía se resuelven y validan dentro de su raíz antes de incorporarse al HTML.

```powershell
ml/.venv/Scripts/python ml/scripts/generate_visual_audit.py --manifest data/manifests/plantvillage_tomato_inspection.json --manifest data/manifests/tomato_village_inspection.json --candidates data/manifests/plantvillage_tomato_near_duplicate_candidates.full.csv --candidates data/manifests/tomato_village_near_duplicate_candidates.full.csv --candidates data/manifests/cross_source_near_duplicate_candidates.full.csv --source-root "plantvillage-emmarex-plantdisease=C:\ruta\PlantVillage" --source-root "tomato-village-mamta-joshi-gehlot-github=C:\ruta\Tomato-Village" --output reports/visual-audit/b3b-visual-audit.html --limit 50
```

Abra el HTML resultante directamente en el navegador. Es autocontenido: incorpora únicamente las fotos de la muestra como datos locales para no depender del acceso del navegador a `file:`; por ese motivo se mantiene deliberadamente pequeño. Cada tarjeta muestra las dos fotos, fuente, etiqueta original, ID estable `source_id:image_path`, SHA-256, aHash, distancia existente y riesgo. La selección es determinista: menor distancia aHash primero y, en empate, entre fuentes, cruce de particiones publicadas y misma fuente. No calcula similitudes nuevas.

Seleccione una decisión por par: `Duplicado confirmado`, `Fotografías relacionadas`, `Fotografías diferentes` o `Pendiente de revisión`; pulse **Descargar decisiones JSON**. El navegador descarga el archivo localmente: no hay persistencia automática ni se modifica el repositorio. Guárdelo fuera de Git (por ejemplo, `data/visual-audit-decisions-*.json`) y valídelo así:

```powershell
ml/.venv/Scripts/python ml/scripts/validate_visual_audit_decisions.py --decisions data/visual-audit-decisions-mia.json --manifest data/manifests/plantvillage_tomato_inspection.json --manifest data/manifests/tomato_village_inspection.json --candidates data/manifests/plantvillage_tomato_near_duplicate_candidates.full.csv --candidates data/manifests/tomato_village_near_duplicate_candidates.full.csv --candidates data/manifests/cross_source_near_duplicate_candidates.full.csv
```

El validador rechaza esquema, decisión, ID o pareja desconocidos, IDs cruzados y duplicados. Validar no incorpora grupos ni crea una partición: la interpretación científica, evidencia adicional de planta/sesión y aprobación del protocolo continúan pendientes.
