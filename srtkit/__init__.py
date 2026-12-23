"""srtkit: fix timing, overlaps and encoding in .srt subtitle files."""
from .core import Cue, parse, dump, shift, find_overlaps, fix_overlaps, read_text

__version__ = "0.1.0"
__all__ = ["Cue", "parse", "dump", "shift", "find_overlaps", "fix_overlaps", "read_text"]
