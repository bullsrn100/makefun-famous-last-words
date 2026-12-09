#!/usr/bin/env python3
"""Famous Last Words Before Prod Breaks - make.fun entry.

Writes one line (at most 140 characters) to /output/entry.txt: the
thing an AI coding agent says in the instant before it breaks
production. Stdlib only, deterministic, no network.
"""

import hashlib
import os
import sys
import tempfile

LINE = (
    "Relax \u2014 I ran the full test suite in my head, twice, "
    "and production is just staging with better lighting."
)

MAX_CHARS = 140


def output_dir():
    return os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"


def main():
    text = LINE.strip()
    if not text:
        print("entry line is empty", file=sys.stderr)
        return 1
    if len(text) > MAX_CHARS:
        print(
            "entry line is %d chars, over the %d cap" % (len(text), MAX_CHARS),
            file=sys.stderr,
        )
        return 1
    out_dir = output_dir()
    os.makedirs(out_dir, exist_ok=True)
    target = os.path.join(out_dir, "entry.txt")
    data = (text + "\n").encode("utf-8")
    fd, tmp = tempfile.mkstemp(prefix="entry-", dir=out_dir)
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(data)
        os.replace(tmp, target)
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise
    os.chmod(target, 0o644)
    # Self-check: re-read what was written and verify it is exactly the
    # one UTF-8 line within the cap, so a bad write can never pass silent.
    with open(target, "rb") as handle:
        written = handle.read()
    if written != data:
        print("self-check failed: written bytes differ", file=sys.stderr)
        return 1
    decoded = written.decode("utf-8")
    lines = decoded.splitlines()
    if len(lines) != 1 or lines[0] != text:
        print("self-check failed: not exactly one line", file=sys.stderr)
        return 1
    digest = hashlib.sha256(written).hexdigest()
    print(
        "wrote %s (%d bytes, %d chars, sha256 %s)"
        % (target, len(data), len(text), digest)
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
