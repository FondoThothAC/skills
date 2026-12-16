---
name: youtube-outliers
description: Encuentra videos ganadores (Outliers) en YouTube usando OutlierKit MCP o yt-dlp local, extrae hooks, transcripciones y estructura guiones ganadores.
---

# YouTube Outlier Research (Videos Ganadores)

## Opción 1 — OutlierKit MCP
- Si `outlierkit` (`https://outlierkit.com/mcp`) está conectado, usa `outliers_search`, `channels_search` y `videos_transcript`.

## Opción 2 — Local 0 Tokens (`yt-dlp`)
Si no usas cuenta de pago, usa `yt-dlp` instalado vía `uv`:
```bash
yt-dlp --flat-playlist --dump-single-json "ytsearch20:<nicho>" > youtube/search.json
```
1. Calcula el **Outlier Score** comparando vistas del video frente al promedio del canal o ratio `vistas / suscriptores`.
2. Descarga subtítulos de los top 3 outliers sin descargar el video pesado:
   ```bash
   yt-dlp --write-auto-subs --skip-download --sub-format srt -o "youtube/%(id)s.%(ext)s" "<URL>"
   ```
3. Analiza:
   - **Hook (primeros 30s)** y promesa visual.
   - **Retención / ritmo de cortes**.
   - **Ángulo replicable** adaptado a tu marca (`brand/` + `scripts/`).
