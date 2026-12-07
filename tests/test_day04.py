"""Tests for Advent of Code 2026 - Day 04."""

from days.day04.solution import parse, part1, part2


EXAMPLE = """\
rgbrgbrgbr
?rv
o??v???y
??bg?v??
??b?????
???
"""


def test_parse() -> None:
    """Test input parsing."""
    result = parse(EXAMPLE)

    assert len(result) == 6
    assert result[0] == "rgbrgbrgbr"


def test_part1_example() -> None:
    """Test part 1 with the official example."""
    assert part1(EXAMPLE) == 16


def test_part2_example() -> None:
    """Test part 2 with the official example."""
    assert part2(EXAMPLE) == 29
