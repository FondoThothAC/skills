#!/usr/bin/env python3
"""Bootstrap incremental de cimientos fuertes (pstack + EPCC + EGM) en un repo."""
import json
import os
import stat
import sys


def main() -> None:
    if len(sys.argv) < 2:
        print("Uso: python3 bootstrap.py <ruta_al_proyecto>")
        sys.exit(1)

    p = os.path.abspath(sys.argv[1])
    name = os.path.basename(p)

    has_pkg = os.path.exists(os.path.join(p, "package.json"))
    has_go = os.path.exists(os.path.join(p, "go.mod"))
    has_rust = os.path.exists(os.path.join(p, "Cargo.toml"))
    has_cmake = os.path.exists(os.path.join(p, "CMakeLists.txt"))

    stacks, checks = [], []
    if has_go:
        stacks.append("- **Go** (`go.mod`)")
        checks.append("- `gofmt -l . && go vet ./... && go test -race ./...`")
    if has_rust:
        stacks.append("- **Rust** (`Cargo.toml`)")
        checks.append("- `cargo fmt --check && cargo clippy -- -D warnings && cargo test`")
    if has_cmake:
        stacks.append("- **C / C++** (`CMakeLists.txt`)")
        checks.append("- `cmake --build build` (con `-Wall -Wextra`)")
    if has_pkg:
        stacks.append("- **Frontend / Node** (`package.json`)")
        checks.append("- `npm run lint` / `npx tsc --noEmit` / `npm run build`")
    if not stacks:
        stacks.append("- **Mixto / Monorepo**")
        checks.append("- Ejecutar checks en cada subproyecto modificado antes de hacer commit")

    agents_md = f"""# AGENTS.md — {name}

Compatible con **Antigravity**, **Claude Code / Desktop**, **OpenCode Desktop** (`opencode.json`) y **ChatGPT Desktop** (`CHATGPT.md`).

## 1. Flujo Obligatorio: EPCC + Sesiones Limpias
- **1 tarea = 1 sesión limpia:** Lee `TASKS.md`, elige **una sola tarea**, impleméntala, verifícala y haz commit antes de cerrar/limpiar la sesión.
- **Explore -> Plan -> Code -> Commit:** No edites código sin haber leído los archivos relevantes y definido el plan de la tarea.

## 2. Principios `pstack` (Cimientos Fuertes & Cero Slop)
- **Pirámide Invertida de Confianza:** Si un error se repite, no lo corrijas solo en el chat; empújalo a tipos estrictos, linters, tests o a este archivo.
- **Causa raíz y blast radius mínimo:** Arregla la causa raíz, no síntomas. Toca solo lo necesario.
- **TDD (`/tdd`) y `/unslop`:** Sin código muerto, sin `TODO`s olvidados, sin dependencias innecesarias y con tests que prueben el cambio real.
- **Regla de Oro:** Prohibido dar por terminada una tarea sin ejecutar los checks del stack y verlos pasar.

## 3. Gate de Revisión EGM (Antes de Commit en cambios críticos)
- Audita arquitectura, detalles de código y simplicidad con personas EGM (`egm-design`, `egm-codebase-details`, `egm-zoom-out`, `egm-implementation-readiness`).

## 4. Stack Detectado y Checks Deterministas
{chr(10).join(stacks)}

### Comandos de Verificación
{chr(10).join(checks)}
"""
    with open(os.path.join(p, "AGENTS.md"), "w") as f:
        f.write(agents_md)

    for alias in ("CLAUDE.md", "CHATGPT.md"):
        ap = os.path.join(p, alias)
        if os.path.lexists(ap):
            os.remove(ap)
        os.symlink("AGENTS.md", ap)

    with open(os.path.join(p, "opencode.json"), "w") as f:
        json.dump({"$schema": "https://opencode.ai/config.json", "instructions": ["AGENTS.md", "TASKS.md"]}, f, indent=2)

    claude_dir = os.path.join(p, ".claude")
    os.makedirs(claude_dir, exist_ok=True)
    claude_settings = {
        "hooks": {
            "PostToolUse": [{
                "matcher": "Edit|Write",
                "hooks": [{
                    "type": "command",
                    "command": "bash -c 'if command -v gofmt >/dev/null 2>&1 && ls *.go >/dev/null 2>&1; then gofmt -w .; fi; if [ -f Cargo.toml ] && command -v cargo >/dev/null 2>&1; then cargo fmt --quiet; fi'"
                }]
            }],
            "Stop": [{
                "hooks": [{
                    "type": "command",
                    "command": "bash -c 'echo \"[Hook Stop] EPCC: Verifica checks, actualiza TASKS.md y haz commit limpio antes de cerrar sesión.\"'"
                }]
            }]
        }
    }
    with open(os.path.join(claude_dir, "settings.json"), "w") as f:
        json.dump(claude_settings, f, indent=2)

    hook_path = os.path.join(p, ".git", "hooks", "pre-commit")
    if os.path.isdir(os.path.join(p, ".git")):
        os.makedirs(os.path.dirname(hook_path), exist_ok=True)
        pre_commit = """#!/usr/bin/env bash
set -euo pipefail
echo "[pre-commit] Ejecutando rieles deterministas..."
if [ -f "go.mod" ]; then
  UNFMT=$(gofmt -l .)
  if [ -n "$UNFMT" ]; then echo "$UNFMT"; exit 1; fi
  go vet ./...
  go test -race ./...
fi
if [ -f "Cargo.toml" ]; then
  cargo fmt --check
  cargo clippy -- -D warnings
  cargo test
fi
if [ -f "CMakeLists.txt" ] && [ -d "build" ]; then
  cmake --build build
fi
if [ -f "package.json" ]; then
  if grep -q '"lint"' package.json; then npm run lint; fi
  if grep -q '"typecheck"' package.json; then npm run typecheck; elif [ -f "tsconfig.json" ]; then npx tsc --noEmit; fi
fi
echo "[pre-commit] Todo en orden."
"""
        with open(hook_path, "w") as f:
            f.write(pre_commit)
        os.chmod(hook_path, os.stat(hook_path).st_mode | stat.S_IEXEC)

    tasks_path = os.path.join(p, "TASKS.md")
    if not os.path.exists(tasks_path):
        with open(tasks_path, "w") as f:
            f.write(f"# TASKS.md — {name}\n\nRegla: **1 tarea = 1 sesión limpia**.\n\n## Pendientes\n- [ ] Auditar build y tests actuales en limpio\n")

    print(f"OK: {name}")


if __name__ == "__main__":
    main()
