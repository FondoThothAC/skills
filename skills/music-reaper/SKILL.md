---
name: music-reaper
description: Controla REAPER DAW vía MCP (reaper-mcp / Reassist) en macOS, Windows y Linux para crear pistas, MIDI, FX, mezcla y renderizado.
---

# REAPER DAW Workflow (Multiplataforma)

- **Servidor MCP**: `uvx twelvetake-reaper-mcp` (también compatible con flujos tipo *Reassist* / ReaScript / OSC).
- **Requisitos en REAPER**:
  1. Tener instalado REAPER (Mac, Windows o Linux).
  2. Habilitar el bridge/ReaScript la primera vez (`uvx twelvetake-reaper-mcp --install-bridge` si aplica).
- **Flujo recomendado**:
  1. Importa stems de Suno o loops de Epidemic Sound en pistas separadas.
  2. Usa el agente para ajustar niveles, paneo, EQ/compresión y marcadores de sección.
  3. Exporta stems o mezcla estéreo hacia `assets/` o `audio/sfx/`.
