# Gestion de datos

Fuentes previstas: PlantVillage (Kaggle `emmarex/plantdisease`) y Tomato-Village. Aun no hay datos locales.

Cuando se autorice su descarga, cada fuente debe registrar: URL/version, licencia, fecha de obtencion, checksum, estructura original, etiquetas originales, conteos observados y responsable. No se deben renombrar ni descartar clases durante la ingesta sin una decision trazable del protocolo.

`raw/`, `interim/`, `processed/` y `external/` estan ignorados por Git. Los manifiestos sin imagenes pueden vivir en `data/manifests/`.
