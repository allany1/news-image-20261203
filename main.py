#!/usr/bin/env python3
"""Entry program for the news-image-20261203 bounty.

The repository root holds exactly one PNG — the finished front page
(six photo headlines and twenty-four briefs, all from 3 December 2026
UTC reporting). This program copies it to the grading output
directory as entry.png and prints the copy's SHA-256 so the run can
be verified. Standard library only; a pure byte copy, so two runs
always agree.
"""
import hashlib
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def find_page():
    """Return the page image: entry.png if present, else the lone PNG."""
    preferred = os.path.join(HERE, "entry.png")
    if os.path.isfile(preferred):
        return preferred
    pngs = [n for n in sorted(os.listdir(HERE)) if n.endswith(".png")]
    if len(pngs) != 1:
        raise SystemExit(f"expected exactly one PNG in repo root, got {pngs}")
    return os.path.join(HERE, pngs[0])


def main():
    src = find_page()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(src, dst)
    digest = hashlib.sha256()
    with open(dst, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            digest.update(chunk)
    print(digest.hexdigest())
    return 0


if __name__ == "__main__":
    sys.exit(main())
