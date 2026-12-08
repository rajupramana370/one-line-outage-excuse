#!/usr/bin/env python3
"""One-line outage excuse generator.

Writes exactly one line of UTF-8 text to /output/entry.txt (or the path
given as argv[1] / $ENTRY_OUTPUT). Fully deterministic: no randomness,
no timestamps, no network, no environment-dependent output.

Why the line works as a joke: a feature flag rolled out to 10% of
traffic is a real, recognisable incident pattern -- but here the other
90% of traffic "followed it out of solidarity", as if the requests
unionised and walked out together. Absurd, yet it sounds exactly like
something an exhausted on-call engineer would deadpan at 3 a.m.
"""

import os
import sys

EXCUSE = (
    "The feature flag was set to 10%, but the other 90% of traffic "
    "followed it out of solidarity."
)

DEFAULT_OUTPUT = "/output/entry.txt"
MAX_CHARS = 180


def validate(line: str) -> None:
    """Enforce the competition gate on the excuse line."""
    if not line or not line.strip():
        raise ValueError("excuse must not be blank")
    if line != line.strip():
        raise ValueError("excuse must not have surrounding whitespace")
    if "\n" in line or "\r" in line:
        raise ValueError("excuse must be a single line")
    if len(line) > MAX_CHARS:
        raise ValueError(f"excuse exceeds {MAX_CHARS} characters")
    if any(ord(ch) < 0x20 for ch in line):
        raise ValueError("excuse must not contain control characters")
    # The gate counts characters, but the file is bytes: confirm the
    # UTF-8 encoding is exactly the characters we validated.
    if line.encode("utf-8").decode("utf-8") != line:
        raise ValueError("excuse is not clean UTF-8")


def main(argv: list[str]) -> int:
    output = (
        argv[1]
        if len(argv) > 1
        else os.environ.get("ENTRY_OUTPUT", DEFAULT_OUTPUT)
    )
    validate(EXCUSE)

    os.makedirs(os.path.dirname(output) or ".", exist_ok=True)
    with open(output, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(EXCUSE + "\n")

    # Read the file back and verify the round-trip is exact, at byte
    # level as well as text level, so an encoding surprise is caught.
    with open(output, "rb") as fh:
        raw = fh.read()
    if raw != (EXCUSE + "\n").encode("utf-8"):
        raise ValueError("round-trip verification failed: bytes differ")
    with open(output, "r", encoding="utf-8", newline="") as fh:
        written = fh.read()
    if written != EXCUSE + "\n":
        raise ValueError("round-trip verification failed: file differs")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
