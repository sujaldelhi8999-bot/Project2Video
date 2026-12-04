"""Project scanner: produces a project_profile dict (see schemas/project_profile.schema.json).

Stdlib only. Never executes project code. Python symbols come from `ast`;
other languages use light regex extraction (swap in Tree-sitter later).
"""
from __future__ import annotations

import ast
import json
import re
from collections import Counter
from pathlib import Path

from .secrets import is_sensitive_path, redact

IGNORE_DIRS = {
    ".git", "node_modules", "__pycache__", ".venv", "venv", "env", "dist", "build",
    ".next", ".nuxt", "target", "vendor", ".idea", ".vscode", ".pytest_cache",
    ".mypy_cache", "coverage", ".gradle", "Pods", ".cache", "out", "__MACOSX",
}
IGNORE_FILES = {
    "package-lock.json", "yarn.lock", "pnpm-lock.yaml", "poetry.lock", "Pipfile.lock",
    "Cargo.lock", "composer.lock", "Gemfile.lock", ".DS_Store",
}
LANGUAGES = {
    ".py": "Python", ".js": "JavaScript", ".jsx": "JavaScript", ".mjs": "JavaScript",
    ".ts": "TypeScript", ".tsx": "TypeScript", ".java": "Java", ".kt": "Kotlin",
    ".go": "Go", ".rs": "Rust", ".rb": "Ruby", ".php": "PHP", ".cs": "C#",
    ".cpp": "C++", ".cc": "C++", ".c": "C", ".h": "C/C++", ".swift": "Swift",
    ".dart": "Dart", ".scala": "Scala", ".sh": "Shell", ".sql": "SQL",
    ".html": "HTML", ".css": "CSS", ".scss": "SCSS", ".vue": "Vue", ".svelte": "Svelte",
    ".ipynb": "Jupyter Notebook",
}
CODE_LANGS = set(LANGUAGES.values()) - {"HTML", "CSS", "SCSS", "SQL"}
ENTRY_NAMES = {
    "main.py", "app.py", "manage.py", "wsgi.py", "asgi.py", "__main__.py", "cli.py",
    "server.py", "run.py", "index.js", "index.ts", "index.tsx", "main.js", "main.ts",
    "main.tsx", "app.js", "app.ts", "app.tsx", "server.js", "server.ts", "main.go",
    "main.rs", "main.java", "Main.java", "Program.cs", "main.dart", "main.cpp", "main.c",
}
CONFIG_NAMES = {
    "package.json", "requirements.txt", "pyproject.toml", "setup.py", "Pipfile",
    "Dockerfile", "docker-compose.yml", "docker-compose.yaml", "go.mod", "Cargo.toml",
    "pom.xml", "build.gradle", "Gemfile", "composer.json", "Makefile", "tsconfig.json",
    "next.config.js", "next.config.mjs", "vite.config.ts", "vite.config.js", "pubspec.yaml",
}
README_NAMES = ("readme.md", "readme.rst", "readme.txt", "readme")
FRAMEWORK_HINTS = {
    "next": "Next.js", "react": "React", "vue": "Vue", "svelte": "Svelte", "angular": "Angular",
    "express": "Express", "fastapi": "FastAPI", "flask": "Flask", "django": "Django",
    "tailwindcss": "Tailwind CSS", "typescript": "TypeScript", "celery": "Celery",
    "sqlalchemy": "SQLAlchemy", "pytest": "pytest", "streamlit": "Streamlit",
    "tensorflow": "TensorFlow", "torch": "PyTorch", "pandas": "pandas", "numpy": "NumPy",
    "scikit-learn": "scikit-learn", "openai": "OpenAI API", "anthropic": "Anthropic API",
    "remotion": "Remotion", "prisma": "Prisma", "mongoose": "MongoDB (Mongoose)",
    "redis": "Redis", "spring-boot": "Spring Boot", "gin": "Gin", "rails": "Rails",
    "laravel": "Laravel", "flutter": "Flutter",
}

MAX_FILE_BYTES = 200_000
MAX_FILES_SCANNED = 5_000


def _read(path: Path) -> str | None:
    try:
        if path.stat().st_size > MAX_FILE_BYTES:
            return None
        data = path.read_bytes()
        if b"\x00" in data[:2048]:
            return None
        return data.decode("utf-8", errors="replace")
    except OSError:
        return None


