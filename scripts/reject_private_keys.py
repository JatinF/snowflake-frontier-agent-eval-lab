from __future__ import annotations

import sys
from pathlib import Path

MARKER = "-----BEGIN " + "PRIVATE KEY-----"
SKIP = {".git", ".venv", "__pycache__", ".mypy_cache", ".ruff_cache"}


def main() -> int:
    root = Path(__file__).resolve().parents[1]
    hits = []
    for path in root.rglob("*"):
        if any(part in SKIP for part in path.parts):
            continue
        if not path.is_file():
            continue
        if path.suffix.lower() in {".png", ".jpg", ".pyc"}:
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        if MARKER in text and path.name != "reject_private_keys.py":
            hits.append(str(path.relative_to(root)))
    if hits:
        print("private key material:\n" + "\n".join(hits))
        return 1
    print("no private key blocks")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
