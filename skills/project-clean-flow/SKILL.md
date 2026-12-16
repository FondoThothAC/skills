---
name: project-clean-flow
description: Limpia proyectos inconclusos y aplica cimientos deterministas (AGENTS.md, CLAUDE.md, GEMINI.md, CHATGPT.md, hooks y pre-commit) siguiendo 1 tarea = 1 sesión.
---

# Project Clean Flow

1. **Auditar estado actual**:
   - Ejecuta `git status` y verifica checks del stack (`npm run build`, `go vet ./...`, `php -l`).
   - Si hay cambios sueltos, respáldalos con `git stash push -m "backup-pre-cleanup"` antes de refactorizar.
2. **Inyectar cimientos**:
   - Usa `scripts/apply_project_base.py <ruta>` para generar `AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, `CHATGPT.md`, `.claude/settings.json` y `.git/hooks/pre-commit`.
3. **Flujo de sesiones limpias**:
   - Crea o actualiza `TASKS.md` con tareas atómicas (`1 tarea = 1 sesión`).
   - Nunca des por terminada una tarea sin ejecutar los checks declarados en `AGENTS.md`.
   - Aplica la *Pirámide Invertida*: cuando un error se repita, agrega una regla de lint, test o una línea en `AGENTS.md`.
