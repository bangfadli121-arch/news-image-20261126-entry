#!/usr/bin/env python3
"""Koran 26 entrypoint (stdlib only, no network).

Copies the prebuilt entry.png shipped in this repository to
$MAKEFUN_OUTPUT_DIR/entry.png (default /output/entry.png).
The image itself is drawn by draw.py at build time (Pillow, local only);
the grading sandbox has no Pillow, so this entrypoint does no drawing.
"""
import os
import shutil
import sys


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    shutil.copyfile(src, os.path.join(out_dir, "entry.png"))


if __name__ == "__main__":
    main()
