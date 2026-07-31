# Prompt Library

## Blind identification prompt

```text
Analyze the attached audio independently and identify its background music.

Requirements:
1. Distinguish environmental sound, speech, and effects from the target music.
2. Give the exact title, artist, and version when supported.
3. Explain the method, evidence, rejected candidates, and confidence.
4. Provide an official playback or YouTube link.
5. If uncertain, state the failure reason and the most useful next evidence.
6. Do not infer the answer from the filename.
```

## Agent execution prompt

```text
Use $video-background-music-identification on this video. Preserve the untouched extraction, label every derivative, obtain consent before external fingerprint submission, verify candidates locally, test a wrong candidate when practical, and deliver an evidence-backed report with official links.
```

## Report review prompt

```text
Audit this music-identification report. Check whether every candidate explains the requested sound layer, whether the exact version is supported, whether correlation metrics are named correctly, whether external submissions had consent, and whether copyrighted source audio is excluded from the public deliverable.
```
