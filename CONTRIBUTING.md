# Contributing

Contributions that improve extraction reliability, source separation, candidate verification, documentation, or cross-platform setup are welcome.

## Before opening a pull request

1. Keep `SKILL.md` focused and use imperative instructions.
2. Put detailed explanations and examples in `references/`.
3. Keep deterministic media processing in `scripts/`.
4. Preserve explicit consent before external fingerprint submission.
5. Exclude source videos, commercial audio, downloaded masters, cookies, credentials, and personal paths.
6. Run the Skill and Plugin validators.
7. Test changed scripts on a representative input and document the result.

Run the automated test suite:

```bash
python3 -m pip install -r skills/video-background-music-identification/scripts/requirements-core.txt
python3 -m pip install -r skills/video-background-music-identification/scripts/requirements-dev.txt
python3 -m pytest -q
```

## Pull request description

Explain the user problem, the change, the evidence used to validate it, and any remaining limitations. Include generated measurements or short logs when they help reviewers reproduce the result.
