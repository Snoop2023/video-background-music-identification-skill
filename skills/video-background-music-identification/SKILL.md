---
name: video-background-music-identification
description: Extract, separate, identify, and verify background music from videos or noisy mixed audio. Use when a user asks what song, score, symphony, or instrumental appears in an MP4/MOV/audio recording; when ambience, speech, wind, crowd noise, or sound effects confuse audio fingerprinting; or when a Shazam-style result needs independent waveform verification and an evidence-backed report.
---

# Video Background Music Identification

Build an auditable evidence chain from the supplied media to a verified recording. Treat fingerprint matches as candidates until they explain the requested sound layer and survive local comparison.

## Workflow

1. Inspect the source with `ffprobe`. Record duration, codecs, sample rate, channels, file size, and SHA-256.
2. Run `scripts/prepare_audio.py` to create a lossless source track, a listening MP3, and an HPSS harmonic layer.
3. Listen to the original and harmonic versions. Label audible layers such as music, wind, speech, machinery, and added effects.
4. Inspect a spectrogram when the mixture is ambiguous. Look for sustained horizontal harmonic structures versus broad, irregular noise.
5. Obtain explicit user consent before sending any fingerprint to an external recognition service.
6. Run `scripts/recognize_shazam.py` first on the original track and then, when required, on the harmonic layer. Never send the source video through this script.
7. Treat every match as a hypothesis. Check whether it explains the requested layer, version, vocals, instrumentation, duration, and apparent timestamp.
8. Acquire an authorized or official candidate recording for local verification. Preserve its URL and metadata.
9. Run `scripts/compare_candidate.py` to search the full candidate for the query segment. Compare the best peak with the background distribution and at least one plausible wrong candidate when possible.
10. Report the conclusion, confidence, exact version, aligned time span, direct official playback link, evidence, rejected candidates, privacy boundary, and limitations.

## Decision Gates

- A raw fingerprint hit may identify ambience or a foreground sound effect. Continue when it fails to explain the requested music.
- Conflicting hits across denoised variants indicate unstable fingerprints or processing artifacts. Do not vote by frequency.
- Strong HPSS separation can damage attacks, percussion, and reverb. Keep the untouched extraction as evidence.
- A local correlation peak gains meaning from contrast: report the peak, the 99th percentile of other positions, and a wrong-candidate control. Avoid universal pass/fail thresholds.
- Distinguish recording identification from composition identification. State whether the evidence supports the exact master, a cover, a remix, a movement, or only a similar composition.
- Label classical forms carefully. Cinematic strings can sound symphonic without belonging to a numbered symphony.

## Files and Labels

Use stable labels in every handoff:

- `full_audio.wav` / `full_audio.mp3`: untouched audio extraction containing every mixed layer.
- `music_harmonic_hpss.wav` / `.mp3`: harmonic-emphasized analysis derivative.
- `manifest.json`: source metadata, hashes, parameters, and file-role annotations.
- Recognition JSON: external candidate evidence.
- Comparison JSON: local alignment evidence.

Never label an external ambience preview as an isolated stem from the source.

## Resources

- Read `references/methods.md` for the signal-processing and evidence model.
- Read `references/prompt-library.md` for reusable blind-test and report prompts.
- Read `references/case-study.md` when an end-to-end worked example is useful.
- Copy `assets/report-template.md` for the final deliverable.

## Dependencies

Require `ffmpeg` and `ffprobe`. Install Python packages from the repository `requirements.txt`. Treat `shazamio` as an unofficial client whose behavior can change; document failures and use another authorized recognition service when necessary.

## Privacy and Copyright

- Ask before any external fingerprint submission, even when the API sends a compact signature.
- Keep source media, extracted commercial audio, downloaded reference masters, cookies, and API credentials out of public repositories.
- Publish code, parameters, hashes, short factual metadata, and derived measurements. Link to authorized playback pages.
