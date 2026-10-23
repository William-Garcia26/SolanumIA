---
version: alpha
colors:
  ink: "#183128"
  canopy: "#1F5B43"
  sprout: "#76A66A"
  soil: "#7A563A"
  paper: "#F7F8F2"
  mist: "#E4ECE0"
  alert: "#A63E2D"
typography:
  display:
    fontFamily: "Georgia, 'Times New Roman', serif"
  body:
    fontFamily: "Inter, ui-sans-serif, system-ui, sans-serif"
  utility:
    fontFamily: "'IBM Plex Mono', ui-monospace, monospace"
rounded:
  sm: "0.5rem"
  md: "1rem"
  lg: "1.5rem"
spacing:
  xs: "0.5rem"
  sm: "1rem"
  md: "1.5rem"
  lg: "2.5rem"
components:
  primaryAction:
    background: "canopy"
    foreground: "paper"
  statusPanel:
    background: "paper"
    border: "mist"
---

## Overview

SolanumIA es una herramienta de campo sobria y cercana para productores de tomate de Tisma. Su registro es de producto: debe priorizar lectura clara, prudencia cientifica y acciones comprensibles. La firma visual es una reticula de observacion inspirada en un cuaderno de cultivo: pequenas marcas de hoja y coordenadas dan estructura al contenido, sin representar una certeza diagnostica.

Evitar apariencias de laboratorio futurista, paneles de IA generica o imagenes que hagan parecer confirmada una enfermedad.

## Colors

Los tokens son la fuente visual declarada y se implementan como variables CSS en `frontend/src/styles/tokens.css`. `canopy` identifica acciones seguras; `alert` solo comunica errores. El fondo `paper` reduce brillo bajo luz exterior y `mist` separa informacion sin depender de sombras.

## Typography

La tipografia de pantalla usa serif con moderacion para vincular el producto al cuaderno agricola; el texto operativo usa una pila sans del sistema para lectura confiable. `utility` se reserva para etiquetas de contexto y no para parrafos.

## Layout

El contenido usa un ancho legible, margenes generosos y una reticula de dos columnas que se convierte en una sola columna en pantallas estrechas. Ninguna accion depende de hover. Se respeta `prefers-reduced-motion`.

## Elevation & Depth

Las superficies son planas. Bordes suaves y contraste tonal separan regiones; las sombras no son una fuente primaria de jerarquia.

## Shapes

Controles compactos usan `sm`; paneles de lectura `md`; el bloque introductorio usa `lg`. No usar pastillas como decoracion ni radios distintos sin un rol semantico.

## Components

La ruta de tokens es `DESIGN.md` -> `frontend/src/styles/tokens.css` -> componentes y paginas. El CSS es la fuente de ejecucion; este documento conserva valores y razonamiento. Acciones usan verbos claros; los estados de carga, error y vacio tienen componentes compartidos.

## Do's and Don'ts

- Comunicar que la deteccion futura sera preliminar y requiere validacion.
- Mantener foco visible, contraste suficiente y objetivos tactiles claros.
- No afirmar diagnosticos, precision ni disponibilidad de modelos antes de disponer de evidencia.
- No almacenar ni mostrar imagenes de cultivo sin una politica aprobada.
