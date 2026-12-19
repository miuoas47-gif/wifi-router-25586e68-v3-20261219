#!/usr/bin/env python3
"""Write the one-line Wi-Fi router confession entry.

The router does not fail at random. It has simply seen this finale
before, and it is done performing surprise on command.
"""

import os
import re
from pathlib import Path

LINE = (
    "I cut out at 11:47 every night because you've rewatched this finale "
    "six times and I refuse to pretend the butler did it again."
)

# Deliberately stricter than the competition gate (UTF-8, 1-280 chars,
# not only whitespace): this entry must stay in the punchy range, be a
# single clean sentence, and carry no formatting debris.
_MIN_CHARS = 90
_MAX_CHARS = 160
_TERMINATORS = ".!?"
_FORBIDDEN = re.compile(r"[\x00-\x1f\x7f]| {2,}|\t")


def validate(text: str) -> None:
    """Raise ValueError unless *text* is one clean, final sentence."""
    if not isinstance(text, str):
        raise ValueError("entry must be text")
    if not _MIN_CHARS <= len(text) <= _MAX_CHARS:
        raise ValueError(
            f"entry must be {_MIN_CHARS}-{_MAX_CHARS} characters, got {len(text)}"
        )
    if text != text.strip() or not text.strip():
        raise ValueError("entry must not have surrounding whitespace")
    if "\n" in text or "\r" in text:
        raise ValueError("entry must be a single line")
    if _FORBIDDEN.search(text):
        raise ValueError("entry must not contain control characters or double spaces")
    if text[-1] not in _TERMINATORS:
        raise ValueError("entry must end in final punctuation")
    # Exactly one sentence: the only sentence terminator allowed is the
    # final character. This also rejects abbreviations and ellipses that
    # would muddy the one-sentence read.
    internal = [ch for ch in text[:-1] if ch in _TERMINATORS]
    if internal:
        raise ValueError("entry must be exactly one sentence")
    if not text[0].isupper():
        raise ValueError("entry must start with a capital letter")
    # The confession needs its concrete nightly timestamp; without it the
    # line collapses back into a generic complaint.
    if not re.search(r"\b\d{1,2}:\d{2}\b", text):
        raise ValueError("entry must name the specific nightly moment")
    text.encode("utf-8")  # must be UTF-8 encodable


def output_dir() -> Path:
    """Honour $OUTPUT_DIR, then $MAKEFUN_OUTPUT_DIR, then /output."""
    for name in ("OUTPUT_DIR", "MAKEFUN_OUTPUT_DIR"):
        value = os.environ.get(name)
        if value:
            return Path(value)
    return Path("/output")


def main() -> int:
    validate(LINE)
    target_dir = output_dir()
    target_dir.mkdir(parents=True, exist_ok=True)
    # Deterministic bytes, UTF-8, and intentionally no trailing newline.
    (target_dir / "entry.txt").write_bytes(LINE.encode("utf-8"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
