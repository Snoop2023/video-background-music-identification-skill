# Worked Case: Wind-Dominated Screen Recording

## Scope

A 39.16-second screen recording contained loud wind ambience and quiet cinematic strings. No song label appeared on screen. Source media and copyrighted audio are excluded from this repository.

## Evidence chain

1. `ffprobe` confirmed AAC-LC audio at 44.1 kHz in a two-channel video file.
2. The first fingerprint result was ChuckT's **Windy Day**. Listening and spectrogram evidence showed that this explained the persistent ambience layer.
3. Three conventional denoising variants produced conflicting matches, including Big Country's **East of Eden**.
4. Local full-track comparison rejected **East of Eden**: its best strict NCC was `0.019660`.
5. HPSS with harmonic margin `8` emphasized the sustained string layer. Its RMS was about `19.54%` of the original mixture's RMS.
6. Fingerprinting the harmonic layer returned CHPTRS' **You Were There**.
7. The official instrumental master was compared locally. The best alignment mapped the video to `02:16.48–02:55.60` of the candidate.
8. Strict window-normalized Pearson/NCC was `0.632738`; other positions had an absolute-correlation 99th percentile of `0.068184`.

## Conclusion

The requested background music was identified with high confidence as **You Were There (Instrumental) — CHPTRS**. Its cinematic string arrangement created a symphonic impression; catalog and version evidence identify it as a modern instrumental track.

Official playback: <https://www.youtube.com/watch?v=2dq5UogmXRk&t=136s>

## Lessons

- A correct fingerprint can still answer the wrong layer.
- Conflicting denoised matches require stronger separation and independent verification.
- Strict window-normalized NCC should be reported separately from fast global-normalized search scores.
- Exact version and aligned timestamp are part of the identification claim.