def walk_project(root: Path):
    """Yield (relative_posix_path, Path) for non-ignored files."""
    n = 0
    for p in sorted(root.rglob("*")):
        if p.is_symlink() or not p.is_file():
            continue
        rel = p.relative_to(root)
        if any(part in IGNORE_DIRS for part in rel.parts[:-1]) or p.name in IGNORE_FILES:
            continue
        n += 1
        if n > MAX_FILES_SCANNED:
            break
        yield rel.as_posix(), p


# ---------- symbols ----------

def python_symbols(src: str) -> dict:
    out = {"imports": [], "functions": [], "classes": [], "docstring": None}
    try:
        tree = ast.parse(src)
    except (SyntaxError, ValueError):
        return out
    out["docstring"] = (ast.get_docstring(tree) or "")[:300] or None
    for node in tree.body:
        if isinstance(node, ast.Import):
            out["imports"] += [a.name.split(".")[0] for a in node.names]
        elif isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
            out["imports"].append(node.module.split(".")[0])
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            out["functions"].append(node.name)
        elif isinstance(node, ast.ClassDef):
            out["classes"].append(node.name)
    out["imports"] = sorted(set(out["imports"]))
    return out


_JS_IMPORT = re.compile(r"""(?:import\s[^'"]*?from\s+|require\()\s*['"]([^'"]+)['"]""")
_JS_FUNC = re.compile(r"(?:export\s+(?:default\s+)?)?(?:async\s+)?function\s+([A-Za-z_$][\w$]*)")
_JS_ARROW = re.compile(r"(?:export\s+)?const\s+([A-Za-z_$][\w$]*)\s*=\s*(?:async\s*)?\([^)]*\)\s*(?::[^=]+)?=>")
_JS_CLASS = re.compile(r"(?:export\s+(?:default\s+)?)?class\s+([A-Za-z_$][\w$]*)")


def js_symbols(src: str) -> dict:
    imports = sorted({m for m in _JS_IMPORT.findall(src) if not m.startswith(".")})
    funcs = _JS_FUNC.findall(src) + _JS_ARROW.findall(src)
    return {"imports": imports, "functions": list(dict.fromkeys(funcs)),
            "classes": list(dict.fromkeys(_JS_CLASS.findall(src))), "docstring": None}


def generic_symbols(src: str) -> dict:
    funcs = re.findall(r"\b(?:func|fn|def|function)\s+([A-Za-z_]\w*)", src)
    classes = re.findall(r"\b(?:class|struct|interface|type)\s+([A-Za-z_]\w*)", src)
    return {"imports": [], "functions": list(dict.fromkeys(funcs)),
            "classes": list(dict.fromkeys(classes)), "docstring": None}


def extract_symbols(language: str, src: str) -> dict:
    if language == "Python":
        return python_symbols(src)
    if language in ("JavaScript", "TypeScript"):
        return js_symbols(src)
    return generic_symbols(src)


# ---------- dependencies ----------

def parse_dependencies(root: Path) -> dict:
    deps: dict[str, list[str]] = {}
    pj = root / "package.json"
    if pj.exists():
        try:
            data = json.loads(pj.read_text(encoding="utf-8", errors="replace"))
            names = list(data.get("dependencies", {})) + list(data.get("devDependencies", {}))
            deps["npm"] = sorted(names)
        except (json.JSONDecodeError, OSError):
            pass
    req = root / "requirements.txt"
    if req.exists():
        names = []
        for line in req.read_text(encoding="utf-8", errors="replace").splitlines():
            line = line.split("#")[0].strip()
            if line and not line.startswith("-"):
                names.append(re.split(r"[<>=!~\[; ]", line)[0].lower())
        deps["pip"] = sorted(set(n for n in names if n))
    pp = root / "pyproject.toml"
    if pp.exists():
        text = pp.read_text(encoding="utf-8", errors="replace")
        m = re.search(r"dependencies\s*=\s*\[(.*?)\]", text, re.S)
        if m:
            names = re.findall(r"['\"]([A-Za-z0-9_.\-]+)", m.group(1))
            deps.setdefault("pip", [])
            deps["pip"] = sorted(set(deps["pip"]) | {n.lower() for n in names})
    gm = root / "go.mod"
    if gm.exists():
        deps["go"] = sorted(set(re.findall(r"^\s*([\w./\-]+)\s+v[\d.]+", gm.read_text(errors="replace"), re.M)))
    return deps


