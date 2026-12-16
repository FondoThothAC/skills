#!/usr/bin/env python3
"""Sincroniza mcp.manifest.json y skills/ hacia Antigravity, Claude Desktop, OpenCode y ChatGPT."""

from __future__ import annotations

import argparse
import json
import os
import shutil
import sys
from pathlib import Path
from typing import Any

ROOT_DIR = Path(__file__).resolve().parent.parent
MANIFEST_PATH = ROOT_DIR / "mcp.manifest.json"
SKILLS_SRC = ROOT_DIR / "skills"
ENV_PATH = ROOT_DIR / ".env"
MANAGED_MARKER = ".managed-by-ai-creator-kit.json"


def load_env(path: Path) -> dict[str, str]:
    env: dict[str, str] = dict(os.environ)
    if not path.exists():
        return env
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        k = k.strip()
        v = v.strip().strip('"').strip("'")
        if v:
            env[k] = v
    return env


def resolve_env_vars(value: str, env: dict[str, str]) -> tuple[str, bool]:
    """Reemplaza ${VAR} si existe en env; devuelve (resultado, completo)."""
    complete = True
    out = value
    start = 0
    while True:
        idx = out.find("${", start)
        if idx == -1:
            break
        end = out.find("}", idx + 2)
        if end == -1:
            break
        var_name = out[idx + 2 : end]
        var_val = env.get(var_name, "")
        if not var_val:
            complete = False
        out = out[:idx] + var_val + out[end + 1 :]
        start = idx + len(var_val)
    return out, complete


def is_app_installed(server_cfg: dict[str, Any], current_os: str, force_all: bool) -> bool:
    if force_all:
        return True
    detect = server_cfg.get("detect_app", {})
    paths = detect.get(current_os)
    if not paths:
        return True
    return any(Path(os.path.expandvars(os.path.expanduser(p))).exists() for p in paths)


def collect_servers(manifest: dict[str, Any], env: dict[str, str], force_all: bool) -> dict[str, dict[str, Any]]:
    current_os = sys.platform
    if current_os.startswith("linux"):
        current_os = "linux"

    selected: dict[str, dict[str, Any]] = {}
    for profile_name, profile in manifest.get("profiles", {}).items():
        for name, cfg in profile.get("servers", {}).items():
            if cfg.get("status") == "broken":
                print(f"  [skip] {name}: marcado broken ({cfg.get('notes', '')})")
                continue
            allowed_os = cfg.get("os", [])
            if allowed_os and current_os not in allowed_os:
                continue
            if not is_app_installed(cfg, current_os, force_all):
                print(f"  [skip] {name} ({profile_name}): app no detectada en {current_os} (usa --force-all-daws para forzar)")
                continue

            transport = cfg.get("transport", "stdio")
            entry: dict[str, Any] = {}
            if transport == "http":
                entry["url"] = cfg["url"]
                headers_env = cfg.get("headers_env", {})
                headers: dict[str, str] = {}
                for hk, hv in headers_env.items():
                    resolved, ok = resolve_env_vars(hv, env)
                    if ok:
                        headers[hk] = resolved
                if headers:
                    entry["headers"] = headers
            else:
                entry["command"] = cfg["command"]
                entry["args"] = cfg.get("args", [])

            selected[name] = entry
    return selected


def to_opencode_entry(entry: dict[str, Any]) -> dict[str, Any]:
    if "url" in entry:
        out: dict[str, Any] = {"type": "remote", "url": entry["url"], "enabled": True}
        if "headers" in entry:
            out["headers"] = entry["headers"]
        return out
    cmd = [entry["command"], *entry.get("args", [])]
    return {"type": "local", "command": cmd, "enabled": True}


def get_client_targets() -> dict[str, Path]:
    home = Path.home()
    sys_os = sys.platform
    targets: dict[str, Path] = {
        "antigravity": home / ".gemini" / "antigravity" / "mcp_config.json",
    }
    if sys_os == "darwin":
        targets["claude_desktop"] = home / "Library" / "Application Support" / "Claude" / "claude_desktop_config.json"
        targets["opencode"] = home / ".config" / "opencode" / "opencode.json"
    elif sys_os == "win32":
        appdata = Path(os.environ.get("APPDATA", home / "AppData" / "Roaming"))
        targets["claude_desktop"] = appdata / "Claude" / "claude_desktop_config.json"
        targets["opencode"] = appdata / "opencode" / "opencode.json"
    else:
        targets["claude_desktop"] = home / ".config" / "Claude" / "claude_desktop_config.json"
        targets["opencode"] = home / ".config" / "opencode" / "opencode.json"
    return targets


