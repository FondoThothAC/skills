#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
OS_NAME="$(uname -s)"
ARCH_NAME="$(uname -m)"

KIT_FLAGS=()
SYNC_FLAGS=()
for a in "$@"; do
  case "$a" in
    --minimal|--dry-run) KIT_FLAGS+=("$a"); SYNC_FLAGS+=("$a") ;;
    *) SYNC_FLAGS+=("$a") ;;
  esac
done
DRY=0; [[ " ${KIT_FLAGS[*]:-} " == *" --dry-run "* ]] && DRY=1

echo "=== ai-creator-kit Installer ($OS_NAME / $ARCH_NAME) ==="

ensure_pkg_mac() {
  local bin="$1"
  local formula="$2"
  if ! command -v "$bin" >/dev/null 2>&1; then
    if command -v brew >/dev/null 2>&1; then
      echo "[+] Instalando $formula con Homebrew..."
      brew install "$formula"
    else
      echo "[!] Falta '$bin' y no se encontró Homebrew. Instálalo manualmente: https://brew.sh"
    fi
  else
    echo "[OK] $bin encontrado: $(command -v "$bin")"
  fi
}

ensure_pkg_linux() {
  local bin="$1"
  local pkg="$2"
  if ! command -v "$bin" >/dev/null 2>&1; then
    echo "[!] Falta '$bin'. Instala el paquete '$pkg' con tu gestor (apt/dnf/pacman)."
  else
    echo "[OK] $bin encontrado: $(command -v "$bin")"
  fi
}

if [[ "$DRY" == 0 && " ${KIT_FLAGS[*]:-} " != *" --minimal "* ]]; then
if [[ "$OS_NAME" == "Darwin" ]]; then
  ensure_pkg_mac "uv" "uv"
  ensure_pkg_mac "ffmpeg" "ffmpeg"
  ensure_pkg_mac "node" "node"
elif [[ "$OS_NAME" == "Linux" ]]; then
  if ! command -v uv >/dev/null 2>&1; then
    echo "[+] Instalando uv..."
    curl -LsSf https://astral.sh/uv/install.sh | sh
    export PATH="$HOME/.local/bin:$PATH"
  fi
  ensure_pkg_linux "ffmpeg" "ffmpeg"
  ensure_pkg_linux "node" "nodejs"
fi
fi

echo "[+] Instalando kits externos (skills fijados por skills-lock.json, Whisper local, yt-dlp)..."
python3 "$ROOT_DIR/scripts/install_external_kits.py" ${KIT_FLAGS[@]+"${KIT_FLAGS[@]}"}

echo "[+] Sincronizando MCPs y Skills hacia Antigravity, Claude Desktop, OpenCode y ChatGPT..."
python3 "$ROOT_DIR/scripts/sync_configs.py" $( [[ "$DRY" == 1 ]] && echo --dry-run )

if [[ -n "${CREATOR_WORKSPACE:-}" ]]; then
  echo "[+] Inicializando estudio creativo en: $CREATOR_WORKSPACE"
  python3 "$ROOT_DIR/scripts/init_creator_workspace.py" "$CREATOR_WORKSPACE"
fi

echo "=== Instalación completada ==="
echo "Tip: Para inicializar tu carpeta 'antigravity edits', ejecuta:"
echo "  python3 \"$ROOT_DIR/scripts/init_creator_workspace.py\" \"\$HOME/antigravity edits\""
