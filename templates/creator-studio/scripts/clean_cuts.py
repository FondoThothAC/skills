#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = []
# ///
"""Detecta orientación (16:9 vs 9:16), analiza silencios sin morder palabras y propone/aplica cortes limpios."""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path


def probe_video(video_path: Path) -> dict:
    cmd = [
        "ffprobe",
        "-v",
        "quiet",
        "-print_format",
        "json",
        "-show_streams",
        "-show_format",
        str(video_path),
    ]
    data = json.loads(subprocess.check_output(cmd, text=True))
    vstream = next((s for s in data.get("streams", []) if s.get("codec_type") == "video"), {})
    width = int(vstream.get("width", 1920))
    height = int(vstream.get("height", 1080))
    duration = float(data.get("format", {}).get("duration", 0.0))
    orientation = "9:16" if height > width else "16:9"
    return {
        "width": width,
        "height": height,
        "duration": round(duration, 3),
        "orientation": orientation,
    }


def detect_silences(video_path: Path, noise_db: str, min_silence: float) -> list[tuple[float, float]]:
    cmd = [
        "ffmpeg",
        "-i",
        str(video_path),
        "-af",
        f"silencedetect=noise={noise_db}:d={min_silence}",
        "-f",
        "null",
        "-",
    ]
    proc = subprocess.run(cmd, stderr=subprocess.PIPE, stdout=subprocess.DEVNULL, text=True)
    silences: list[tuple[float, float]] = []
    cur_start: float | None = None
    for line in proc.stderr.splitlines():
        m_start = re.search(r"silence_start:\s*([0-9.]+)", line)
        m_end = re.search(r"silence_end:\s*([0-9.]+)", line)
        if m_start:
            cur_start = float(m_start.group(1))
        elif m_end and cur_start is not None:
            silences.append((cur_start, float(m_end.group(1))))
            cur_start = None
    return silences


def build_keep_segments(duration: float, silences: list[tuple[float, float]], pad_pre: float, pad_post: float) -> list[dict]:
    if not silences:
        return [{"start": 0.0, "end": round(duration, 3)}]

    keeps: list[dict] = []
    cursor = 0.0
    for s_start, s_end in silences:
        # Dejamos margen al final de la frase anterior y antes de la siguiente para no morder palabras
        seg_end = min(duration, s_start + pad_post)
        if seg_end - cursor > 0.25:
            keeps.append({"start": round(cursor, 3), "end": round(seg_end, 3)})
        cursor = max(0.0, s_end - pad_pre)

    if duration - cursor > 0.25:
        keeps.append({"start": round(cursor, 3), "end": round(duration, 3)})

    # Fusionar segmentos solapados o muy cercanos (< 0.15s)
    merged: list[dict] = []
    for seg in keeps:
        if merged and seg["start"] <= merged[-1]["end"] + 0.15:
            merged[-1]["end"] = max(merged[-1]["end"], seg["end"])
        else:
            merged.append(seg)
    return merged


def render_clean_cuts(video_path: Path, segments: list[dict], out_path: Path) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    filter_parts: list[str] = []
    concat_inputs: list[str] = []
    for idx, seg in enumerate(segments):
        s, e = seg["start"], seg["end"]
        filter_parts.append(f"[0:v]trim=start={s}:end={e},setpts=PTS-STARTPTS[v{idx}]")
        filter_parts.append(f"[0:a]atrim=start={s}:end={e},asetpts=PTS-STARTPTS[a{idx}]")
        concat_inputs.append(f"[v{idx}][a{idx}]")

    filter_complex = ";".join(filter_parts) + f";{''.join(concat_inputs)}concat=n={len(segments)}:v=1:a=1[outv][outa]"
    cmd = [
        "ffmpeg",
        "-y",
        "-i",
        str(video_path),
        "-filter_complex",
        filter_complex,
        "-map",
        "[outv]",
        "-map",
        "[outa]",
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
        str(out_path),
    ]
    subprocess.run(cmd, check=True)


def main() -> int:
    parser = argparse.ArgumentParser(description="Propone/ejecuta cortes limpios con FFmpeg sin morder palabras")
    parser.add_argument("video", help="Ruta al video original en raw/")
    parser.add_argument("--plan-out", default=None, help="Ruta JSON del plan de cortes (default: transcript/<stem>_clean_plan.json)")
    parser.add_argument("--noise-db", default="-35dB", help="Umbral de silencio (default: -35dB)")
    parser.add_argument("--min-silence", type=float, default=0.55, help="Duración mínima de silencio a cortar (s)")
    parser.add_argument("--pad-pre", type=float, default=0.12, help="Margen antes de palabra (s)")
    parser.add_argument("--pad-post", type=float, default=0.15, help="Margen después de palabra (s)")
    parser.add_argument("--render", action="store_true", help="Renderizar corte limpio en out/<stem>_clean.mp4 (solo tras PAUSA 1)")
    args = parser.parse_args()

    video_path = Path(args.video).resolve()
    if not video_path.exists():
        print(f"[!] No existe: {video_path}", file=sys.stderr)
        return 1

    info = probe_video(video_path)
    print(f"[OK] Orientación detectada: {info['orientation']} ({info['width']}x{info['height']}, {info['duration']}s)")

    silences = detect_silences(video_path, args.noise_db, args.min_silence)
    segments = build_keep_segments(info["duration"], silences, args.pad_pre, args.pad_post)

    plan_path = Path(args.plan_out) if args.plan_out else Path("transcript") / f"{video_path.stem}_clean_plan.json"
    plan_path.parent.mkdir(parents=True, exist_ok=True)
    plan = {
        "source": str(video_path),
        "meta": info,
        "silences_detected": len(silences),
        "keep_segments": segments,
    }
    plan_path.write_text(json.dumps(plan, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"[OK] Plan de cortes guardado en: {plan_path} ({len(segments)} segmentos)")

    if args.render:
        out_path = Path("out") / f"{video_path.stem}_clean.mp4"
        print(f"[+] Renderizando corte limpio en {out_path}...")
        render_clean_cuts(video_path, segments, out_path)
        print(f"[OK] Render listo: {out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
