"""Optional text-to-speech: one MP3 per scene via the OpenAI speech API."""
from __future__ import annotations

import os
from pathlib import Path


def synthesize_scenes(sb: dict, out_dir: Path, voice: str = "alloy", model: str = "tts-1") -> list[str]:
    try:
        from openai import OpenAI
    except ImportError as e:
        raise RuntimeError("Install the AI extras: pip install -e '.[ai]'") from e
    if not os.environ.get("OPENAI_API_KEY"):
        raise RuntimeError("OPENAI_API_KEY is not set.")
    client = OpenAI()
    out_dir.mkdir(parents=True, exist_ok=True)
    paths = []
    for i, scene in enumerate(sb["scenes"]):
        target = out_dir / f"scene_{i:02}.mp3"
        with client.audio.speech.with_streaming_response.create(
            model=model, voice=voice, input=scene["narration"]
        ) as r:
            r.stream_to_file(target)
        scene["audio"] = f"audio/{target.name}"
        paths.append(str(target))
    return paths
