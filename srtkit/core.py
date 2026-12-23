"""Pure functions for reading, editing and writing SRT subtitles."""
from __future__ import annotations

import re
from dataclasses import dataclass, field

_TIME = r"(\d{1,2}):(\d{2}):(\d{2})[,.](\d{1,3})"
_TIMING_RE = re.compile(rf"^\s*{_TIME}\s*-->\s*{_TIME}")


@dataclass
class Cue:
    start: int  # milliseconds
    end: int    # milliseconds
    lines: list[str] = field(default_factory=list)


def _to_ms(h: str, m: str, s: str, frac: str) -> int:
    return ((int(h) * 60 + int(m)) * 60 + int(s)) * 1000 + int(frac.ljust(3, "0"))


def _fmt(ms: int) -> str:
    ms = max(ms, 0)
    h, rem = divmod(ms, 3_600_000)
    m, rem = divmod(rem, 60_000)
    s, ms = divmod(rem, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def read_text(data: bytes) -> str:
    """Decode subtitle bytes. Tries UTF-8 (with or without BOM), then Windows Arabic, then Windows Western."""
    if data.startswith(b"\xef\xbb\xbf"):
        data = data[3:]
    for enc in ("utf-8", "cp1256", "cp1252"):
        try:
            return data.decode(enc)
        except UnicodeDecodeError:
            continue
    raise ValueError("could not decode subtitle file")


def parse(text: str) -> list[Cue]:
    """Parse SRT text into cues. Malformed blocks are skipped rather than failing the file."""
    cues: list[Cue] = []
    blocks = re.split(r"\r?\n\s*\r?\n", text.strip())
    for block in blocks:
        lines = block.splitlines()
        for i, line in enumerate(lines):
            match = _TIMING_RE.match(line)
            if match:
                g = match.groups()
                start = _to_ms(*g[0:4])
                end = _to_ms(*g[4:8])
                body = [ln for ln in lines[i + 1:]]
                cues.append(Cue(start, end, body))
                break
    return cues


def dump(cues: list[Cue]) -> str:
    """Serialize cues back to SRT text with sequential numbering."""
    out = []
    for n, cue in enumerate(cues, start=1):
        out.append(str(n))
        out.append(f"{_fmt(cue.start)} --> {_fmt(cue.end)}")
        out.extend(cue.lines)
        out.append("")
    return "\n".join(out)


def shift(cues: list[Cue], offset_ms: int) -> list[Cue]:
    """Return new cues moved by offset_ms (negative moves earlier). Never goes below zero."""
    return [
        Cue(max(c.start + offset_ms, 0), max(c.end + offset_ms, 0), list(c.lines))
        for c in cues
    ]


def find_overlaps(cues: list[Cue]) -> list[tuple[int, int]]:
    """Return index pairs (i, j) where cue i ends after cue j starts."""
    pairs = []
    for i in range(len(cues) - 1):
        for j in range(i + 1, len(cues)):
            if cues[j].start >= cues[i].end:
                break
            pairs.append((i, j))
    return pairs


def fix_overlaps(cues: list[Cue]) -> list[Cue]:
    """Trim each cue so it ends no later than the next cue starts. Drops cues left with no duration."""
    ordered = sorted((Cue(c.start, c.end, list(c.lines)) for c in cues), key=lambda c: c.start)
    for a, b in zip(ordered, ordered[1:]):
        if a.end > b.start:
            a.end = b.start
    return [c for c in ordered if c.end > c.start]
