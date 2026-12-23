<div align="center">
  <img src="srtkit_merged.gif" alt="Late subtitles vs in sync with srtkit" width="720">
</div>
# srtkit

A small, dependency-free command line tool for fixing `.srt` subtitle files.

Built for the common problems with subtitles that come from one source and play badly in another:

- **Badly timed subs:** shift every cue earlier or later by N seconds.
- **Overlaps:** find cues that show at the same time and trim them.
- **Encoding:** convert Windows-1256 (Arabic) or Windows-1252 (Western) files, and files with a BOM, to clean UTF-8.

## Install

```bash
pip install .
```

## Usage

```bash
srtkit check movie.srt                 # report overlapping cues
srtkit shift movie.srt -2.5 -o out.srt # move everything 2.5 s earlier
srtkit fix movie.srt -o clean.srt      # trim overlaps, drop empty cues
srtkit encode old.srt -o new.srt       # re-encode to UTF-8
```

Exit code of `check` is 1 when overlaps exist, so it can be used in scripts.

## Development

```bash
pip install pytest
pytest
```

## Limitations

- Only the SRT format is supported (not ASS/VTT).
- Malformed blocks are skipped silently rather than reported.

## License

MIT
