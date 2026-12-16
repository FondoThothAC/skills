# AI Creator & Dev Kit (`ai-creator-kit`)

Kit portable multiplataforma (**macOS**, **Windows** y **Linux**) para desplegar con un solo comando:
1. **Pilar 1 — Proyectos de Código Limpios**: Cimientos deterministas (`AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, `CHATGPT.md`, hooks de `.claude/settings.json` y `.git/hooks/pre-commit`) siguiendo *1 tarea = 1 sesión* y *Pirámide Invertida*.
2. **Pilar 2 — Producción Musical y SFX con MCPs**: **REAPER** (Mac/Win/Linux), **Ableton Live** (Mac/Win), **Logic Pro** (solo macOS), **Suno**, **Epidemic Sound MCP** y fuentes gratuitas (**Pixabay**, **Mixkit**, **Freesound**).
3. **Pilar 3 — Video Local (0 Tokens) & Generación Programática**:
   - **YouTube Outliers**: Investigación de videos ganadores (`OutlierKit MCP` + fallback local `yt-dlp`).
   - **Edición Local con `uv` + Whisper + FFmpeg**: `mlx-whisper` (Mac Apple Silicon) o `faster-whisper` (Windows / Mac Intel / Linux, modelo `large-v3-turbo`), limpieza de silencios/tomas repetidas sin tocar `raw/`, y contrato obligatorio de **2 Pausas Humanas** (`PAUSA 1` corte limpio -> `PAUSA 2` plan visual).
   - **Gráficos y Generación Automática**: **HyperFrames** + **`ytb-edit-kit`** + **Remotion**.
   - **Editores Open-Source & Pro**: Exportación a **Shotcut (`.mlt`)**, **OpenShot (`.osp`)**, **Final Cut Pro (`.fcpxml`)** y puente para **ChatCut Desktop**.

---

## Instalación Rápida en Cualquier PC

### macOS & Linux
```bash
git clone https://github.com/FondoThothAC/skills.git ai-creator-kit
cd ai-creator-kit
chmod +x install.sh
./install.sh
```

### Windows (PowerShell)
```powershell
git clone https://github.com/FondoThothAC/skills.git ai-creator-kit
cd ai-creator-kit
.\install.ps1
```

### Opciones útiles
- Solo inicializar un estudio de video (`antigravity edits`):
  ```bash
  python3 scripts/init_creator_workspace.py "/ruta/a/antigravity edits"
  ```
- Aplicar cimientos (`AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, `CHATGPT.md`, hooks) a tus proyectos de código:
  ```bash
  python3 scripts/apply_project_base.py "/ruta/a/tus/proyectos"
  ```
- Ver qué configurará sin modificar nada:
  ```bash
  python3 scripts/sync_configs.py --dry-run
  ```

---

## Clientes Soportados
- **Antigravity**: `~/.gemini/antigravity/mcp_config.json` + `~/.gemini/antigravity/skills/`
- **Claude Desktop / Claude Code**: `claude_desktop_config.json` + `CLAUDE.md` + `~/.claude/skills/`
- **OpenCode Desktop**: `opencode.json` + `AGENTS.md` + `~/.config/opencode/skills/`
- **ChatGPT Desktop**: Exporta `exports/chatgpt-mcp-connectors.json` + `CHATGPT.md`

---

## Variables Opcionales (`.env`)
Copia `.env.example` a `.env` si tienes llaves de API:
- `EPIDEMIC_SOUND_MCP_API_KEY`: Token personal de Epidemic Sound (o usa OAuth desde Claude/Cursor).
- `FREESOUND_API_KEY`: Opcional para búsquedas automatizadas en Freesound.

---

## Estado real de los MCPs (verificado 2026-12-15)
| MCP | Estado | Nota |
|---|---|---|
| `suno`, `epidemic-sound` | reachable | El endpoint responde 401: requiere sesión/API key. Funcionalidad no probada. |
| `outlierkit` | reachable | El endpoint responde. No probado. |
| `reaper-mcp`, `ableton-mcp` | experimental | El paquete existe en PyPI. Sin probar con la app. |
| `logic-pro-mcp` | experimental | Fijado al commit `ec9179f`. Sin probar con Logic. |
| `chatcut` | broken | `@chatcut/mcp-server` da 404 en npm; se excluye de la sincronización. |

Cada entrada de `mcp.manifest.json` lleva `status` y `notes`. Las versiones externas se fijan en `skills-lock.json` y en `scripts/install_external_kits.py`.
Limitación conocida: `export_fcpxml.py` pasa el test de estructura, pero no se ha abierto en Final Cut Pro.
