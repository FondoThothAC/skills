#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = []
# ///
"""Transcripción local (0 tokens) sin tocar raw/.

- macOS Apple Silicon: usa mlx-whisper (large-v3-turbo)
- Windows / macOS Intel / Linux: usa faster-whisper (large-v3-turbo, CUDA si existe o CPU int8)
"""

from __future__ import annotations

import argparse
import json
import platform
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


def is_apple_silicon() -> bool:
    arch = platform.machine().lower()
    return sys.platform == "darwin" and ("arm" in arch or "aarch64" in arch)


def extract_temp_audio(video_path: Path, wav_path: Path) -> None:
    cmd = [
        "ffmpeg",
        "-y",
        "-i",
        str(video_path),
        "-vn",
        "-ac",
        "1",
        "-ar",
        "16000",
        "-c:a",
        "pcm_s16le",
        str(wav_path),
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)


def format_srt_ts(sec: float) -> str:
    ms = int(round(max(0.0, sec) * 1000))
    h, rem = divmod(ms, 3_600_000)
    m, rem = divmod(rem, 60_000)
    s, ms = divmod(rem, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def run_mlx_whisper(wav_path: Path, model_name: str, language: str | None) -> dict:
    # Ejecuta mlx_whisper vía uv tool / módulo instalado
    py_code = """
import json, sys, mlx_whisper
wav, model, lang = sys.argv[1], sys.argv[2], (sys.argv[3] or None)
res = mlx_whisper.transcribe(wav, path_or_hf_repo=model, word_timestamps=True, language=lang)
print(json.dumps(res, ensure_ascii=False))
"""
    repo = "mlx-community/whisper-large-v3-turbo" if model_name == "large-v3-turbo" else model_name
    runner = shutil.which("mlx_whisper")
    python_exe = sys.executable
    if runner:
        # Si fue instalado con uv tool install mlx-whisper, su venv hermano tiene python
        venv_py = Path(runner).resolve().parent / "python"
        if venv_py.exists():
            python_exe = str(venv_py)
    out = subprocess.check_output([python_exe, "-c", py_code, str(wav_path), repo, language or ""], text=True)
    return json.loads(out)


def run_faster_whisper(wav_path: Path, model_name: str, language: str | None) -> dict:
    py_code = """
import json, sys
from faster_whisper import WhisperModel
wav, model_size, lang = sys.argv[1], sys.argv[2], (sys.argv[3] or None)
device = "cpu"
compute = "int8"
try:
    import ctranslate2
    if ctranslate2.get_cuda_device_count() > 0:
        device, compute = "cuda", "float16"
except Exception:
    pass
model = WhisperModel(model_size, device=device, compute_type=compute)
segs, info = model.transcribe(wav, word_timestamps=True, language=lang)
segments = []
full_text = []
for i, s in enumerate(segs):
    full_text.append(s.text.strip())
    words = [{"word": w.word, "start": round(w.start, 3), "end": round(w.end, 3), "probability": round(w.probability, 3)} for w in (s.words or [])]
    segments.append({"id": i, "start": round(s.start, 3), "end": round(s.end, 3), "text": s.text.strip(), "words": words})
print(json.dumps({"language": info.language, "text": " ".join(full_text), "segments": segments}, ensure_ascii=False))
"""
    out = subprocess.check_output(
        ["uv", "run", "--with", "faster-whisper", "python", "-c", py_code, str(wav_path), model_name, language or ""],
        text=True,
    )
    return json.loads(out)


def main() -> int:
    parser = argparse.ArgumentParser(description="Transcribe video de raw/ en local (0 tokens)")
    parser.add_argument("video", help="Ruta al video en raw/<video>")
    parser.add_argument("--out-dir", default="transcript", help="Carpeta de salida (default: transcript)")
    parser.add_argument("--model", default="large-v3-turbo", help="Modelo Whisper (default: large-v3-turbo)")
    parser.add_argument("--language", default=None, help="Código de idioma opcional (ej. es, en)")
    args = parser.parse_args()

    video_path = Path(args.video).resolve()
    if not video_path.exists():
        print(f"[!] No existe: {video_path}", file=sys.stderr)
        return 1

    out_dir = Path(args.out_dir).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    stem = video_path.stem

    with tempfile.TemporaryDirectory() as tmpdir:
        wav_path = Path(tmpdir) / f"{stem}_16k.wav"
        print(f"[+] Extrayendo audio temporal (raw/ intacto)...")
        extract_temp_audio(video_path, wav_path)

        backend = "mlx-whisper" if is_apple_silicon() else "faster-whisper"
        print(f"[+] Transcribiendo con {backend} ({args.model})...")
        if is_apple_silicon():
            try:
                result = run_mlx_whisper(wav_path, args.model, args.language)
            except Exception:
                print("[!] Fallback a faster-whisper...")
                result = run_faster_whisper(wav_path, args.model, args.language)
        else:
            result = run_faster_whisper(wav_path, args.model, args.language)

    json_out = out_dir / f"{stem}_transcript.json"
    srt_out = out_dir / f"{stem}_transcript.srt"

    json_out.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    srt_lines: list[str] = []
    for idx, seg in enumerate(result.get("segments", []), start=1):
        srt_lines.append(str(idx))
        srt_lines.append(f"{format_srt_ts(float(seg['start']))} --> {format_srt_ts(float(seg['end']))}")
        srt_lines.append(seg.get("text", "").strip())
        srt_lines.append("")
    srt_out.write_text("\n".join(srt_lines), encoding="utf-8")

    print(f"[OK] JSON con timestamps por palabra: {json_out}")
    print(f"[OK] SRT generado: {srt_out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
