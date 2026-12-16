---
name: video-hyperframes-remotion
description: Genera gráficos animados cortos, Shorts y escenas programáticas usando HyperFrames, ytb-edit-kit y Remotion junto con FFmpeg.
---

# Programmatic Video: HyperFrames + ytb-edit-kit + Remotion

## Cuándo usar cada herramienta
- **HyperFrames (`npx hyperframes`)**: Gráficos cortos, tarjetas, diagramas animados, intros y Shorts completos en HTML/CSS/GSAP (usando siempre fuentes, GSAP e iconos locales de `style/`).
- **`ytb-edit-kit` (`plantillas/hyperframes/ytb-edit-kit`)**: Edición guiada por transcripción/voiceover, storyboards y auto-revisión visual de frames.
- **Remotion (`npx remotion`)**: Componentes React/TypeScript reutilizables para series largas de datos o plantillas complejas.
- **FFmpeg (`scripts/export_mp4.py`)**: Ensamblado final de videos largos (nunca renderices un video largo de cámara completo dentro de HyperFrames; renderiza solo los gráficos cortos y únelos con FFmpeg).
