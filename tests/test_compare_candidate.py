from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import soundfile as sf


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "skills/video-background-music-identification/scripts/compare_candidate.py"
SPEC = importlib.util.spec_from_file_location("compare_candidate", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(MODULE)


def test_sliding_ncc_finds_inserted_segment() -> None:
    rng = np.random.default_rng(42)
    query = rng.normal(size=1000)
    reference = rng.normal(scale=0.01, size=5000)
    reference[2300:3300] = query
    scores = MODULE.sliding_ncc(reference, query)
    assert int(np.argmax(np.abs(scores))) == 2300
    assert scores[2300] > 0.999


def test_cli_redacts_paths_and_reports_offset(tmp_path: Path) -> None:
    sample_rate = 11025
    time = np.arange(sample_rate * 8) / sample_rate
    candidate = np.sin(2 * np.pi * (180 * time + 3 * time * time))
    query = candidate[sample_rate * 2:sample_rate * 4]
    candidate_path = tmp_path / "candidate.wav"
    query_path = tmp_path / "query.wav"
    output_path = tmp_path / "result.json"
    sf.write(candidate_path, candidate, sample_rate)
    sf.write(query_path, query, sample_rate)

    subprocess.run(
        [sys.executable, str(SCRIPT), str(query_path), str(candidate_path), "--output", str(output_path)],
        check=True,
    )
    rendered = output_path.read_text(encoding="utf-8")
    result = json.loads(rendered)
    assert abs(result["best_start_seconds"] - 2.0) < 0.01
    assert result["best_absolute_ncc"] > 0.99
    assert str(tmp_path) not in rendered
    assert result["query"] == "query.wav"

