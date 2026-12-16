---
name: strong-foundations
description: Instala cimientos deterministas (AGENTS.md, CLAUDE.md, CHATGPT.md, opencode.json, .claude/settings.json, .git/hooks/pre-commit y TASKS.md) con flujo pstack + EPCC + EGM para Go, C/C++, Rust y Node/TS.
---

# Strong Foundations (`pstack` + EPCC + EGM)

Skill incremental para dotar a cualquier repositorio de cimientos deterministas y compatibilidad multi-agente (**Antigravity**, **Claude Code/Desktop**, **OpenCode Desktop**, **ChatGPT Desktop**).

## Uso rápido
Ejecuta el script incluido desde la raíz del proyecto destino:

```bash
python3 skills/strong-foundations/scripts/bootstrap.py /ruta/al/proyecto
```

## Qué instala
1. **`AGENTS.md`** + symlinks **`CLAUDE.md`** y **`CHATGPT.md`**: Reglas de `pstack` (causa raíz, blast radius mínimo, `/tdd`, `/unslop`), ciclo **EPCC** (*Explore -> Plan -> Code -> Commit*), **1 tarea = 1 sesión limpia** y gate de revisión **EGM**.
2. **`opencode.json`**: Apunta `instructions` a `AGENTS.md` y `TASKS.md`.
3. **`.claude/settings.json`**: Hooks `PostToolUse` (auto-formato Go/Rust) y `Stop`.
4. **`.git/hooks/pre-commit`** (`+x`): Rieles deterministas para Go (`gofmt`, `go vet`, `go test -race`), Rust (`cargo fmt --check`, `cargo clippy -- -D warnings`, `cargo test`), C/C++ (`cmake --build build`) y Node/TS (`lint`, `tsc --noEmit`).
5. **`TASKS.md`**: Checklist incremental (no sobrescribe si ya existe).
