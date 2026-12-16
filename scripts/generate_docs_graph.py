#!/usr/bin/env python3
"""Generador determinista (0 tokens) de Wiki, GraphML (yEd) y Vault de Obsidian al hacer commit."""

from __future__ import annotations

import argparse
import html
import os
from pathlib import Path

IGNORE_DIRS = {".git", "node_modules", "dist", "build", "target", ".venv", "__pycache__", "docs", ".claude"}
CODE_EXTS = {".go", ".rs", ".c", ".cpp", ".h", ".hpp", ".ts", ".tsx", ".js", ".jsx", ".py", ".php"}


def scan_repo(root: Path) -> tuple[list[str], list[tuple[str, str]]]:
    modules: set[str] = set()
    files: list[str] = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in sorted(dirnames) if d not in IGNORE_DIRS and not d.startswith(".")]
        rel_dir = Path(dirpath).relative_to(root)
        for fn in sorted(filenames):
            p = Path(dirpath) / fn
            if p.suffix in CODE_EXTS:
                rel_file = str(rel_dir / fn) if str(rel_dir) != "." else fn
                files.append(rel_file)
                mod = str(rel_dir.parts[0]) if rel_dir.parts else "root"
                modules.add(mod)
    edges: list[tuple[str, str]] = []
    for f in files:
        mod = Path(f).parts[0] if len(Path(f).parts) > 1 else "root"
        edges.append((mod, f))
    return sorted(modules), edges


def write_graphml(out_path: Path, project: str, modules: list[str], edges: list[tuple[str, str]]) -> None:
    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<graphml xmlns="http://graphml.graphdrawing.org/xmlns">',
        f'  <graph id="{html.escape(project)}" edgedefault="directed">',
    ]
    seen_nodes: set[str] = set()
    for m in modules:
        nid = f"mod:{m}"
        seen_nodes.add(nid)
        lines.append(f'    <node id="{html.escape(nid)}"/>')
    for idx, (src, dst) in enumerate(edges[:300]):
        sid, did = f"mod:{src}", f"file:{dst}"
        if did not in seen_nodes:
            seen_nodes.add(did)
            lines.append(f'    <node id="{html.escape(did)}"/>')
        lines.append(f'    <edge id="e{idx}" source="{html.escape(sid)}" target="{html.escape(did)}"/>')
    lines.append("  </graph>")
    lines.append("</graphml>")
    out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_obsidian_and_wiki(docs_dir: Path, project: str, modules: list[str], edges: list[tuple[str, str]]) -> None:
    wiki_dir = docs_dir / "wiki"
    obs_dir = docs_dir / "obsidian"
    wiki_dir.mkdir(parents=True, exist_ok=True)
    obs_dir.mkdir(parents=True, exist_ok=True)

    by_mod: dict[str, list[str]] = {m: [] for m in modules}
    for m, f in edges:
        by_mod.setdefault(m, []).append(f)

    wiki_lines = [f"# Wiki Técnica — {project}", "", "## Módulos Detectados", ""]
    obs_index = [f"# {project} — Mapa Obsidian", "", "[[architecture.graphml]]", "", "## Módulos", ""]
    for m in modules:
        wiki_lines.append(f"### `{m}` ({len(by_mod.get(m, []))} archivos)")
        for f in by_mod.get(m, [])[:30]:
            wiki_lines.append(f"- `{f}`")
        wiki_lines.append("")

        obs_index.append(f"- [[mod-{m}]]")
        mod_note = [f"# Módulo `{m}`", "", f"Proyecto: [[{project}]]", "", "## Archivos", ""]
        for f in by_mod.get(m, [])[:50]:
            mod_note.append(f"- `{f}`")
        (obs_dir / f"mod-{m}.md").write_text("\n".join(mod_note) + "\n", encoding="utf-8")

    (wiki_dir / "INDEX.md").write_text("\n".join(wiki_lines), encoding="utf-8")
    (obs_dir / f"{project}.md").write_text("\n".join(obs_index), encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description="Genera Wiki, GraphML y Obsidian (0 tokens)")
    parser.add_argument("project_dir", nargs="?", default=".", help="Ruta del proyecto")
    args = parser.parse_args()

    root = Path(args.project_dir).resolve()
    docs_dir = root / "docs"
    docs_dir.mkdir(parents=True, exist_ok=True)

    modules, edges = scan_repo(root)
    write_graphml(docs_dir / "architecture.graphml", root.name, modules, edges)
    write_obsidian_and_wiki(docs_dir, root.name, modules, edges)
    print(f"[docs-0-tokens] {root.name}: {len(modules)} módulos, {len(edges)} archivos -> docs/wiki, docs/obsidian, docs/architecture.graphml")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
