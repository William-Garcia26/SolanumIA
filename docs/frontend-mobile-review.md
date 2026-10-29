# Revisión de pantallas en celular

Revisión local realizada el 27 de octubre de 2026 sobre el frontend integrado.

## Comprobación en navegador

Se revisaron dashboard (`/dashboard`), resultados (`/dashboard/risks`),
reportes (`/dashboard/reports`) y perfil (`/dashboard/profile`) en un navegador
Chromium con los siguientes tamaños de ventana:

| Tamaño en píxeles | Estado revisado | Resultado |
| --- | --- | --- |
| 320 × 640 | Sin datos y con demostración | Sin desbordamiento horizontal en las cuatro pantallas. |
| 390 × 844 | Sin datos y con demostración | Sin desbordamiento horizontal en las cuatro pantallas. |
| 844 × 390 | Sin datos y con demostración | Contenido y navegación utilizables en horizontal. |
| 1280 × 800 | Con demostración | Navegación de escritorio y tarjetas sin desbordamiento horizontal. |

Para la demostración se utilizó una copia de `frontend/src/assets/hero.jpg`
con un nombre de 117 caracteres. La prueba usó el modo local de demostración.
Se comprobó que cada pantalla conserva un solo encabezado principal y que el
ancho de su contenido desplazable no supera el ancho disponible.

Se verificó además:

- Menú móvil cerrado ausente de la navegación con teclado; apertura, navegación
  entre las cuatro pantallas y cierre al cambiar al tamaño de escritorio.
- Diálogo de reportes con título y descripción accesibles, foco inicial en
  «Cerrar detalles», ciclo de Tab y Mayús+Tab dentro del diálogo, cierre con
  Escape y regreso del foco a «Ver detalles».
- Diálogo contenido en la altura disponible en horizontal, con desplazamiento
  vertical para alcanzar el botón de cierre.
- Búsqueda sin coincidencias y recuperación con «Limpiar filtros».
- Descarga real del TXT desde el navegador.

## Pruebas automatizadas

Desde `frontend/`:

```sh
npm run check
npm run lint
npm run test:run
npm run build
```

Las pruebas de componentes cubren estados sin datos y con demostración,
enlaces y acceso directo a las rutas, nombres largos, fechas, ausencia de
diagnósticos inventados, errores de vista previa y liberación de la URL de la
fotografía. También cubren búsqueda, restablecimiento de filtros, intervalos
de fechas inválidos, contenido y errores de exportación, y manejo del foco
en el menú y el diálogo.

Las pruebas con JSDOM verifican comportamiento y semántica, sin medir el diseño.
La revisión de tamaños se realizó en un navegador real con ventana adaptable;
quedan por comprobar Safari en iPhone y navegadores en dispositivos físicos.
