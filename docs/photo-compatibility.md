# Compatibilidad de fotografias de la API

`POST /api/v1/diagnoses` acepta JPEG, PNG y WebP cuando extension, MIME y
firma binaria son coherentes. Aplica la orientacion EXIF antes de redimensionar,
convierte escala de grises y transparencias a RGB, y conserva pixeles 0-255.

El adaptador mantiene el redimensionado directo historico a 224 x 224. Esto
puede deformar la relacion de aspecto, pero sustituirlo por recorte o
letterboxing modificaria el comportamiento del artefacto experimental y exige
una decision cientifica explicita.

Los limites configurables son `IMAGE_MAX_BYTES` (10 MiB predeterminado),
`IMAGE_MAX_PIXELS` (20,000,000) e `IMAGE_MAX_DIMENSION` (20,000 por lado).
Se rechazan archivos corruptos, bombas de descompresion y formatos falsificados
antes de la inferencia.

HEIC/HEIF no se admite con la instalacion actual de Pillow. Requiere un
decodificador HEIF adicional aprobado y pruebas de seguridad; no se instala
automaticamente.
