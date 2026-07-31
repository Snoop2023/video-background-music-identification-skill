# Video Background Music Identification Skill

An open-source Codex Skill for identifying background music in noisy video: extract the mixed track, separate harmonic music from wind or effects, query an audio-fingerprint service with consent, and independently verify the candidate by full-track normalized cross-correlation.

中文简介：这个 Skill 用来处理“视频里有风声、人声、机器声，Shazam 总识别错层”的情况。它会保留原始证据、生成 HPSS 音乐层、记录候选、排除误判，并给出带官方播放链接和时间对齐的报告。

## What is included

- A reusable Codex Skill under `skills/video-background-music-identification/`
- Deterministic extraction and HPSS preparation
- Consent-gated Shazam fingerprint lookup
- Strict sliding NCC candidate verification
- Prompt library, beginner-friendly method notes, report template, and a real worked case

No source video, extracted commercial audio, downloaded master, cookie, or credential is included.

## Harness

```text
Media input
  -> ffprobe metadata + SHA-256
  -> ffmpeg untouched audio extraction
  -> layer-aware listening + spectrogram
  -> HPSS harmonic separation
  -> consent-gated fingerprint candidates
  -> official/authorized reference lookup
  -> full-track strict NCC alignment
  -> wrong-candidate control
  -> evidence-backed report + official playback link
```

The central rule is simple: a recognition result must explain the sound layer the user asked about. Every hit remains a candidate until version checks and independent local evidence support it.

## Install

```bash
git clone https://github.com/Snoop2023/video-background-music-identification-skill.git
cp -R video-background-music-identification-skill/skills/video-background-music-identification ~/.codex/skills/
```

Restart Codex, then invoke:

```text
Use $video-background-music-identification to identify and independently verify the background music in this video.
```

## Dependencies

```bash
brew install ffmpeg
python3 -m pip install -r requirements.txt
```

## Standalone scripts

Prepare the audio layers:

```bash
python3 skills/video-background-music-identification/scripts/prepare_audio.py INPUT.mp4 --output-dir analysis
```

Submit a fingerprint after explicit user consent:

```bash
python3 skills/video-background-music-identification/scripts/recognize_shazam.py \
  analysis/music_harmonic_hpss.wav \
  --consent-to-external-fingerprint-submission \
  --output analysis/shazam.json
```

Verify a candidate master locally:

```bash
python3 skills/video-background-music-identification/scripts/compare_candidate.py \
  analysis/music_harmonic_hpss.wav candidate.m4a \
  --output analysis/comparison.json
```

## Evidence standard

A fingerprint hit starts a candidate. A high-confidence conclusion should also explain the correct audio layer, identify the exact version, align against an official or authorized reference, compare the peak with other positions, and document plausible rejected candidates.

The bundled worked case documents a wind-dominated recording where the raw fingerprint correctly identified an ambience track, HPSS exposed the requested strings, and local NCC separated the final match from a plausible false positive.

## License

MIT. Third-party services, recordings, and metadata remain subject to their own terms and rights.
