#!/usr/bin/env python3
"""Deadpan Forecasts for Cities That Do Not Exist -- make.fun entry.

Writes a single deadpan weather line (at most 160 characters, one line)
to /output/entry.txt and prints it to stdout. Standard library only.

Usage:
    python3 main.py               # write entry.txt and print the line
    python3 main.py --check       # verify the gate (length, one line, file match)
    python3 main.py --output PATH # write to a different path (testing)
"""

import argparse
import hashlib
import os
import sys

ENTRY = (
    "In Glorb, expect 14 centimetres of uphill rain by noon, "
    "falling sideways past the municipal goats. "
    "High of 31, low of mild regret."
)
OUTPUT_PATH = "/output/entry.txt"
MAX_CHARS = 160


def check_gate(text):
    """Return a list of gate failures for `text` (empty means it passes)."""
    errors = []
    if not text or not text.strip():
        errors.append("entry is empty or whitespace-only")
    if len(text) > MAX_CHARS:
        errors.append(
            "entry is %d characters, over the %d limit" % (len(text), MAX_CHARS)
        )
    if "\n" in text or "\r" in text:
        errors.append("entry is not a single line")
    try:
        text.encode("utf-8")
    except UnicodeEncodeError as exc:
        errors.append("entry is not valid UTF-8: %s" % exc)
    return errors


def main():
    parser = argparse.ArgumentParser(
        description="Write the deadpan forecast entry."
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="verify the gate and exit without writing",
    )
    parser.add_argument(
        "--output",
        default=OUTPUT_PATH,
        help="path to write entry.txt (default: %(default)s)",
    )
    args = parser.parse_args()

    if args.check:
        errors = check_gate(ENTRY)
        if os.path.exists(args.output):
            with open(args.output, "r", encoding="utf-8") as fh:
                written = fh.read()
            if written not in (ENTRY + "\n", ENTRY):
                errors.append("entry.txt content does not match the printed line")
        else:
            errors.append(
                "%s does not exist yet; run without --check first" % args.output
            )
        if errors:
            for err in errors:
                print("FAIL: %s" % err, file=sys.stderr)
            return 1
        print("OK: %d chars, 1 line, gate passed" % len(ENTRY))
        return 0

    errors = check_gate(ENTRY)
    if errors:
        for err in errors:
            print("FAIL: %s" % err, file=sys.stderr)
        return 1
    parent = os.path.dirname(args.output)
    if parent:
        os.makedirs(parent, exist_ok=True)
    with open(args.output, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(ENTRY + "\n")
    # Read-back verification: re-read the file just written and confirm its
    # sha256 matches the sha256 of the intended content. Uses an explicit
    # check (not assert) so it still runs under `python -O`.
    expected_bytes = (ENTRY + "\n").encode("utf-8")
    expected_sha256 = hashlib.sha256(expected_bytes).hexdigest()
    with open(args.output, "rb") as fh:
        actual_bytes = fh.read()
    actual_sha256 = hashlib.sha256(actual_bytes).hexdigest()
    if actual_sha256 != expected_sha256:
        raise SystemExit(
            "FAIL: read-back verification failed for %s: "
            "sha256 %s does not match intended %s"
            % (args.output, actual_sha256, expected_sha256)
        )
    print(ENTRY)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
