# Methods and Evidence Model

## Contents

1. The layered-audio model
2. Audio fingerprints
3. HPSS
4. Normalized cross-correlation
5. Evidence ladder
6. Failure modes

## 1. The layered-audio model

A video track is a sum of sources: music, ambience, speech, effects, recording noise, and codec artifacts. The loudest or most fingerprint-stable layer can dominate recognition. Write down which layer each result explains.

## 2. Audio fingerprints

Fingerprinting converts prominent time-frequency landmarks into a compact signature. A service matches stable landmark pairs against its catalog. It can recognize an exact recording through moderate noise, compression, and short excerpts. It can also return the wrong layer from a mixture or an artifact produced by aggressive denoising.

A fingerprint hit supplies a candidate recording and an approximate matching position. It does not prove that the candidate explains the sound the user asked about.

## 3. HPSS

Short-time Fourier transform (STFT) maps sound into time-frequency cells. Sustained pitched instruments form horizontally persistent harmonics. Percussive attacks and many transient noises form vertically concentrated patterns. Harmonic-percussive source separation applies median filtering along these directions and masks the spectrogram before inverse transformation.

Wind is broad and irregular, while sustained strings often preserve stable harmonic tracks. A strong harmonic margin can therefore raise the music-to-noise ratio. HPSS remains an approximation and may damage transients, reverb, and quiet notes.

## 4. Normalized cross-correlation

For query `y` and a candidate window `x_k`, compute:

```text
r(k) = dot(x_k - mean(x_k), y - mean(y))
       / (norm(x_k - mean(x_k)) * norm(y - mean(y)))
```

Slide the window across the full candidate. The peak gives an estimated offset. Preprocess both files identically: mono, the same band-pass, and the same sample rate.

No single coefficient guarantees identity. Interpret the peak alongside:

- the distribution of all other positions;
- the width and uniqueness of the peak;
- a plausible wrong-candidate control;
- fingerprint, metadata, version, and listening evidence.

## 5. Evidence ladder

1. Visual metadata in the video or source page.
2. Raw-audio fingerprint candidate.
3. Layer-aware listening and spectrogram inspection.
4. Harmonic or other task-specific separation.
5. Repeated fingerprint candidate from the target layer.
6. Official metadata and exact-version check.
7. Full-recording local alignment.
8. Negative-control comparison and documented limitations.

High-confidence identification normally combines independent evidence types rather than repeating one service call.

## 6. Failure modes

- Ambient loops are commercially released and fingerprintable.
- Denoising artifacts create unstable landmark patterns.
- Covers and remasters share composition while differing at waveform level.
- Tempo changes, pitch shifts, edits, and dialogue ducking weaken direct correlation.
- The official song may have vocal and instrumental masters; verify the version.
- A soundtrack-style cue may use orchestral instruments without being a symphony.
