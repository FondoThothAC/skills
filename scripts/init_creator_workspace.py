#!/usr/bin/env python3
"""Inicializa el espacio de trabajo creativo ('antigravity edits') con el flujo 0-tokens."""

from __future__ import annotations

import argparse
import os
import shutil
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
TMPL_DIR = ROOT_DIR / "templates" / "creator-studio"

FOLDERS = [
    "raw",
    "transcript",
    "assets",
    "audio/sfx",
    "style",
    "style/fonts",
    "style/icons",
    "style/gsap",
    "scripts",
    "plantillas/ffmpeg",
    "plantillas/hyperframes",
    "plantillas/remotion",
    "plantillas/shotcut",
    "plantillas/openshot",
    "xml",
    "out",
    "proyectos",
    "reels",
    "youtube",
]


def copy_if_missing(src: Path, dst: Path, dry_run: bool, overwrite: bool = False) -> None:
    if dst.exists() and not overwrite:
        print(f"  [skip] Ya existe: {dst}")
        return
    if dry_run:
        print(f"  [dry-run] Copiaría {src.name} -> {dst}")
        return
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)
    print(f"  [OK] {dst}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Crea el estudio local de video/audio ('antigravity edits')")
    parser.add_argument("target", nargs="?", default=str(Path.home() / "antigravity edits"), help="Ruta del estudio")
    parser.add_argument("--dry-run", action="store_true", help="Solo mostrar qué se crearía")
    parser.add_argument("--overwrite-scripts", action="store_true", help="Sobrescribir scripts y contratos")
    args = parser.parse_args()

    target = Path(args.target).expanduser().resolve()
    print(f"[+] Inicializando estudio creativo en: {target}")

    for folder in FOLDERS:
        p = target / folder
        if args.dry_run:
            print(f"  [dry-run] mkdir -p {p}")
        else:
            p.mkdir(parents=True, exist_ok=True)

    # Contratos multi-cliente
    contracts = {
        "AGENTS.md.tmpl": "AGENTS.md",
        "CLAUDE.md.tmpl": "CLAUDE.md",
        "GEMINI.md.tmpl": "GEMINI.md",
        "CHATGPT.md.tmpl": "CHATGPT.md",
    }
    for src_name, dst_name in contracts.items():
        copy_if_missing(TMPL_DIR / src_name, target / dst_name, args.dry_run, overwrite=args.overwrite_scripts)

    # Scripts base en scripts/
    scripts_src = TMPL_DIR / "scripts"
    if scripts_src.exists():
        for script_file in scripts_src.iterdir():
            if script_file.is_file():
                copy_if_missing(script_file, target / "scripts" / script_file.name, args.dry_run, overwrite=args.overwrite_scripts)

    # Guía inicial de style/
    style_readme = TMPL_DIR / "style" / "README.md"
    if style_readme.exists():
        copy_if_missing(style_readme, target / "style" / "README.md", args.dry_run, overwrite=args.overwrite_scripts)

    # Vincular ytb-edit-kit si existe en vendor/
    vendor_ytb = ROOT_DIR / "vendor" / "ytb-edit-kit"
    dest_ytb = target / "plantillas" / "hyperframes" / "ytb-edit-kit"
    if vendor_ytb.exists() and not dest_ytb.exists():
        if args.dry_run:
            print(f"  [dry-run] Copiaría ytb-edit-kit a {dest_ytb}")
        else:
            shutil.copytree(vendor_ytb, dest_ytb, ignore=shutil.ignore_patterns(".git", "node_modules"))
            print(f"  [OK] ytb-edit-kit disponible en {dest_ytb}")

    print("[OK] Estudio listo. REGLA #1: Nunca modifiques ni muevas archivos dentro de raw/.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
