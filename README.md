# Video Background Music Identification

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Codex Skill](https://img.shields.io/badge/Codex-Skill-44546A)](skills/video-background-music-identification/SKILL.md)
[![Plugin Manifest](https://img.shields.io/badge/Codex-Plugin-44546A)](.codex-plugin/plugin.json)
[![Validate](https://github.com/Snoop2023/video-background-music-identification-skill/actions/workflows/validate.yml/badge.svg)](https://github.com/Snoop2023/video-background-music-identification-skill/actions/workflows/validate.yml)

**[中文说明 → README.zh-CN.md](README.zh-CN.md)**

A reusable Codex Skill and Plugin for identifying music hidden inside noisy video audio. It checks metadata and visual clues first, extracts the mixed track, separates harmonic music from wind or sound effects, requests fingerprint matches with explicit consent, and independently verifies candidates through full-track normalized cross-correlation.

**中文简介：** 用于分析带有风声、人声、机械声或音效的视频。它会区分声音层、降低误识别风险，并输出带证据、时间对齐和官方播放链接的音乐识别报告。

## Features

- Check metadata, descriptions, and visual clues before any audio analysis.
- Extract lossless and listening audio copies with FFmpeg.
- Create an HPSS harmonic layer for music obscured by broad noise.
- Create an optional Demucs no-vocals layer for speech-heavy material.
- Gate external Shazam fingerprint submission behind explicit consent.
- Require adjacent-segment agreement and plausibility filters before trusting a match.
- Verify the exact recording and timestamp with strict sliding NCC.
- Compare against plausible false positives instead of trusting one match.
- Process selected intervals from long videos and redact local paths by default.
- Produce clearly labeled files and an evidence-backed report.

## Repository layout

```text
.
├── .codex-plugin/
│   └── plugin.json                   # Standard Codex Plugin manifest
├── .github/workflows/validate.yml    # Portable CI validation
├── skills/
│   └── video-background-music-identification/
│       ├── SKILL.md                  # Workflow and decision gates
│       ├── agents/openai.yaml        # Skill UI metadata
│       ├── scripts/                  # Extraction, recognition, verification
│       ├── references/               # Methods, prompts, worked case
│       └── assets/report-template.md # Reusable report template
├── tests/                             # Synthetic and privacy regression tests
├── CONTRIBUTING.md
├── LICENSE
├── README.md
└── README.zh-CN.md                    # 中文说明
```

This follows the standard separation between human-facing repository documentation and agent-facing Skill instructions. Detailed theory and examples stay in `references/` so the core `SKILL.md` remains compact.

## Installation

### Option 1: Ask Codex to install from GitHub

```text
Use $skill-installer to install the video-background-music-identification skill from:
https://github.com/Snoop2023/video-background-music-identification-skill/tree/main/skills/video-background-music-identification
```

### Option 2: Manual standalone Skill installation

```bash
git clone https://github.com/Snoop2023/video-background-music-identification-skill.git
mkdir -p ~/.agents/skills
cp -R video-background-music-identification-skill/skills/video-background-music-identification ~/.agents/skills/
```

Windows PowerShell:

```powershell
New-Item -ItemType Directory -Force "$HOME\.agents\skills"
Copy-Item -Recurse "video-background-music-identification-skill\skills\video-background-music-identification" "$HOME\.agents\skills\"
```

Codex detects Skill changes automatically. Restart Codex when the new Skill does not appear immediately.

The repository also includes a standard `.codex-plugin/plugin.json` manifest for Plugin packaging and distribution.

## Dependencies

Create a virtual environment first:

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r skills/video-background-music-identification/scripts/requirements-core.txt
```

Install FFmpeg with `brew install ffmpeg` on macOS, `sudo apt-get install ffmpeg` on Debian/Ubuntu, or `winget install Gyan.FFmpeg` on Windows. In PowerShell, activate the environment with `.venv\Scripts\Activate.ps1`.

Install optional features only when needed:

```bash
# Fingerprint recognition
python3 -m pip install -r skills/video-background-music-identification/scripts/requirements-recognition.txt

# Speech or vocal separation; larger download
python3 -m pip install -r skills/video-background-music-identification/scripts/requirements-speech.txt
```

## Usage

Invoke the Skill explicitly:

```text
Use $video-background-music-identification to identify and independently verify the background music in this video.
```

It can also activate when a request asks for a song, score, symphony, or instrumental inside an MP4, MOV, or noisy audio recording — including Chinese phrasing such as 「这个视频的BGM是什么」.

## Harness workflow

```text
Media input
  -> metadata / visual / description clues first
  -> metadata + SHA-256
  -> untouched audio extraction
  -> audible-layer analysis + spectrogram
  -> HPSS harmonic separation
  -> consent-gated fingerprint candidates
  -> adjacent-segment agreement + plausibility filters
  -> official or authorized reference lookup
  -> strict full-track NCC alignment
  -> false-positive control
  -> evidence-backed report + official playback link
```

The central rule: each recognition result must explain the sound layer requested by the user. Every match remains a candidate until version checks and independent local evidence support it.

## Standalone scripts

Prepare the audio layers:

```bash
python3 skills/video-background-music-identification/scripts/prepare_audio.py \
  INPUT.mp4 --start 120 --duration 60 --output-dir analysis
```

For short media, omit `--start` and `--duration`. For long media, begin with a representative 20–90 second interval to reduce memory use and recognition noise.

When speech or singing covers the music, create an optional no-vocals derivative:

```bash
python3 skills/video-background-music-identification/scripts/separate_vocals.py \
  analysis/full_audio.wav --output-dir analysis
```

Submit a fingerprint after explicit consent:

```bash
python3 skills/video-background-music-identification/scripts/recognize_shazam.py \
  analysis/music_harmonic_hpss.wav \
  --consent-to-external-fingerprint-submission \
  --output analysis/shazam.json
```

Verify a candidate recording locally:

```bash
python3 skills/video-background-music-identification/scripts/compare_candidate.py \
  analysis/music_harmonic_hpss.wav candidate.m4a \
  --output analysis/comparison.json
```

Use `--candidate-start` and `--candidate-duration` to constrain unusually long references. JSON stores filenames by default; add `--include-paths` only for a private local audit.

## Output labels

| File | Meaning |
|---|---|
| `full_audio.wav` | Untouched lossless extraction containing every mixed layer |
| `full_audio.mp3` | Untouched listening copy |
| `music_harmonic_hpss.wav` | Harmonic-emphasized analysis derivative |
| `music_harmonic_hpss.mp3` | Listening copy of the HPSS derivative |
| `music_no_vocals.wav` | Optional Demucs derivative for speech-heavy mixtures |
| `manifest.json` | Source metadata, hashes, parameters, and file annotations |

An external ambience preview must retain its reference label. It must not be presented as a source-isolated wind stem.

## Privacy defaults

- Manifests and comparison JSON store filenames without absolute local paths.
- `--include-paths` is an explicit opt-in for private local audits.
- Demucs downloads model weights and processes audio locally.
- Shazam fingerprint submission remains external and requires the consent flag.
- Source media, commercial audio, cookies, and credentials stay outside the repository.

## Worked case

The bundled [case study](skills/video-background-music-identification/references/case-study.md) documents a wind-dominated recording where:

- the raw fingerprint identified the ambience layer;
- HPSS exposed the requested cinematic strings;
- full-track NCC located the correct recording at `02:16.48`;
- a plausible false positive scored about `0.0198` and was rejected.

Source video, extracted commercial audio, downloaded masters, cookies, and credentials are excluded from this repository.

## Validation

```bash
python3 /path/to/skill-creator/scripts/quick_validate.py \
  skills/video-background-music-identification

python3 /path/to/plugin-creator/scripts/validate_plugin.py .

python3 -m pip install -r skills/video-background-music-identification/scripts/requirements-dev.txt
python3 -m pytest -q
```

GitHub Actions runs the portable test suite on every push and pull request. The scripts have also been tested against the worked case. See [CONTRIBUTING.md](CONTRIBUTING.md) for contribution requirements.

## License

MIT. Third-party services, recordings, and metadata remain subject to their respective terms and rights.
