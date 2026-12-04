"""Safe ingestion of a ZIP file, folder, or GitHub repo URL.

Uploads are untrusted: this module never executes anything from them.
"""
from __future__ import annotations

import shutil
import subprocess
import tempfile
import zipfile
from pathlib import Path

MAX_ZIP_BYTES = 100 * 1024 * 1024
MAX_UNCOMPRESSED_BYTES = 500 * 1024 * 1024
MAX_FILES = 20_000


class IngestError(Exception):
    pass


def safe_extract_zip(zip_path: Path, dest: Path) -> Path:
    zip_path = Path(zip_path)
    if zip_path.stat().st_size > MAX_ZIP_BYTES:
        raise IngestError("ZIP is too large.")
    dest.mkdir(parents=True, exist_ok=True)
    dest_resolved = dest.resolve()
    with zipfile.ZipFile(zip_path) as zf:
        infos = zf.infolist()
        if len(infos) > MAX_FILES:
            raise IngestError("ZIP contains too many files.")
        if sum(i.file_size for i in infos) > MAX_UNCOMPRESSED_BYTES:
            raise IngestError("ZIP expands to too much data (possible zip bomb).")
        for info in infos:
            target = (dest / info.filename).resolve()
            if dest_resolved != target and dest_resolved not in target.parents:
                raise IngestError(f"Unsafe path in ZIP: {info.filename}")  # zip-slip
            if (info.external_attr >> 16) & 0o170000 == 0o120000:
                continue  # skip symlinks
            zf.extract(info, dest)
    return _collapse_single_root(dest)


def clone_github(url: str, dest: Path) -> Path:
    if not url.startswith("https://github.com/"):
        raise IngestError("Only https://github.com/ URLs are supported.")
    if shutil.which("git") is None:
        raise IngestError("git is not installed.")
    subprocess.run(
        ["git", "clone", "--depth", "1", "--no-tags", "--", url, str(dest)],
        check=True, timeout=180,
        env={"GIT_TERMINAL_PROMPT": "0", "PATH": "/usr/bin:/bin:/usr/local/bin"},
    )
    return dest


def resolve_source(source: str) -> Path:
    """Accept a directory, a .zip file, or a GitHub URL; return a project directory."""
    if source.startswith("http"):
        return clone_github(source, Path(tempfile.mkdtemp(prefix="c2v_")) / "repo")
    p = Path(source)
    if p.is_dir():
        return p
    if p.is_file() and p.suffix.lower() == ".zip":
        return safe_extract_zip(p, Path(tempfile.mkdtemp(prefix="c2v_")) / "project")
    raise IngestError(f"Don't know how to read source: {source}")


def _collapse_single_root(path: Path) -> Path:
    children = [c for c in path.iterdir() if c.name != "__MACOSX"]
    if len(children) == 1 and children[0].is_dir():
        return children[0]
    return path
