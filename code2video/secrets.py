"""Secret protection: skip sensitive files and redact secret-looking strings.

Anything shown on screen ends up in a public MP4, so this runs BEFORE content
reaches the LLM or the renderer.
"""
from __future__ import annotations

import re
from pathlib import PurePosixPath

SENSITIVE_FILE_NAMES = {
    ".env", ".npmrc", ".pypirc", ".netrc", "id_rsa", "id_dsa", "id_ecdsa",
    "id_ed25519", "credentials", "secrets.json", "service-account.json",
}
SENSITIVE_SUFFIXES = {".pem", ".key", ".p12", ".pfx", ".keystore", ".jks", ".tfstate"}
ALLOWED_ENV_TEMPLATES = {".env.example", ".env.sample", ".env.template"}

REDACTED = "[REDACTED]"

_SIMPLE_PATTERNS = [
    re.compile(r"\bAKIA[0-9A-Z]{16}\b"),                       # AWS access key id
    re.compile(r"\bgh[pousr]_[A-Za-z0-9]{36,}\b"),             # GitHub tokens
    re.compile(r"\bsk-[A-Za-z0-9_\-]{20,}\b"),                 # OpenAI / Anthropic style
    re.compile(r"\bxox[abprs]-[A-Za-z0-9-]{10,}\b"),           # Slack
    re.compile(r"\bAIza[0-9A-Za-z_\-]{35}\b"),                 # Google API key
    re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----[\s\S]*?-----END [A-Z ]*PRIVATE KEY-----"),
]
_DB_URL = re.compile(r"\b([a-z][a-z0-9+.\-]*://[^:/\s]+):([^@\s]{3,})@", re.I)
_ASSIGN = re.compile(
    r"""(?ix)
    \b([A-Z0-9_]*(?:secret|token|passwd|password|api[_-]?key|private[_-]?key)[A-Z0-9_]*)
    \s*[:=]\s*
    (['"])([^'"\n]{8,})\2
    """
)


def is_sensitive_path(rel_path: str) -> bool:
    p = PurePosixPath(rel_path.replace("\\", "/"))
    name = p.name.lower()
    if name in ALLOWED_ENV_TEMPLATES:
        return False
    if name in SENSITIVE_FILE_NAMES or name.startswith(".env."):
        return True
    return p.suffix.lower() in SENSITIVE_SUFFIXES


def redact(text: str) -> tuple[str, int]:
    """Return (redacted_text, number_of_redactions)."""
    count = 0

    def bump(replacement: str):
        def _inner(m: re.Match) -> str:
            nonlocal count
            count += 1
            return replacement.format(*m.groups())
        return _inner

    for pat in _SIMPLE_PATTERNS:
        text = pat.sub(bump(REDACTED), text)
    text = _DB_URL.sub(bump("{0}:" + REDACTED + "@"), text)
    text = _ASSIGN.sub(bump("{0} = {1}" + REDACTED + "{1}"), text)
    return text, count
