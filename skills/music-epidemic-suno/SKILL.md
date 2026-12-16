---
name: music-epidemic-suno
description: Busca música de fondo y SFX con licencia usando Epidemic Sound MCP, genera canciones/stems con Suno MCP, y obtiene SFX gratuitos de Pixabay, Mixkit y Freesound para audio/sfx/.
---

# Music, Background Audio & SFX Workflow

## 1. Música con Licencia (Epidemic Sound MCP)
- Endpoint remoto: `https://www.epidemicsound.com/a/mcp-service/mcp`
- Úsalo para buscar tracks por mood, BPM, género o duración y descargar versiones adaptadas al tiempo exacto del video.
- Guarda los archivos descargados dentro de `audio/sfx/` o `assets/music/`.

## 2. Generación Original con IA (Suno MCP)
- Endpoint remoto: `https://api.suno.com/mcp`
- Úsalo para crear música original, intros o stems instrumentales que luego puedas importar a REAPER, Ableton o Logic Pro.

## 3. SFX Gratuitos (0 Costo)
Cuando necesites efectos cortos (`whoosh`, `pop`, `click`, `riser`, `ambience`) y guardarlos en `audio/sfx/`:
- **Pixabay Sound Effects**: `https://pixabay.com/sound-effects/` (sin atribución obligatoria, ideal para YouTube/Reels).
- **Mixkit Free Sound Effects**: `https://mixkit.co/free-sound-effects/` (descarga directa MP3/WAV).
- **Freesound**: `https://freesound.org` (revisar licencia CC0 o CC-BY antes de publicar).

## 4. Mezcla en Video
Al usar `scripts/export_mp4.py`, aplica los SFX y música de fondo a volumen suave (`volume=0.15` a `0.22`) para no competir con la voz principal.
