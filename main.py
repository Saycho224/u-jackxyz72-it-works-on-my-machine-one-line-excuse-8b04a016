#!/usr/bin/env python3
"""Write the one-line excuse for the make.fun competition
"It Works on My Machine: One Line Excuse".

Reads the entry line from entry.txt shipped beside this script (with the
same line as an in-code fallback), validates the 1-200 UTF-8 character
gate, and writes it to $MAKEFUN_OUTPUT_DIR/entry.txt (or
/output/entry.txt when the variable is unset). After writing, it re-reads
the output and compares its sha256 against entry.txt.

Python 3 standard library only. No network, no secrets.
"""

import hashlib
import os
import sys
from pathlib import Path

FALLBACK_LINE = (
    "It works on my machine \u2014 the only machine left with the .env "
    "file Dave deleted from the repo in March and swore he would "
    "restore before lunch."
)


def load_line() -> str:
    """Load the entry line from entry.txt beside this script."""
    entry_path = Path(__file__).resolve().parent / "entry.txt"
    try:
        return entry_path.read_text(encoding="utf-8")
    except FileNotFoundError:
        return FALLBACK_LINE
    except UnicodeDecodeError as exc:
        sys.exit(f"ERROR: entry.txt is not valid UTF-8: {exc}")


def validate(line: str) -> None:
    """Enforce the competition gate: 1-200 UTF-8 characters, not only
    whitespace."""
    if not line.strip():
        sys.exit("ERROR: entry line is empty or only whitespace")
    if not 1 <= len(line) <= 200:
        sys.exit(f"ERROR: entry line is {len(line)} characters, "
                 f"outside the 1-200 gate")


def main() -> None:
    line = load_line()
    validate(line)

    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output")
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / "entry.txt"

    out_path.write_text(line, encoding="utf-8")

    # Re-read the output and compare its sha256 to entry.txt.
    expected = hashlib.sha256(line.encode("utf-8")).hexdigest()
    actual = hashlib.sha256(out_path.read_bytes()).hexdigest()
    if actual != expected:
        sys.exit(f"ERROR: output sha256 mismatch: {actual} != {expected}")

    print(f"Wrote {len(line)} characters to {out_path} (sha256 {actual})")


if __name__ == "__main__":
    main()
