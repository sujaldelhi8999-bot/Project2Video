import json
import zipfile
from pathlib import Path

import pytest

from code2video.captions import storyboard_to_srt
from code2video.ingest import IngestError, safe_extract_zip
from code2video.scanner import scan_project
from code2video.secrets import is_sensitive_path, redact
from code2video.storyboard import StoryboardError, fallback_storyboard, validate_and_normalize


@pytest.fixture
def sample(tmp_path: Path) -> Path:
    (tmp_path / "README.md").write_text("# Demo\nA demo app.")
    (tmp_path / "requirements.txt").write_text("fastapi==0.110\nredis\n")
    (tmp_path / ".env").write_text("OPENAI_API_KEY=sk-abcdefghijklmnopqrstuvwxyz123456\n")
    (tmp_path / "node_modules").mkdir()
    (tmp_path / "node_modules" / "junk.js").write_text("x = 1")
    src = tmp_path / "app"
    src.mkdir()
    (src / "main.py").write_text(
        '"""Entry."""\nimport fastapi\nfrom app import utils\n\n'
        'API_KEY = "supersecretvalue12345"\n\ndef run():\n    return utils.helper()\n'
    )
    (src / "utils.py").write_text("def helper():\n    return 42\n\nclass Thing:\n    pass\n")
    return tmp_path


def test_scan_detects_language_framework_entry(sample):
    p = scan_project(sample)
    assert p["primary_language"] == "Python"
    assert "FastAPI" in p["frameworks"]
    assert "app/main.py" in p["entry_points"]
    assert p["key_files"][0]["path"] == "app/main.py"


def test_scan_skips_sensitive_and_ignored(sample):
    p = scan_project(sample)
    assert ".env" in p["security"]["skipped_sensitive_files"]
    assert all("node_modules" not in f["path"] for f in p["key_files"])
    blob = json.dumps(p)
    assert "sk-abcdefghijklmnopqrstuvwxyz" not in blob
    assert "supersecretvalue12345" not in blob
    assert p["security"]["redactions_applied"] >= 1


def test_redact_patterns():
    text = 'db = "postgres://user:hunter2pass@host/db"\nkey = "AKIAABCDEFGHIJKLMNOP"'
    out, n = redact(text)
    assert "hunter2pass" not in out and "AKIAABCDEFGHIJKLMNOP" not in out and n == 2


def test_sensitive_paths():
    assert is_sensitive_path(".env") and is_sensitive_path("cfg/.env.production")
    assert is_sensitive_path("certs/server.pem")
    assert not is_sensitive_path(".env.example")


def test_zip_slip_blocked(tmp_path):
    z = tmp_path / "evil.zip"
    with zipfile.ZipFile(z, "w") as zf:
        zf.writestr("../../evil.txt", "x")
    with pytest.raises(IngestError):
        safe_extract_zip(z, tmp_path / "out")


def test_fallback_storyboard_and_captions(sample):
    p = scan_project(sample)
    sb = fallback_storyboard(p)
    assert sb["scenes"][0]["type"] == "title" and sb["scenes"][-1]["type"] == "outro"
    assert "[REDACTED]" in json.dumps(sb) or "supersecretvalue12345" not in json.dumps(sb)
    assert "-->" in storyboard_to_srt(sb)


def test_validation_rejects_unknown_file_and_type(sample):
    p = scan_project(sample)
    with pytest.raises(StoryboardError):
        validate_and_normalize({"scenes": [{"type": "code_highlight", "narration": "x", "props": {"file": "nope.py"}}]}, p)
    with pytest.raises(StoryboardError):
        validate_and_normalize({"scenes": [{"type": "explosion", "narration": "x"}]}, p)
