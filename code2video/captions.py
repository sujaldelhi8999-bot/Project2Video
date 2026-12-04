"""Caption (SRT) generation from storyboard timings."""
from __future__ import annotations


def _ts(sec: float) -> str:
    ms = int(round(sec * 1000))
    h, ms = divmod(ms, 3_600_000)
    m, ms = divmod(ms, 60_000)
    s, ms = divmod(ms, 1000)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"


def _chunks(text: str, max_words: int = 9) -> list[str]:
    words = text.split()
    return [" ".join(words[i:i + max_words]) for i in range(0, len(words), max_words)]


def storyboard_to_srt(sb: dict) -> str:
    out, idx, t = [], 1, 0.0
    for scene in sb["scenes"]:
        dur = scene["duration_sec"]
        parts = _chunks(scene["narration"])
        if parts:
            total_words = sum(len(p.split()) for p in parts)
            cursor = t
            for p in parts:
                share = dur * len(p.split()) / total_words
                out.append(f"{idx}\n{_ts(cursor)} --> {_ts(cursor + share)}\n{p}\n")
                idx += 1
                cursor += share
        t += dur
    return "\n".join(out)
