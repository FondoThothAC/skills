#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = []
# ///
"""Exporta un proyecto FCPXML básico (capas: clip original + gráficos) en xml/ para Final Cut Pro."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from xml.sax.saxutils import escape


def main() -> int:
    parser = argparse.ArgumentParser(description="Genera archivo .fcpxml básico para Final Cut Pro")
    parser.add_argument("plan", help="JSON de plan de cortes (transcript/<stem>_clean_plan.json)")
    parser.add_argument("--overlays", default=None, help="JSON opcional con gráficos [{path, start, duration, name}]")
    parser.add_argument("--out", default=None, help="Ruta de salida .fcpxml (default: xml/<stem>.fcpxml)")
    args = parser.parse_args()

    plan_path = Path(args.plan).resolve()
    plan = json.loads(plan_path.read_text(encoding="utf-8"))
    source_path = Path(plan["source"]).resolve()
    meta = plan.get("meta", {"width": 1920, "height": 1080, "duration": 60.0})
    segments = plan.get("keep_segments", [{"start": 0.0, "end": meta["duration"]}])
    overlays = json.loads(Path(args.overlays).read_text(encoding="utf-8")) if args.overlays else []

    out_path = Path(args.out) if args.out else Path("xml") / f"{source_path.stem}.fcpxml"
    out_path.parent.mkdir(parents=True, exist_ok=True)

    fps = 30
    total_dur = sum(max(0.0, s["end"] - s["start"]) for s in segments)

    resources = [
        f'<format id="r1" name="FFVideoFormat{meta["width"]}x{meta["height"]}p{fps}" width="{meta["width"]}" height="{meta["height"]}" frameDuration="1/{fps}s"/>',
        f'<asset id="r2" name="{escape(source_path.name)}" src="file://{escape(str(source_path))}" start="0s" duration="{meta["duration"]}s" hasVideo="1" hasAudio="1" format="r1"/>',
    ]
    for i, ov in enumerate(overlays, start=3):
        ov_p = Path(ov["path"]).resolve()
        resources.append(
            f'<asset id="r{i}" name="{escape(ov_p.name)}" src="file://{escape(str(ov_p))}" start="0s" duration="{ov.get("duration", 3)}s" hasVideo="1" format="r1"/>'
        )

    spine_clips: list[str] = []
    offset = 0.0
    for seg in segments:
        dur = round(max(0.05, seg["end"] - seg["start"]), 3)
        spine_clips.append(
            f'<asset-clip ref="r2" offset="{offset:.3f}s" name="{escape(source_path.stem)}" start="{seg["start"]:.3f}s" duration="{dur:.3f}s"/>'
        )
        offset += dur

    overlay_clips: list[str] = []
    for i, ov in enumerate(overlays, start=3):
        ov_start = float(ov.get("start", 0.0))
        ov_dur = float(ov.get("duration", 3.0))
        overlay_clips.append(
            f'<asset-clip ref="r{i}" lane="1" offset="{ov_start:.3f}s" name="{escape(ov.get("name", f"gfx_{i}"))}" duration="{ov_dur:.3f}s"/>'
        )

    resources_xml = "\n    ".join(resources)
    spine_xml = "\n            ".join(spine_clips)
    overlay_xml = "\n            ".join(overlay_clips)

    xml_content = f"""<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE fcpxml>
<fcpxml version="1.10">
  <resources>
    {resources_xml}
  </resources>
  <library>
    <event name="Antigravity Edits">
      <project name="{escape(source_path.stem)}">
        <sequence format="r1" duration="{total_dur:.3f}s">
          <spine>
            {spine_xml}
            {overlay_xml}
          </spine>
        </sequence>
      </project>
    </event>
  </library>
</fcpxml>
"""
    out_path.write_text(xml_content, encoding="utf-8")
    print(f"[OK] FCPXML exportado: {out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
