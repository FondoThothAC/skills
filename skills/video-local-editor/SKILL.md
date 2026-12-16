---
name: video-local-editor
description: Flujo local de edición de video (0 tokens) con uv, Whisper local, FFmpeg, HyperFrames, Final Cut FCPXML y Shotcut/OpenShot, respetando REGLA #1 (raw/ intocable) y PAUSA 1 / PAUSA 2.
---

# Local Video Editor (0 Tokens + 2 Pausas Obligatorias)

Lee siempre `AGENTS.md` del estudio antes de actuar.

## REGLA #1
**NUNCA modificar, mover ni recodificar archivos en `raw/`.**

## Etapa 1 — Corte limpio (`"Edita raw/<video>"`)
1. Ejecuta `uv run scripts/transcribe_local.py raw/<video>` (usa `mlx-whisper` en Apple Silicon o `faster-whisper` en Windows/Intel/Linux con `large-v3-turbo`).
2. Ejecuta `uv run scripts/clean_cuts.py raw/<video>` para autodetectar `16:9` vs `9:16` y generar `transcript/<nombre>_clean_plan.json` sin morder palabras.
3. **PAUSA 1**: Muestra el guion limpio y el resumen de cortes propuestos. **Detente** hasta que el usuario responda **`Aprobado`**.

## Etapa 2 — Edición visual y SFX (`"Agrega la edición"`)
1. Revisa el plan aprobado, `style/` y los sonidos en `audio/sfx/`.
2. Presenta una tabla de **Plan Visual** (`Tiempo`, `Orientación`, `Gráfico/Texto/Zoom`, `Assets/SFX`).
3. **PAUSA 2**: **Detente** y espera **`Aprobado`** antes de renderizar ningún gráfico o video final.

## Entrega tras PAUSA 2
Pregunta o sigue la indicación del usuario:
- **MP4 final**: `uv run scripts/export_mp4.py ...` -> `out/<nombre>_final.mp4` (HyperFrames solo para gráficos cortos o Shorts).
- **Final Cut Pro**: `uv run scripts/export_fcpxml.py ...` -> `xml/<nombre>.fcpxml`.
- **Shotcut / OpenShot**: `uv run scripts/export_opensource.py ...` -> `xml/<nombre>.mlt` / `.osp`.
