---
name: video-brand-style
description: Entrevista /grill-me para crear un Sistema de Diseño Visual propio y 100% offline dentro de style/ (fuentes locales, GSAP, iconos, 16:9 y 9:16 con márgenes seguros) y actualizar AGENTS.md.
---

# Brand Style System Setup (`/grill-me`)

Usa este flujo cuando el usuario quiera definir o actualizar la identidad visual en `style/`.

## Paso 1: Entrevista `/grill-me` (1 pregunta cerrada a la vez, con opción recomendada)
Pregunta en este orden, esperando respuesta tras cada pregunta:
1. **Paleta de colores**: fondo principal, color de acento fuerte, acento secundario y colores a evitar.
2. **Tipografía**: fuente principal, fuente para palabra clave destacada y fuente para etiquetas (descargar archivos `.ttf`/`.woff2` en `style/fonts/` para uso 100% offline).
3. **Dos estilos de fondo**: uno para gráficos conceptuales y otro para mostrar capturas de pantalla.
4. **Ritmo visual y estilo de subtítulos/tarjetas**: velocidad de entrada, tipo de tarjeta y estilo de subtítulo.

## Paso 2: Generar `style/` offline y plantillas duales
Con las respuestas:
1. Guarda `style/style-guide.json` y `style/brand.css`.
2. Descarga las fuentes elegidas en `style/fonts/`, GSAP en `style/gsap/` e iconos SVG base en `style/icons/`.
3. Crea plantillas base en `style/templates/16x9/` (YouTube) y `style/templates/9x16/` (Reels/Shorts/TikTok):
   - En `9:16`, apila gráficos de arriba hacia abajo, reduce palabras por tarjeta y aplica márgenes seguros (`top >= 150px`, `bottom >= 260px`, `right >= 120px`).
4. Actualiza `AGENTS.md` (y sus espejos `CLAUDE.md`, `GEMINI.md`, `CHATGPT.md`) para que cualquier gráfico futuro use `style/` en local y genere siempre ambas variantes (`16:9` y `9:16`).
