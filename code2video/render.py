"""Hand the storyboard to the Remotion project and render an MP4."""
from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

REMOTION_DIR = Path(__file__).resolve().parent.parent / "remotion"


def render_video(sb: dict, out_mp4: Path, audio_dir: Path | None = None) -> Path:
    if shutil.which("npx") is None:
        raise RuntimeError("Node.js (npx) is required to render. Install Node 18+ and run `npm install` in remotion/.")
    if not (REMOTION_DIR / "node_modules").exists():
        raise RuntimeError("Run `npm install` inside the remotion/ folder first.")

    public = REMOTION_DIR / "public"
    public.mkdir(exist_ok=True)
    if audio_dir and audio_dir.exists():
        dest = public / "audio"
        shutil.rmtree(dest, ignore_errors=True)
        shutil.copytree(audio_dir, dest)

    props_path = REMOTION_DIR / ".props.json"
    props_path.write_text(json.dumps({"storyboard": sb}), encoding="utf-8")
    out_mp4 = Path(out_mp4).resolve()
    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        ["npx", "remotion", "render", "src/index.ts", "Main", str(out_mp4), f"--props={props_path}"],
        cwd=REMOTION_DIR, check=True,
    )
    return out_mp4
