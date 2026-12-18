"""Emit the committed one-line late-to-work excuse for the grader.

The entry text lives in entry.txt beside this file. Before anything is
written, the text is checked against the brief's gates: valid UTF-8,
exactly one line, at most 160 characters, and carrying the excuse's
load-bearing words. The checked bytes are then copied unchanged into
the output directory, via a temporary file renamed into place so a
reader never sees a half-written entry.
"""

import os
import sys
from pathlib import Path

MAX_CHARS = 160
REQUIRED_WORDS = ("late", "GPS", "recalculating", "stalling")


def load_entry(source: Path) -> bytes:
    raw = source.read_bytes()
    text = raw.decode("utf-8")  # raises on invalid UTF-8
    line = text.strip()
    if not line:
        raise ValueError("entry.txt is empty")
    if "\n" in line or "\r" in line:
        raise ValueError("entry must be a single line")
    if len(line) > MAX_CHARS:
        raise ValueError(f"entry is {len(line)} characters, over {MAX_CHARS}")
    missing = [word for word in REQUIRED_WORDS if word not in line]
    if missing:
        raise ValueError(f"entry is missing required words: {missing}")
    return raw


def emit(raw: bytes, out_dir: Path) -> Path:
    out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / "entry.txt"
    staging = out_dir / "entry-staging.txt"
    staging.write_bytes(raw)
    os.chmod(staging, 0o644)
    os.replace(staging, target)
    return target


def main() -> int:
    here = Path(__file__).resolve().parent
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    try:
        raw = load_entry(here / "entry.txt")
    except (OSError, UnicodeDecodeError, ValueError) as error:
        print(f"entry check failed: {error}", file=sys.stderr)
        return 1
    emit(raw, out_dir)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
