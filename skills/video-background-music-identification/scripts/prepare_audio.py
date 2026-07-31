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
    parser.add_argument("--start", type=float, default=0.0, help="Start time in seconds")
    parser.add_argument("--duration", type=float, help="Maximum clip duration in seconds")
    parser.add_argument("--analysis-rate", type=int, default=22050)
    parser.add_argument("--margin", type=float, default=8.0)
    parser.add_argument(
        "--include-paths",
        action="store_true",
        help="Include absolute local paths in manifest.json; disabled by default for privacy.",
    )
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args()

    if args.start < 0:
        raise SystemExit("--start must be zero or greater")
    if args.duration is not None and args.duration <= 0:
        raise SystemExit("--duration must be greater than zero")
    if args.analysis_rate <= 0:
        raise SystemExit("--analysis-rate must be greater than zero")
    if args.margin <= 0:
        raise SystemExit("--margin must be greater than zero")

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

    probe_result = subprocess.run(
        ["ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", str(source)],
        check=True,
        capture_output=True,
        text=True,
    )
    probe = json.loads(probe_result.stdout)
    if not args.include_paths:
        probe.get("format", {}).pop("filename", None)

    overwrite = "-y" if args.force else "-n"
    input_args = ["-ss", str(args.start)] if args.start else []
    input_args += ["-i", str(source)]
    if args.duration is not None:
        input_args += ["-t", str(args.duration)]
    run(["ffmpeg", overwrite, "-v", "error", *input_args, "-vn", "-c:a", "pcm_s16le", "-ar", "44100", "-ac", "2", str(paths["wav"])])
    run(["ffmpeg", overwrite, "-v", "error", *input_args, "-vn", "-c:a", "libmp3lame", "-q:a", "2", str(paths["mp3"])])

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
    source_record = {"name": source.name, "sha256": sha256(source), "ffprobe": probe}
    if args.include_paths:
        source_record["path"] = str(source)
    files = {}
    for name, role in roles.items():
        file_record = {"name": name, "sha256": sha256(output / name), "role": role}
        if args.include_paths:
            file_record["path"] = str(output / name)
        files[name] = file_record
    manifest = {
        "source": source_record,
        "clip": {"start_seconds": args.start, "duration_seconds": args.duration},
        "processing": {"analysis_rate": sample_rate, "hpss_margin": args.margin},
        "files": files,
    }
    paths["manifest"].write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(paths["manifest"])


if __name__ == "__main__":
    main()
