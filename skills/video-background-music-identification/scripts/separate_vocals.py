#!/usr/bin/env python3
"""Create a no-vocals analysis derivative with Demucs."""

from __future__ import annotations

import argparse
import importlib.util
import shutil
import subprocess
import sys
from pathlib import Path


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("input", type=Path, help="Input audio file")
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--model", default="htdemucs")
    parser.add_argument("--device", choices=("cpu", "cuda", "mps"), default="cpu")
    parser.add_argument("--segment", type=int, help="Optional Demucs segment length in seconds")
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args()

    if importlib.util.find_spec("demucs") is None:
        raise SystemExit("Demucs is missing; install scripts/requirements-speech.txt")
    source = args.input.expanduser().resolve()
    if not source.is_file():
        raise SystemExit(f"Audio not found: {source}")
    if args.segment is not None and args.segment <= 0:
        raise SystemExit("--segment must be greater than zero")

    output = args.output_dir.expanduser().resolve()
    output.mkdir(parents=True, exist_ok=True)
    final = output / "music_no_vocals.wav"
    if final.exists() and not args.force:
        raise SystemExit("Output exists; choose another directory or pass --force")

    command = [
        sys.executable,
        "-m",
        "demucs",
        "--two-stems=vocals",
        "--name",
        args.model,
        "--device",
        args.device,
        "--out",
        str(output / "demucs"),
    ]
    if args.segment is not None:
        command += ["--segment", str(args.segment)]
    command.append(str(source))
    subprocess.run(command, check=True)

    matches = list((output / "demucs" / args.model).rglob("no_vocals.wav"))
    preferred = [path for path in matches if path.parent.name == source.stem]
    candidates = preferred or matches
    if len(candidates) != 1:
        raise SystemExit(f"Expected one no_vocals.wav, found {len(candidates)}")
    shutil.copy2(candidates[0], final)
    print(final)


if __name__ == "__main__":
    main()
