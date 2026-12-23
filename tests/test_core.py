from srtkit.core import dump, find_overlaps, fix_overlaps, parse, read_text, shift

SAMPLE = """1
00:00:01,000 --> 00:00:04,000
Hello

2
00:00:03,000 --> 00:00:06,000
World
"""


def test_parse_and_roundtrip():
    cues = parse(SAMPLE)
    assert len(cues) == 2
    assert cues[0].start == 1000 and cues[0].end == 4000
    assert cues[1].lines == ["World"]
    assert parse(dump(cues))[1].end == 6000


def test_shift_clamps_at_zero():
    cues = shift(parse(SAMPLE), -2000)
    assert cues[0].start == 0
    assert cues[1].start == 1000


def test_find_and_fix_overlaps():
    cues = parse(SAMPLE)
    assert find_overlaps(cues) == [(0, 1)]
    fixed = fix_overlaps(cues)
    assert fixed[0].end == 3000
    assert find_overlaps(fixed) == []


def test_fix_drops_zero_length_cue():
    text = "1\n00:00:01,000 --> 00:00:01,000\nx\n\n2\n00:00:02,000 --> 00:00:03,000\ny\n"
    assert len(fix_overlaps(parse(text))) == 1


def test_read_text_handles_bom_and_arabic():
    assert read_text(b"\xef\xbb\xbfhi") == "hi"
    arabic = "مرحبا".encode("cp1256")
    assert read_text(arabic) == "مرحبا"


def test_dot_decimal_separator_accepted():
    cues = parse("1\n00:00:01.500 --> 00:00:02.250\nx\n")
    assert cues[0].start == 1500 and cues[0].end == 2250
