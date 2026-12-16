#!/usr/bin/env python3
"""Instala herramientas locales (0 tokens) y repositorios externos para ai-creator-kit."""

from __future__ import annotations

import argparse
import os
import platform
import shutil
import subprocess
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
VENDOR_DIR = ROOT_DIR / "vendor"


def run(cmd: list[str], check: bool = False) -> int:
    print(f"  $ {' '.join(cmd)}")
    try:
        res = subprocess.run(cmd, check=check)
        return res.returncode
    except FileNotFoundError:
        print(f"  [!] Comando no encontrado: {cmd[0]}")
        return 127
    except subprocess.CalledProcessError as exc:
        print(f"  [!] Error ({exc.returncode}) ejecutando: {' '.join(cmd)}")
        return exc.returncode


def check_node_version() -> None:
    node = shutil.which("node")
    if not node:
        print("[!] Node.js no detectado (se requiere >= 22 para HyperFrames).")
        return
    out = subprocess.check_output([node, "-v"], text=True).strip()
    major = int(out.lstrip("v").split(".")[0])
    if major < 22:
        print(f"[!] Node.js {out} detectado; HyperFrames recomienda >= v22.")
    else:
        print(f"[OK] Node.js {out}")


def install_ytb_edit_kit(dry_run: bool) -> None:
    target = VENDOR_DIR / "ytb-edit-kit"
    if dry_run:
        print(f"[dry-run] Clonar/actualizar Mohcen56/ytb-edit-kit en {target}")
        return
    VENDOR_DIR.mkdir(parents=True, exist_ok=True)
    if (target / ".git").exists():
        print("[+] Actualizando vendor/ytb-edit-kit...")
        run(["git", "-C", str(target), "pull", "--ff-only"])
    else:
        print("[+] Clonando https://github.com/Mohcen56/ytb-edit-kit ...")
        run(["git", "clone", "--depth", "1", "https://github.com/Mohcen56/ytb-edit-kit.git", str(target)])


def install_hyperframes_and_remotion(dry_run: bool) -> None:
    npm = shutil.which("npm")
    npx = shutil.which("npx")
    if not npm or not npx:
        print("[!] npm/npx no disponibles; omitiendo HyperFrames CLI y skills.")
        return
    if dry_run:
        print("[dry-run] Instalar hyperframes CLI global y skills de heygen-com/hyperframes + remotion")
        return

    if not shutil.which("hyperframes"):
        print("[+] Instalando HyperFrames CLI globalmente...")
        run([npm, "install", "-g", "hyperframes"])
    else:
        print("[OK] HyperFrames CLI ya instalado.")

    print("[+] Sincronizando skills de HyperFrames (heygen-com/hyperframes)...")
    run([npx, "-y", "skills", "add", "heygen-com/hyperframes", "--yes"])


def install_local_whisper_and_ytdlp(dry_run: bool) -> None:
    uv = shutil.which("uv")
    if not uv:
        print("[!] uv no encontrado; omitiendo instalación de Whisper local y yt-dlp.")
        return

    sys_os = sys.platform
    arch = platform.machine().lower()
    is_apple_silicon = sys_os == "darwin" and ("arm" in arch or "aarch64" in arch)
    whisper_pkg = "mlx-whisper" if is_apple_silicon else "faster-whisper"

    if dry_run:
        print(f"[dry-run] uv tool install {whisper_pkg} (OS={sys_os}, arch={arch}) y yt-dlp")
        return

    print(f"[+] Instalando {whisper_pkg} con uv (0 tokens, modelo large-v3-turbo en ejecución)...")
    run([uv, "tool", "install", "--upgrade", whisper_pkg])

    print("[+] Instalando yt-dlp con uv (para YouTube Outliers local)...")
    run([uv, "tool", "install", "--upgrade", "yt-dlp"])


def main() -> int:
    parser = argparse.ArgumentParser(description="Instala dependencias externas de ai-creator-kit")
    parser.add_argument("--dry-run", action="store_true", help="Solo mostrar qué se instalaría")
    args = parser.parse_args()

    check_node_version()
    for tool in ("uv", "ffmpeg", "ffprobe", "git"):
        path = shutil.which(tool)
        print(f"[{'OK' if path else 'FALTA'}] {tool}: {path or 'no encontrado'}")

    install_ytb_edit_kit(args.dry_run)
    install_hyperframes_and_remotion(args.dry_run)
    install_local_whisper_and_ytdlp(args.dry_run)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
