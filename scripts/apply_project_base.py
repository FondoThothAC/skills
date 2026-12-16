#!/usr/bin/env python3
"""Aplica cimientos deterministas (AGENTS.md, CLAUDE.md, GEMINI.md, CHATGPT.md, opencode.json, TASKS.md y hooks) a proyectos de código."""

from __future__ import annotations

import argparse
import shutil
import stat
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
TMPL_DIR = ROOT_DIR / "templates" / "project"


def detect_stack(project_dir: Path) -> dict[str, str]:
    stack_parts: list[str] = []
    checks: list[str] = []

    if (project_dir / "go.mod").exists() or any(project_dir.glob("*/go.mod")):
        stack_parts.append("Go API")
        checks.append("gofmt -l . && go vet ./... && go test -race ./...")
    if (project_dir / "Cargo.toml").exists():
        stack_parts.append("Rust")
        checks.append("cargo fmt --check && cargo clippy -- -D warnings && cargo test")
    if (project_dir / "CMakeLists.txt").exists():
        stack_parts.append("C / C++ (CMake)")
        checks.append("cmake --build build")
    if (project_dir / "package.json").exists():
        stack_parts.append("Node / TypeScript / Vite")
        checks.append("npm run lint / npx tsc --noEmit / npm run build (si existen)")
    if any(project_dir.glob("*.php")) or (project_dir / "composer.json").exists():
        stack_parts.append("PHP")
        checks.append("find . -name '*.php' -exec php -l {} +")
    if (project_dir / "pyproject.toml").exists() or (project_dir / "requirements.txt").exists():
        stack_parts.append("Python (uv)")
        checks.append("uv run pytest / python3 -m py_compile")

    return {
        "STACK": " + ".join(stack_parts) if stack_parts else "Proyecto General / Monorepo",
        "CHECKS": "\n".join(f"- `{c}`" for c in checks) if checks else "- Verificar build/tests antes de cerrar",
    }


def render_template(tmpl_path: Path, project_name: str, stack_info: dict[str, str]) -> str:
    text = tmpl_path.read_text(encoding="utf-8")
    return (
        text.replace("{{PROJECT_NAME}}", project_name)
        .replace("{{STACK}}", stack_info["STACK"])
        .replace("{{CHECKS}}", stack_info["CHECKS"])
    )


def apply_to_project(project_dir: Path, dry_run: bool, force: bool) -> None:
    if not project_dir.is_dir():
        return
    stack_info = detect_stack(project_dir)
    print(f"[+] Proyecto: {project_dir.name} ({stack_info['STACK']})")

    docs = {
        "AGENTS.md.tmpl": "AGENTS.md",
        "CLAUDE.md.tmpl": "CLAUDE.md",
        "GEMINI.md.tmpl": "GEMINI.md",
        "CHATGPT.md.tmpl": "CHATGPT.md",
    }
    for tmpl_name, out_name in docs.items():
        dst = project_dir / out_name
        if (dst.exists() or dst.is_symlink()) and not force:
            print(f"  [skip] {out_name} ya existe")
            continue
        if dry_run:
            print(f"  [dry-run] Crearía {dst}")
        else:
            if dst.is_symlink():
                dst.unlink()
            dst.write_text(render_template(TMPL_DIR / tmpl_name, project_dir.name, stack_info), encoding="utf-8")
            print(f"  [OK] {dst}")

    tasks_dst = project_dir / "TASKS.md"
    if not tasks_dst.exists():
        if dry_run:
            print(f"  [dry-run] Crearía {tasks_dst}")
        else:
            tasks_dst.write_text(render_template(TMPL_DIR / "TASKS.md.tmpl", project_dir.name, stack_info), encoding="utf-8")
            print(f"  [OK] {tasks_dst}")

    opencode_dst = project_dir / "opencode.json"
    if not opencode_dst.exists() or force:
        if dry_run:
            print(f"  [dry-run] Copiaría {opencode_dst}")
        else:
            shutil.copy2(TMPL_DIR / "opencode.json", opencode_dst)
            print(f"  [OK] {opencode_dst}")

    claude_settings_dst = project_dir / ".claude" / "settings.json"
    if not claude_settings_dst.exists() or force:
        if dry_run:
            print(f"  [dry-run] Copiaría {claude_settings_dst}")
        else:
            claude_settings_dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(TMPL_DIR / "claude-settings.json", claude_settings_dst)
            print(f"  [OK] {claude_settings_dst}")

    tool_dst = project_dir / ".agents" / "tools" / "generate_docs_graph.py"
    if dry_run:
        print(f"  [dry-run] Copiaría {tool_dst}")
    else:
        tool_dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT_DIR / "scripts" / "generate_docs_graph.py", tool_dst)
        print(f"  [OK] {tool_dst}")

    git_hooks_dir = project_dir / ".git" / "hooks"
    if git_hooks_dir.is_dir():
        pre_commit_dst = git_hooks_dir / "pre-commit"
        if pre_commit_dst.exists() and force and "ai-creator-kit" not in pre_commit_dst.read_text(errors="ignore"):
            backup = git_hooks_dir / "pre-commit.user"
            if not backup.exists() and not dry_run:
                shutil.copy2(pre_commit_dst, backup)
                print(f"  [backup] Hook previo guardado en {backup} (se encadena)")
        if not pre_commit_dst.exists() or force:
            if dry_run:
                print(f"  [dry-run] Instalaría hook {pre_commit_dst}")
            else:
                shutil.copy2(TMPL_DIR / "pre-commit.sh", pre_commit_dst)
                mode = pre_commit_dst.stat().st_mode
                pre_commit_dst.chmod(mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
                print(f"  [OK] {pre_commit_dst}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Aplica cimientos de agentes a un proyecto o carpeta de proyectos")
    parser.add_argument("target", help="Ruta del proyecto o carpeta contenedora de proyectos")
    parser.add_argument("--single", action="store_true", help="Tratar target como un único proyecto en lugar de carpeta padre")
    parser.add_argument("--dry-run", action="store_true", help="Solo mostrar qué cambiaría")
    parser.add_argument("--force", action="store_true", help="Sobrescribir archivos existentes")
    args = parser.parse_args()

    target = Path(args.target).expanduser().resolve()
    if not target.exists():
        print(f"[!] No existe: {target}")
        return 1

    markers = (".git", "package.json", "go.mod", "Cargo.toml", "CMakeLists.txt")
    if args.single or any((target / m).exists() for m in markers):
        apply_to_project(target, args.dry_run, args.force)
    else:
        for child in sorted(target.iterdir()):
            if child.is_dir() and not child.name.startswith(".") and not child.name.startswith("_") and "no_tocar" not in child.name.lower():
                if any((child / m).exists() for m in markers) or any(child.glob("*.php")):
                    apply_to_project(child, args.dry_run, args.force)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