def merge_json_config(path: Path, key: str, new_entries: dict[str, Any], dry_run: bool) -> None:
    existing: dict[str, Any] = {}
    if path.exists():
        try:
            existing = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            print(f"  [!] JSON inválido en {path}; se respaldará antes de regenerar.")
            existing = {}

    section = existing.get(key)
    if not isinstance(section, dict):
        section = {}
    merged_section = dict(section)
    merged_section.update(new_entries)
    existing[key] = merged_section

    if dry_run:
        print(f"  [dry-run] Actualizaría {path} ({len(new_entries)} MCPs bajo '{key}')")
        return

    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        shutil.copy2(path, path.with_suffix(path.suffix + ".bak"))
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(existing, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    os.chmod(tmp, 0o600)
    os.replace(tmp, path)
    print(f"  [OK] Sincronizado {path}")


def sync_skills(dry_run: bool) -> None:
    home = Path.home()
    skill_dirs = [
        home / ".gemini" / "antigravity" / "skills",
        home / ".claude" / "skills",
        home / ".config" / "opencode" / "skills",
    ]
    skills: list[Path] = []
    for src_dir in (SKILLS_SRC, ROOT_DIR / ".agents" / "skills"):
        if src_dir.exists():
            skills.extend(p for p in src_dir.iterdir() if p.is_dir() and (p / "SKILL.md").exists())
    if not skills:
        return

    for dest_root in skill_dirs:
        if dry_run:
            print(f"  [dry-run] Copiaría {len(skills)} skills a {dest_root}")
            continue
        dest_root.mkdir(parents=True, exist_ok=True)
        for s in skills:
            target = dest_root / s.name
            marker = target / MANAGED_MARKER
            if target.exists():
                if not marker.exists():
                    print(f"  [skip] {target} existe y no es gestionado por ai-creator-kit (no se toca)")
                    continue
                shutil.rmtree(target)
            shutil.copytree(s, target)
            (target / MANAGED_MARKER).write_text("{\"managed_by\": \"ai-creator-kit\"}\n", encoding="utf-8")
        print(f"  [OK] {len(skills)} skills copiados a {dest_root}")


def export_chatgpt_connectors(servers: dict[str, dict[str, Any]], dry_run: bool) -> None:
    http_only = {k: {kk: vv for kk, vv in v.items() if kk != "headers"} for k, v in servers.items() if "url" in v}
    for k, v in servers.items():
        if "url" in v and "headers" in v:
            http_only[k]["headers_note"] = "Agrega tu token manualmente en ChatGPT Connectors (no se exporta)."
    export_path = ROOT_DIR / "exports" / "chatgpt-mcp-connectors.json"
    payload = {
        "note": "Importa estas URLs en ChatGPT Desktop / Connectors (MCP remoto HTTP).",
        "connectors": http_only,
    }
    if dry_run:
        print(f"  [dry-run] Exportaría {len(http_only)} conectores HTTP a {export_path}")
        return
    export_path.parent.mkdir(parents=True, exist_ok=True)
    export_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"  [OK] Exportado ChatGPT Connectors: {export_path}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Sincroniza MCPs y Skills de ai-creator-kit")
    parser.add_argument("--dry-run", action="store_true", help="No escribir archivos")
    parser.add_argument("--force-all-daws", action="store_true", help="Incluir MCPs de DAWs aunque no estén instalados localmente")
    args = parser.parse_args()

    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    env = load_env(ENV_PATH)

    print("[+] Evaluando servidores MCP compatibles...")
    servers = collect_servers(manifest, env, args.force_all_daws)

    targets = get_client_targets()
    merge_json_config(targets["antigravity"], "mcpServers", servers, args.dry_run)
    merge_json_config(targets["claude_desktop"], "mcpServers", servers, args.dry_run)

    opencode_servers = {k: to_opencode_entry(v) for k, v in servers.items()}
    merge_json_config(targets["opencode"], "mcp", opencode_servers, args.dry_run)

    export_chatgpt_connectors(servers, args.dry_run)
    sync_skills(args.dry_run)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
