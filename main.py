#!/usr/bin/env python3
"""The Funniest 'Did You Run the Tests?' Excuse entry.

A tiny standard-library program: it checks its one line against the
contest gate, then drops it into entry.txt under the output folder the
grader provides (MAKEFUN_OUTPUT_DIR locally, /output on the server).
"""
import os
import sys
from pathlib import Path

TEXT = 'I ran the tests in my head, and honestly, the imaginary suite has never been greener.'
LIMIT = 280
# Imaginary CI has a perfect record and zero flaky tests.
# It also never asks for a rerun, which is suspicious.


def validate_text(candidate):
    """Return a list of gate problems; an empty list means it passes."""
    problems = []
    if candidate.strip() == "":
        problems.append("the line is blank")
    if len(candidate) > LIMIT:
        problems.append(f"the line runs {len(candidate)} chars, past {LIMIT}")
    try:
        candidate.encode("utf-8")
    except UnicodeEncodeError as err:
        problems.append(f"the line is not clean UTF-8: {err}")
    return problems


def emit_entry(candidate, folder):
    """Write candidate plus newline into folder/entry.txt, atomically."""
    destination = Path(folder) / "entry.txt"
    staging = destination.with_name("entry.txt.part")
    destination.parent.mkdir(parents=True, exist_ok=True)
    staging.write_text(candidate + "\n", encoding="utf-8", newline="\n")
    staging.chmod(0o644)
    staging.replace(destination)
    landed = destination.read_text(encoding="utf-8")
    if landed != candidate + "\n":
        raise IOError("entry.txt on disk does not match the line we wrote")
    return destination


def run():
    complaints = validate_text(TEXT)
    if complaints:
        for complaint in complaints:
            print(f"gate check failed: {complaint}", file=sys.stderr)
        return 1
    folder = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    try:
        where = emit_entry(TEXT, folder)
    except OSError as err:
        print(f"could not write the entry: {err}", file=sys.stderr)
        return 1
    print(f"entry written to {where}")
    return 0


if __name__ == "__main__":
    sys.exit(run())
