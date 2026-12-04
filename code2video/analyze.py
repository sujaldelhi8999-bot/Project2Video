"""LLM stages: project profile -> understanding -> storyboard. Requires `pip install openai`.

All model output is parsed as JSON and then validated against the storyboard contract.
"""
from __future__ import annotations

import json
import os
from pathlib import Path

from .storyboard import validate_and_normalize

PROMPT_DIR = Path(__file__).resolve().parent.parent / "prompts"
DEFAULT_MODEL = os.environ.get("C2V_MODEL", "gpt-4o")


def _client():
    try:
        from openai import OpenAI
    except ImportError as e:
        raise RuntimeError("Install the AI extras: pip install -e '.[ai]'") from e
    if not os.environ.get("OPENAI_API_KEY"):
        raise RuntimeError("OPENAI_API_KEY is not set.")
    return OpenAI()


def _json_call(system: str, user: str, model: str) -> dict:
    resp = _client().chat.completions.create(
        model=model,
        response_format={"type": "json_object"},
        messages=[{"role": "system", "content": system}, {"role": "user", "content": user}],
        temperature=0.4,
    )
    return json.loads(resp.choices[0].message.content)


def _prompt(name: str) -> str:
    return (PROMPT_DIR / name).read_text(encoding="utf-8")


def _compact_profile(profile: dict) -> str:
    return json.dumps(profile, indent=1, ensure_ascii=False)


def understand_project(profile: dict, model: str = DEFAULT_MODEL) -> dict:
    return _json_call(_prompt("analysis.md"), _compact_profile(profile), model)


def build_storyboard(profile: dict, understanding: dict, video_type: str, model: str = DEFAULT_MODEL) -> dict:
    user = (
        f"VIDEO TYPE: {video_type}\n\nPROJECT UNDERSTANDING:\n{json.dumps(understanding, indent=1)}\n\n"
        f"PROJECT PROFILE:\n{_compact_profile(profile)}"
    )
    raw = _json_call(_prompt("storyboard.md"), user, model)
    return validate_and_normalize(raw, profile)
