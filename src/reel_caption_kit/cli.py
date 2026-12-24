"""CLI: reel-caption-kit script.txt -o captions.srt"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .core import make_cues, to_ass, to_srt, to_vtt

RENDERERS = {"srt": to_srt, "vtt": to_vtt, "ass": to_ass}


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="reel-caption-kit",
                                description="Turn a script into timed captions.")
    p.add_argument("input", help="script text file, or - for stdin")
    p.add_argument("-o", "--output", help="output file (default: stdout)")
    p.add_argument("-f", "--format", choices=RENDERERS, default="srt")
    p.add_argument("--wpm", type=float, default=150.0, help="reading speed")
    p.add_argument("--max-chars", type=int, default=42)
    args = p.parse_args(argv)

    text = sys.stdin.read() if args.input == "-" else Path(args.input).read_text(encoding="utf-8")
    cues = make_cues(text, wpm=args.wpm, max_chars=args.max_chars)
    out = RENDERERS[args.format](cues)
    if args.output:
        Path(args.output).write_text(out, encoding="utf-8")
    else:
        sys.stdout.write(out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
