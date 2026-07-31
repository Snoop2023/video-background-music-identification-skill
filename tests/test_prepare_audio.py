from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import soundfile as sf


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "skills/video-background-music-identification/scripts/prepare_audio.py"


def test_manifest_redacts_paths_and_respects_clip(tmp_path: Path) -> None:
    sample_rate = 22050
    time = np.arange(sample_rate * 3) / sample_rate
    audio = 0.5 * np.sin(2 * np.pi * 440 * time)
    source = tmp_path / "source.wav"
    output = tmp_path / "analysis"
    sf.write(source, audio, sample_rate)

    subprocess.run(
        [
            sys.executable,
            str(SCRIPT),
            str(source),
            "--start",
            "0.5",
            "--duration",
            "1.0",
            "--output-dir",
            str(output),
        ],
        check=True,
    )
    manifest_text = (output / "manifest.json").read_text(encoding="utf-8")
    manifest = json.loads(manifest_text)
    assert str(tmp_path) not in manifest_text
    assert manifest["source"]["name"] == "source.wav"
    assert manifest["clip"] == {"start_seconds": 0.5, "duration_seconds": 1.0}
    assert (output / "full_audio.wav").is_file()
    assert (output / "music_harmonic_hpss.wav").is_file()

