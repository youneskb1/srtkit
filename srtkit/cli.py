"""Command line interface: srtkit <command> <file> [options]."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from . import __version__
from .core import dump, find_overlaps, fix_overlaps, parse, read_text, shift


def _load(path: str):
    return parse(read_text(Path(path).read_bytes()))


def _write(cues, out: str | None, source: str) -> None:
    text = dump(cues)
    if out is None or out == "-":
        sys.stdout.write(text)
    else:
        Path(out).write_text(text, encoding="utf-8", newline="\n")
        print(f"wrote {len(cues)} cues to {out}")


def cmd_check(args) -> int:
    cues = _load(args.file)
    pairs = find_overlaps(cues)
    print(f"{len(cues)} cues, {len(pairs)} overlap(s)")
    for i, j in pairs[: args.limit]:
        print(f"  cue {i + 1} overlaps cue {j + 1}")
    return 1 if pairs else 0


def cmd_shift(args) -> int:
    cues = shift(_load(args.file), int(round(args.seconds * 1000)))
    _write(cues, args.output, args.file)
    return 0


def cmd_fix(args) -> int:
    cues = _load(args.file)
    before = len(cues)
    cues = fix_overlaps(cues)
    print(f"removed {before - len(cues)} empty cue(s)")
    _write(cues, args.output, args.file)
    return 0


def cmd_encode(args) -> int:
    text = read_text(Path(args.file).read_bytes())
    Path(args.output).write_text(text, encoding="utf-8", newline="\n")
    print(f"converted to UTF-8: {args.output}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="srtkit", description="Fix timing, overlaps and encoding in .srt files.")
    p.add_argument("--version", action="version", version=__version__)
    sub = p.add_subparsers(dest="command", required=True)

    c = sub.add_parser("check", help="report overlapping cues")
    c.add_argument("file")
    c.add_argument("--limit", type=int, default=20)
    c.set_defaults(func=cmd_check)

    s = sub.add_parser("shift", help="move all cues by N seconds (negative = earlier)")
    s.add_argument("file")
    s.add_argument("seconds", type=float)
    s.add_argument("-o", "--output")
    s.set_defaults(func=cmd_shift)

    f = sub.add_parser("fix", help="trim overlapping cues and drop empty ones")
    f.add_argument("file")
    f.add_argument("-o", "--output")
    f.set_defaults(func=cmd_fix)

    e = sub.add_parser("encode", help="convert to UTF-8 (handles BOM, Windows-1256, Windows-1252)")
    e.add_argument("file")
    e.add_argument("-o", "--output", required=True)
    e.set_defaults(func=cmd_encode)
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
