"""Command line interface.

  code2video scan   <zip|dir|github-url>            -> project_profile.json
  code2video plan   <zip|dir|github-url> [--offline] -> storyboard.json + captions.srt
  code2video render <out-dir>                        -> video.mp4
  code2video run    <zip|dir|github-url>             -> all of the above
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .captions import storyboard_to_srt
from .ingest import IngestError, resolve_source
from .scanner import scan_project
from .storyboard import fallback_storyboard, total_seconds


def _write(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(data if isinstance(data, str) else json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")


def cmd_scan(args) -> Path:
    root = resolve_source(args.source)
    profile = scan_project(root)
    out = Path(args.out) / profile["project_name"]
    _write(out / "project_profile.json", profile)
    sec = profile["security"]
    print(f"Scanned {profile['file_count']} files | primary language: {profile['primary_language']}")
    print(f"Skipped {len(sec['skipped_sensitive_files'])} sensitive files, redacted {sec['redactions_applied']} secrets")
    print(f"Wrote {out / 'project_profile.json'}")
    return out


def cmd_plan(args) -> Path:
    out = cmd_scan(args)
    profile = json.loads((out / "project_profile.json").read_text(encoding="utf-8"))
    if args.offline:
        sb = fallback_storyboard(profile, args.type)
    else:
        from .analyze import build_storyboard, understand_project
        understanding = understand_project(profile)
        _write(out / "understanding.json", understanding)
        sb = build_storyboard(profile, understanding, args.type)
    _write(out / "storyboard.json", sb)
    _write(out / "captions.srt", storyboard_to_srt(sb))
    print(f"Storyboard: {len(sb['scenes'])} scenes, ~{total_seconds(sb)}s")
    print(f"Wrote {out / 'storyboard.json'} and captions.srt")
    return out


def cmd_render(args) -> None:
    from .render import render_video
    out = Path(args.out_dir)
    sb = json.loads((out / "storyboard.json").read_text(encoding="utf-8"))
    if args.tts:
        from .tts import synthesize_scenes
        synthesize_scenes(sb, out / "audio")
        _write(out / "storyboard.json", sb)
    mp4 = render_video(sb, out / "video.mp4", out / "audio")
    print(f"Rendered {mp4}")


def cmd_run(args) -> None:
    out = cmd_plan(args)
    args.out_dir = str(out)
    cmd_render(args)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="code2video", description="Turn a software project into a video.")
    sub = ap.add_subparsers(dest="cmd", required=True)

    def add_source(p):
        p.add_argument("source", help="ZIP file, project folder, or https://github.com/... URL")
        p.add_argument("--out", default="out", help="Output root folder (default: out)")

    p = sub.add_parser("scan", help="Scan a project and write project_profile.json"); add_source(p)
    p.set_defaults(fn=cmd_scan)

    for name, fn in (("plan", cmd_plan), ("run", cmd_run)):
        p = sub.add_parser(name); add_source(p)
        p.add_argument("--type", choices=["overview", "walkthrough", "portfolio"], default="overview")
        p.add_argument("--offline", action="store_true", help="Skip the LLM; build a basic storyboard from the scan")
        if name == "run":
            p.add_argument("--tts", action="store_true", help="Generate voiceover with TTS")
        p.set_defaults(fn=fn)

    p = sub.add_parser("render", help="Render storyboard.json in an output folder to MP4")
    p.add_argument("out_dir"); p.add_argument("--tts", action="store_true")
    p.set_defaults(fn=cmd_render)

    args = ap.parse_args(argv)
    try:
        args.fn(args)
    except (IngestError, RuntimeError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
