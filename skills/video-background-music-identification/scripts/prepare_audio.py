#!/usr/bin/env python3
"""Extract source audio and create an HPSS harmonic analysis layer."""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import subprocess
from pathlib import Path

import librosa
import soundfile as sf


def run(command: list[str]) -> None:
    subprocess.run(command, check=True)


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def require(program: str) -> None:
    if shutil.which(program) is None:
        raise SystemExit(f"Missing dependency: {program}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("input", type=Path, help="Input video or audio file")
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--analysis-rate", type=int, default=22050)
    parser.add_argument("--margin", type=float, default=8.0)
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args()

    require("ffmpeg")
    require("ffprobe")
    source = args.input.expanduser().resolve()
    if not source.is_file():
        raise SystemExit(f"Input not found: {source}")

    output = args.output_dir.expanduser().resolve()
    output.mkdir(parents=True, exist_ok=True)
    paths = {
        "wav": output / "full_audio.wav",
        "mp3": output / "full_audio.mp3",
        "harmonic_wav": output / "music_harmonic_hpss.wav",
        "harmonic_mp3": output / "music_harmonic_hpss.mp3",
        "manifest": output / "manifest.json",
    }
    if not args.force and any(path.exists() for path in paths.values()):
        raise SystemExit("Output exists; choose another directory or pass --force")

    probe = subprocess.run(
        ["ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", str(source)],
        check=True,
        capture_output=True,
        text=True,
    )
    overwrite = "-y" if args.force else "-n"
    run(["ffmpeg", overwrite, "-v", "error", "-i", str(source), "-vn", "-c:a", "pcm_s16le", "-ar", "44100", "-ac", "2", str(paths["wav"])])
    run(["ffmpeg", overwrite, "-v", "error", "-i", str(source), "-vn", "-c:a", "libmp3lame", "-q:a", "2", str(paths["mp3"])])

    audio, sample_rate = librosa.load(paths["wav"], sr=args.analysis_rate, mono=True)
    harmonic = librosa.effects.harmonic(audio, margin=args.margin)
    sf.write(paths["harmonic_wav"], harmonic, sample_rate, subtype="PCM_16")
    run(["ffmpeg", overwrite, "-v", "error", "-i", str(paths["harmonic_wav"]), "-c:a", "libmp3lame", "-q:a", "2", str(paths["harmonic_mp3"])])

    roles = {
        "full_audio.wav": "Untouched lossless extraction; contains all mixed layers.",
        "full_audio.mp3": "Untouched listening copy; contains all mixed layers.",
        "music_harmonic_hpss.wav": "HPSS harmonic-emphasized derivative for analysis.",
        "music_harmonic_hpss.mp3": "Listening copy of the HPSS harmonic derivative.",
    }
    manifest = {
        "source": {"path": str(source), "sha256": sha256(source), "ffprobe": json.loads(probe.stdout)},
        "processing": {"analysis_rate": sample_rate, "hpss_margin": args.margin},
        "files": {
            name: {"path": str(output / name), "sha256": sha256(output / name), "role": role}
            for name, role in roles.items()
        },
    }
    paths["manifest"].write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(paths["manifest"])


if __name__ == "__main__":
    main()
