#!/usr/bin/env python3
"""Submit an audio fingerprint to Shazam only after explicit consent."""

from __future__ import annotations

import argparse
import asyncio
import json
from pathlib import Path

from shazamio import Shazam


async def recognize(audio: Path) -> dict:
    return await Shazam().recognize(str(audio))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("audio", type=Path)
    parser.add_argument("--output", type=Path)
    parser.add_argument(
        "--consent-to-external-fingerprint-submission",
        action="store_true",
        help="Required acknowledgement that the user approved external fingerprint submission.",
    )
    args = parser.parse_args()
    if not args.consent_to_external_fingerprint_submission:
        raise SystemExit("Consent flag required; obtain explicit user approval first")
    audio = args.audio.expanduser().resolve()
    if not audio.is_file():
        raise SystemExit(f"Audio not found: {audio}")
    result = asyncio.run(recognize(audio))
    rendered = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    if args.output:
        args.output.expanduser().resolve().write_text(rendered, encoding="utf-8")
    else:
        print(rendered, end="")


if __name__ == "__main__":
    main()
