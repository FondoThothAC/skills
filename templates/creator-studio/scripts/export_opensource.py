#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = []
# ///
"""Exporta proyectos editables de código abierto: Shotcut (.mlt) y OpenShot (.osp) en xml/."""

from __future__ import annotations

import argparse
import json
import uuid
from pathlib import Path
from xml.sax.saxutils import escape


def export_shotcut_mlt(plan: dict, out_path: Path, fps: int = 30) -> None:
    source_path = Path(plan["source"]).resolve()
    meta = plan.get("meta", {"width": 1920, "height": 1080})
    segments = plan.get("keep_segments", [])

    producers: list[str] = []
    entries: list[str] = []
    for idx, seg in enumerate(segments):
        in_f = int(round(seg["start"] * fps))
        out_f = max(in_f + 1, int(round(seg["end"] * fps)) - 1)
        pid = f"producer_{idx}"
        producers.append(
            f'  <producer id="{pid}" in="{in_f}" out="{out_f}">\n'
            f'    <property name="resource">{escape(str(source_path))}</property>\n'
            f'  </producer>'
        )
        entries.append(f'    <entry producer="{pid}" in="{in_f}" out="{out_f}"/>')

    mlt = f"""<?xml version="1.0" encoding="utf-8"?>
<mlt LC_NUMERIC="C" version="7.0.0" title="{escape(source_path.stem)}">
  <profile description="Auto" width="{meta['width']}" height="{meta['height']}" progressive="1" frame_rate_num="{fps}" frame_rate_den="1"/>
{chr(10).join(producers)}
  <playlist id="playlist0">
{chr(10).join(entries)}
  </playlist>
  <tractor id="tractor0">
    <track producer="playlist0"/>
  </tractor>
</mlt>
"""
    out_path.write_text(mlt, encoding="utf-8")


def export_openshot_osp(plan: dict, out_path: Path, fps: int = 30) -> None:
    source_path = Path(plan["source"]).resolve()
    meta = plan.get("meta", {"width": 1920, "height": 1080})
    segments = plan.get("keep_segments", [])

    file_id = uuid.uuid4().hex[:8].upper()
    clips = []
    pos = 0.0
    for seg in segments:
        dur = round(max(0.05, seg["end"] - seg["start"]), 3)
        clips.append(
            {
                "id": uuid.uuid4().hex[:8].upper(),
                "file_id": file_id,
                "layer": 1000000,
                "position": round(pos, 3),
                "start": seg["start"],
                "end": seg["end"],
                "title": source_path.name,
            }
        )
        pos += dur

    osp = {
        "id": uuid.uuid4().hex[:8].upper(),
        "fps": {"num": fps, "den": 1},
        "width": meta["width"],
        "height": meta["height"],
        "files": [{"id": file_id, "path": str(source_path), "media_type": "video"}],
        "clips": clips,
        "layers": [{"id": uuid.uuid4().hex[:8].upper(), "number": 1000000, "y": 0, "label": "Video"}],
    }
    out_path.write_text(json.dumps(osp, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description="Exporta timeline editable para Shotcut (.mlt) o OpenShot (.osp)")
    parser.add_argument("plan", help="JSON del plan de cortes (transcript/<stem>_clean_plan.json)")
    parser.add_argument("--format", choices=["mlt", "osp", "both"], default="both", help="Formato open-source")
    parser.add_argument("--out-dir", default="xml", help="Carpeta destino (default: xml)")
    args = parser.parse_args()

    plan = json.loads(Path(args.plan).resolve().read_text(encoding="utf-8"))
    stem = Path(plan["source"]).stem
    out_dir = Path(args.out_dir).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    if args.format in ("mlt", "both"):
        mlt_path = out_dir / f"{stem}.mlt"
        export_shotcut_mlt(plan, mlt_path)
        print(f"[OK] Shotcut MLT exportado: {mlt_path}")
    if args.format in ("osp", "both"):
        osp_path = out_dir / f"{stem}.osp"
        export_openshot_osp(plan, osp_path)
        print(f"[OK] OpenShot OSP exportado: {osp_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
