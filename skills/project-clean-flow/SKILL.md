---
name: project-clean-flow
description: Limpia proyectos inconclusos y aplica cimientos deterministas (AGENTS.md, CLAUDE.md, GEMINI.md, CHATGPT.md, opencode.json, TASKS.md, hooks y pre-commit) con flujo pstack + EPCC + EGM para Go, Rust, C/C++, Node/TS, PHP y Python.
---

# Project Clean Flow (`pstack` + EPCC + EGM)

1. **Auditar estado actual**:
   - Ejecuta `git status` y verifica checks del stack (`go vet`, `cargo clippy`, `cmake --build`, `npm run build`, `php -l`).
   - Si hay cambios sueltos, respáldalos con `git stash push -u -m "backup-pre-cleanup"` antes de refactorizar.
2. **Inyectar cimientos multi-agente**:
   - Usa `scripts/apply_project_base.py <ruta>` para generar `AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, `CHATGPT.md`, `opencode.json`, `TASKS.md`, `.claude/settings.json` y `.git/hooks/pre-commit`.
3. **Flujo EPCC + `pstack` + EGM**:
   - **1 tarea = 1 sesión limpia**: Elige una sola tarea atómica en `TASKS.md`.
   - **Explore -> Plan -> Code -> Commit**: No edites código sin leer contexto y planificar (`/plan` si toca >2 archivos).
   - **Causa raíz, TDD y `/unslop`**: Prohibido dejar código muerto o dar por terminada una tarea sin pasar todos los checks.
   - **Pirámide Invertida**: Si un error se repite, agrega una regla de lint, un test o una línea en `AGENTS.md`.
   - **Gate EGM**: Antes de hacer commit en cambios críticos, audita con `egm-design`, `egm-codebase-details`, `egm-zoom-out` y `egm-implementation-readiness`.
