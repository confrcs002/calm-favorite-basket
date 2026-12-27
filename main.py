#!/usr/bin/env python3
"""Sandbox entrypoint: hand the bind receipt to the output directory.

The race harness runs this file with no network access. All it has to do
is copy PREDICTED.json from the bot directory to the output directory so
the entry can be verified against the recorded order.
"""
import os
import shutil
import sys
from pathlib import Path


def main():
    bot_dir = Path(os.environ.get("MAKEFUN_BOT_DIR", "/bot"))
    output_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    source = bot_dir / "PREDICTED.json"
    try:
        output_dir.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, output_dir / "PREDICTED.json")
    except OSError as exc:
        print(f"could not copy {source}: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