def detect_frameworks(deps: dict) -> list[str]:
    found = set()
    for names in deps.values():
        for d in names:
            key = d.lower().lstrip("@").split("/")[0]
            if key in FRAMEWORK_HINTS:
                found.add(FRAMEWORK_HINTS[key])
            elif d.lower() in FRAMEWORK_HINTS:
                found.add(FRAMEWORK_HINTS[d.lower()])
    return sorted(found)


# ---------- ranking ----------

def score_file(rel: str, lang: str | None, size: int, symbols: dict, inbound: int) -> float:
    name = Path(rel).name
    depth = rel.count("/")
    score = 0.0
    if name in ENTRY_NAMES:
        score += 10
    if name.lower() in README_NAMES:
        score += 8
    if name in CONFIG_NAMES:
        score += 4
    if lang in CODE_LANGS:
        score += 3
    score += min(len(symbols.get("functions", [])) + 2 * len(symbols.get("classes", [])), 12) * 0.4
    score += min(inbound, 8) * 1.2          # files that others import matter
    score -= depth * 0.6                    # shallow files first
    low = rel.lower()
    if any(t in low for t in ("test", "spec", "mock", "fixture", "example", "__init__")):
        score -= 4
    if size < 120 or size > 60_000:
        score -= 3
    return round(score, 2)


def _inbound_counts(files: dict) -> Counter:
    stems = {Path(p).stem: p for p in files}
    c: Counter = Counter()
    for info in files.values():
        for imp in info["symbols"].get("imports", []):
            tail = imp.replace("\\", "/").split("/")[-1].split(".")[-1]
            if tail in stems:
                c[stems[tail]] += 1
    return c


# ---------- main entry ----------

def scan_project(root: str | Path, max_key_files: int = 12, snippet_lines: int = 60) -> dict:
    root = Path(root).resolve()
    lang_bytes: Counter = Counter()
    files: dict[str, dict] = {}
    skipped_sensitive: list[str] = []
    redactions = 0
    readme = None
    config_files: list[str] = []
    entry_points: list[str] = []
    tree: list[str] = []

    for rel, path in walk_project(root):
        if is_sensitive_path(rel):
            skipped_sensitive.append(rel)
            continue
        tree.append(rel)
        name = path.name
        lang = LANGUAGES.get(path.suffix.lower())
        size = path.stat().st_size
        if name.lower() in README_NAMES and readme is None:
            text = _read(path)
            if text:
                readme, n = redact(text[:6000])
                redactions += n
        if name in CONFIG_NAMES:
            config_files.append(rel)
        if name in ENTRY_NAMES:
            entry_points.append(rel)
        if lang:
            lang_bytes[lang] += size
        if lang in CODE_LANGS:
            src = _read(path)
            if src is None:
                continue
            files[rel] = {"language": lang, "size": size, "lines": src.count("\n") + 1,
                          "symbols": extract_symbols(lang, src), "_src": src}

    deps = parse_dependencies(root)
    inbound = _inbound_counts(files)
    ranked = sorted(
        files.items(),
        key=lambda kv: score_file(kv[0], kv[1]["language"], kv[1]["size"], kv[1]["symbols"], inbound[kv[0]]),
        reverse=True,
    )

    key_files = []
    for rel, info in ranked[:max_key_files]:
        snippet, n = redact("\n".join(info["_src"].splitlines()[:snippet_lines]))
        redactions += n
        key_files.append({
            "path": rel,
            "language": info["language"],
            "lines": info["lines"],
            "score": score_file(rel, info["language"], info["size"], info["symbols"], inbound[rel]),
            "functions": info["symbols"]["functions"][:15],
            "classes": info["symbols"]["classes"][:10],
            "imports": info["symbols"]["imports"][:15],
            "is_entry_point": Path(rel).name in ENTRY_NAMES,
            "snippet": snippet,
        })

    total = sum(lang_bytes.values()) or 1
    languages = [{"name": k, "percent": round(100 * v / total, 1)} for k, v in lang_bytes.most_common()]
    top_dirs = sorted({p.split("/")[0] for p in tree if "/" in p})

    return {
        "project_name": root.name,
        "languages": languages,
        "primary_language": languages[0]["name"] if languages else None,
        "frameworks": detect_frameworks(deps),
        "dependencies": {k: v[:40] for k, v in deps.items()},
        "entry_points": entry_points[:10],
        "config_files": config_files[:15],
        "top_level_dirs": top_dirs[:25],
        "file_count": len(tree),
        "readme_excerpt": readme,
        "key_files": key_files,
        "security": {
            "skipped_sensitive_files": skipped_sensitive,
            "redactions_applied": redactions,
        },
    }
