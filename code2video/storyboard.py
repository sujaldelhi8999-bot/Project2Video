"""Storyboard: validation, timing, and an offline (no-LLM) fallback generator."""
from __future__ import annotations

import math

SCENE_TYPES = {"title", "feature_list", "code_highlight", "architecture", "tech_stack", "outro"}
VIDEO_TYPES = {"overview", "walkthrough", "portfolio"}
WORDS_PER_SEC = 2.5       # ~150 wpm narration
MIN_SCENE_SEC = 3.0
MAX_ITEMS = {"feature_list": 6, "tech_stack": 10}
MAX_NODES = 8


class StoryboardError(ValueError):
    pass


def estimate_duration(narration: str) -> float:
    words = len(narration.split())
    return round(max(MIN_SCENE_SEC, words / WORDS_PER_SEC + 0.6), 2)


def validate_and_normalize(sb: dict, profile: dict) -> dict:
    """Check the AI's storyboard against the contract; repair what is safely repairable."""
    if not isinstance(sb, dict) or not isinstance(sb.get("scenes"), list) or not sb["scenes"]:
        raise StoryboardError("Storyboard must contain a non-empty 'scenes' list.")
    sb.setdefault("title", profile.get("project_name", "Project"))
    if sb.get("video_type") not in VIDEO_TYPES:
        sb["video_type"] = "overview"
    sb.setdefault("fps", 30)
    sb.setdefault("theme", "dark")

    key_files = {f["path"]: f for f in profile.get("key_files", [])}
    for i, scene in enumerate(sb["scenes"]):
        if scene.get("type") not in SCENE_TYPES:
            raise StoryboardError(f"Scene {i}: unknown type {scene.get('type')!r}.")
        scene["narration"] = str(scene.get("narration", "")).strip()
        props = scene.setdefault("props", {})
        t = scene["type"]
        if t in MAX_ITEMS and isinstance(props.get("items"), list):
            props["items"] = [str(x) for x in props["items"]][: MAX_ITEMS[t]]
        if t == "architecture":
            nodes = props.get("nodes", [])[:MAX_NODES]
            ids = {n.get("id") for n in nodes}
            props["nodes"] = nodes
            props["edges"] = [e for e in props.get("edges", []) if e.get("from") in ids and e.get("to") in ids]
        if t == "code_highlight":
            f = key_files.get(props.get("file"))
            if f is None:
                raise StoryboardError(f"Scene {i}: file {props.get('file')!r} is not in the project profile.")
            props["language"] = f["language"]
            props["code"] = f["snippet"]       # always taken from the redacted profile, never from the AI
            n = props["code"].count("\n") + 1
            hl = props.get("highlight_lines") or [1, min(8, n)]
            lo = max(1, int(hl[0])); hi = min(n, int(hl[1]))
            props["highlight_lines"] = [lo, max(lo, hi)]
        scene["duration_sec"] = estimate_duration(scene["narration"])
    return sb


def total_seconds(sb: dict) -> float:
    return round(sum(s["duration_sec"] for s in sb["scenes"]), 2)


def fallback_storyboard(profile: dict, video_type: str = "overview") -> dict:
    """Deterministic storyboard built only from the scan. Lets the pipeline run without an API key."""
    name = profile["project_name"]
    lang = profile.get("primary_language") or "code"
    frameworks = profile.get("frameworks", [])
    scenes = [{
        "type": "title",
        "narration": f"Meet {name}, a {lang} project.",
        "props": {"heading": name, "subtitle": f"A {lang} project" + (f" built with {', '.join(frameworks[:3])}" if frameworks else "")},
    }]
    if frameworks or profile.get("languages"):
        items = frameworks + [l["name"] for l in profile["languages"][:3] if l["name"] not in frameworks]
        scenes.append({
            "type": "tech_stack",
            "narration": "Here is the technology behind it: " + ", ".join(items[:6]) + ".",
            "props": {"heading": "Tech stack", "items": items},
        })
    dirs = profile.get("top_level_dirs", [])
    if dirs:
        scenes.append({
            "type": "feature_list",
            "narration": "The code is organised into a few main areas: " + ", ".join(dirs[:5]) + ".",
            "props": {"heading": "Project structure", "items": dirs[:6]},
        })
    limit = 1 if video_type == "overview" else 3
    for f in profile.get("key_files", [])[:limit]:
        scenes.append({
            "type": "code_highlight",
            "narration": f"A key file is {f['path']}, written in {f['language']}.",
            "props": {"file": f["path"], "caption": f["path"], "highlight_lines": [1, 8]},
        })
    scenes.append({"type": "outro", "narration": f"That was {name}. Thanks for watching.",
                   "props": {"heading": name, "subtitle": "Thanks for watching"}})
    return validate_and_normalize({"title": name, "video_type": video_type, "scenes": scenes}, profile)
