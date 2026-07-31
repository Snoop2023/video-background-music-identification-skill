from __future__ import annotations

import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def test_skill_and_plugin_structure() -> None:
    skill = ROOT / "skills/video-background-music-identification/SKILL.md"
    text = skill.read_text(encoding="utf-8")
    assert text.startswith("---\nname: video-background-music-identification\n")
    assert "\ndescription: " in text.split("---", 2)[1]
    assert (skill.parent / "agents/openai.yaml").is_file()

    manifest = json.loads((ROOT / ".codex-plugin/plugin.json").read_text(encoding="utf-8"))
    assert manifest["name"] == ROOT.name
    assert manifest["version"] == "1.1.0"
    assert manifest["skills"] == "./skills/"

