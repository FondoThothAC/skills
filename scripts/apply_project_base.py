#!/usr/bin/env python3
"""Aplica cimientos deterministas (AGENTS.md, CLAUDE.md, GEMINI.md, CHATGPT.md y hooks) a proyectos de código."""

from __future__ import annotations

import argparse
import os
import shutil
import stat
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
TMPL_DIR = ROOT_DIR / "templates" / "project"


def detect_stack(project_dir: Path) -> dict[str, str]:
    stack_parts: list[str] = []
    checks: list[str] = []

    if (project_dir / "package.json").exists():
        stack_parts.append("Node / TypeScript / Vite")
        checks.append("npm run build / npx tsc --noEmit / npm run lint (si existen)")
    if (project_dir / "go.mod").exists() or any(project_dir.glob("*/go.mod")):
        stack_parts.append("Go API")
        checks.append("gofmt -l . && go vet ./... && go test ./...")
    if any(project_dir.glob("*.php")) or (project_dir / "composer.json").exists():
        stack_parts.append("PHP")
        checks.append("find . -name '*.php' -exec php -l {} +")
    if (project_dir / "pyproject.toml").exists() or (project_dir / "requirements.txt").exists():
        stack_parts.append("Python (uv)")
        checks.append("uv run pytest / python3 -m py_compile")

    return {
        "STACK": " + ".join(stack_parts) if stack_parts else "Proyecto General",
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
        if dst.exists() and not force:
            print(f"  [skip] {out_name} ya existe")
            continue
        if dry_run:
            print(f"  [dry-run] Crearía {dst}")
        else:
            dst.write_text(render_template(TMPL_DIR / tmpl_name, project_dir.name, stack_info), encoding="utf-8")
            print(f"  [OK] {dst}")

    claude_settings_dst = project_dir / ".claude" / "settings.json"
    if not claude_settings_dst.exists() or force:
        if dry_run:
            print(f"  [dry-run] Copiaría {claude_settings_dst}")
        else:
            claude_settings_dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(TMPL_DIR / "claude-settings.json", claude_settings_dst)
            print(f"  [OK] {claude_settings_dst}")

    git_hooks_dir = project_dir / ".git" / "hooks"
    if git_hooks_dir.is_dir():
        pre_commit_dst = git_hooks_dir / "pre-commit"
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

    if args.single or (target / ".git").exists() or (target / "package.json").exists() or (target / "go.mod").exists():
        apply_to_project(target, args.dry_run, args.force)
    else:
        for child in sorted(target.iterdir()):
            if child.is_dir() and not child.name.startswith(".") and not child.name.startswith("_") and "no_tocar" not in child.name.lower():
                if (child / ".git").exists() or (child / "package.json").exists() or (child / "go.mod").exists() or any(child.glob("*.php")):
                    apply_to_project(child, args.dry_run, args.force)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
