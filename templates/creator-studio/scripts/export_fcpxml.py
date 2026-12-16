#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = []
# ///
"""Exporta FCPXML 1.10 válido: spine con segmentos y overlays como connected clips anidados."""

from __future__ import annotations

import argparse
import json
from fractions import Fraction
from pathlib import Path
from xml.sax.saxutils import escape

FPS = 30


def t(seconds: float) -> str:
    """Tiempo racional alineado a frames: N/30s."""
    frames = round(Fraction(seconds).limit_denominator(1000) * FPS)
    return f"{frames * 1}/{FPS}s" if frames else "0s"


def build_xml(plan: dict, overlays: list[dict]) -> str:
    source_path = Path(plan["source"]).resolve()
    meta = plan.get("meta", {"width": 1920, "height": 1080, "duration": 60.0})
    segments = plan.get("keep_segments", [{"start": 0.0, "end": meta["duration"]}])

    resources = [
        f'<format id="r1" name="FFVideoFormat{meta["width"]}x{meta["height"]}p{FPS}" width="{meta["width"]}" height="{meta["height"]}" frameDuration="1/{FPS}s"/>',
        f'<asset id="r2" name="{escape(source_path.name)}" src="file://{escape(str(source_path))}" start="0s" duration="{t(meta["duration"])}" hasVideo="1" hasAudio="1" format="r1"/>',
    ]
    for i, ov in enumerate(overlays, start=3):
        ov_p = Path(ov["path"]).resolve()
        resources.append(
            f'<asset id="r{i}" name="{escape(ov_p.name)}" src="file://{escape(str(ov_p))}" start="0s" duration="{t(float(ov.get("duration", 3)))}" hasVideo="1" format="r1"/>'
        )

    # Cada overlay se ancla (connected clip) al segmento del spine que contiene su inicio en la línea de tiempo final
    spans = []
    offset = 0.0
    for seg in segments:
        dur = max(0.05, seg["end"] - seg["start"])
        spans.append((offset, offset + dur, seg))
        offset += dur
    total = offset

    children: dict[int, list[str]] = {i: [] for i in range(len(spans))}
    for i, ov in enumerate(overlays, start=3):
        ov_start = float(ov.get("start", 0.0))
        ov_dur = float(ov.get("duration", 3.0))
        idx = next((k for k, (a, b, _) in enumerate(spans) if a <= ov_start < b), len(spans) - 1)
        a, _, seg = spans[idx]
        parent_time = seg["start"] + max(0.0, ov_start - a)
        children[idx].append(
            f'<asset-clip ref="r{i}" lane="1" offset="{t(parent_time)}" name="{escape(ov.get("name", f"gfx_{i}"))}" duration="{t(ov_dur)}"/>'
        )

    spine = []
    for k, (a, b, seg) in enumerate(spans):
        inner = "".join(children[k])
        spine.append(
            f'<asset-clip ref="r2" offset="{t(a)}" name="{escape(source_path.stem)}" start="{t(seg["start"])}" duration="{t(b - a)}">{inner}</asset-clip>'
        )

    res_xml = "\n    ".join(resources)
    spine_xml = "\n            ".join(spine)
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE fcpxml>
<fcpxml version="1.10">
  <resources>
    {res_xml}
  </resources>
  <library>
    <event name="Antigravity Edits">
      <project name="{escape(source_path.stem)}">
        <sequence format="r1" duration="{t(total)}" tcStart="0s" tcFormat="NDF">
          <spine>
            {spine_xml}
          </spine>
        </sequence>
      </project>
    </event>
  </library>
</fcpxml>
"""


def main() -> int:
    parser = argparse.ArgumentParser(description="Genera .fcpxml para Final Cut Pro")
    parser.add_argument("plan", help="JSON de plan de cortes (transcript/<stem>_clean_plan.json)")
    parser.add_argument("--overlays", default=None, help="JSON opcional [{path, start, duration, name}]")
    parser.add_argument("--out", default=None, help="Salida .fcpxml (default: xml/<stem>.fcpxml)")
    args = parser.parse_args()

    plan = json.loads(Path(args.plan).read_text(encoding="utf-8"))
    overlays = json.loads(Path(args.overlays).read_text(encoding="utf-8")) if args.overlays else []
    out_path = Path(args.out) if args.out else Path("xml") / f"{Path(plan['source']).stem}.fcpxml"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(build_xml(plan, overlays), encoding="utf-8")
    print(f"[OK] FCPXML exportado: {out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
