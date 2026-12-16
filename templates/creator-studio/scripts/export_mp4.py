#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = []
# ///
"""Ensambla corte limpio + gráficos cortos HyperFrames + SFX suaves de audio/sfx/ en out/<nombre>_final.mp4."""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser(description="Exportación final MP4 con FFmpeg (cortes + overlays + SFX suaves)")
    parser.add_argument("video", help="Video base (corte limpio o plan JSON)")
    parser.add_argument("--name", default=None, help="Nombre base de salida (default: stem del video)")
    parser.add_argument("--overlays", default=None, help="JSON opcional con overlays [{path, start, duration, x, y}]")
    parser.add_argument("--sfx", default=None, help="JSON opcional con sfx [{path, start, volume}] (default volume=0.18)")
    parser.add_argument("--out-dir", default="out", help="Carpeta de salida (default: out)")
    args = parser.parse_args()

    base_video = Path(args.video).resolve()
    if not base_video.exists():
        print(f"[!] No existe: {base_video}", file=sys.stderr)
        return 1

    out_name = args.name or base_video.stem.replace("_clean", "")
    out_dir = Path(args.out_dir).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    final_path = out_dir / f"{out_name}_final.mp4"

    overlays = json.loads(Path(args.overlays).read_text(encoding="utf-8")) if args.overlays else []
    sfx_list = json.loads(Path(args.sfx).read_text(encoding="utf-8")) if args.sfx else []

    if not overlays and not sfx_list:
        cmd = [
            "ffmpeg",
            "-y",
            "-i",
            str(base_video),
            "-c:v",
            "libx264",
            "-preset",
            "medium",
            "-crf",
            "18",
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            str(final_path),
        ]
        subprocess.run(cmd, check=True)
        print(f"[OK] Exportado MP4 final: {final_path}")
        return 0

    inputs = ["-i", str(base_video)]
    filters: list[str] = []
    v_label = "[0:v]"

    input_idx = 1
    for ov in overlays:
        inputs.extend(["-itsoffset", str(ov.get("start", 0)), "-i", ov["path"]])
        x = ov.get("x", "(W-w)/2")
        y = ov.get("y", "(H-h)/2")
        start = float(ov.get("start", 0))
        end = start + float(ov.get("duration", 3))
        next_v = f"[v{input_idx}]"
        filters.append(f"{v_label}[{input_idx}:v]overlay=x={x}:y={y}:enable='between(t,{start},{end})'{next_v}")
        v_label = next_v
        input_idx += 1

    audio_labels = ["[0:a]"]
    for sfx in sfx_list:
        inputs.extend(["-i", sfx["path"]])
        delay_ms = int(float(sfx.get("start", 0)) * 1000)
        vol = float(sfx.get("volume", 0.18))
        alabel = f"[a{input_idx}]"
        filters.append(f"[{input_idx}:a]volume={vol},adelay={delay_ms}|{delay_ms}{alabel}")
        audio_labels.append(alabel)
        input_idx += 1

    if len(audio_labels) > 1:
        filters.append(f"{''.join(audio_labels)}amix=inputs={len(audio_labels)}:duration=first:normalize=0[aout]")
        a_map = "[aout]"
    else:
        a_map = "0:a"

    cmd = ["ffmpeg", "-y", *inputs, "-filter_complex", ";".join(filters), "-map", v_label, "-map", a_map]
    cmd.extend(["-c:v", "libx264", "-preset", "medium", "-crf", "18", "-c:a", "aac", "-b:a", "192k", str(final_path)])
    subprocess.run(cmd, check=True)
    print(f"[OK] Exportado MP4 final: {final_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
