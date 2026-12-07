"""Tests for Advent of Code 2026 - Day 05."""

from days.day05.solution import parse, part1, part2


EXAMPLE = """\
[9] [*9] [/2] [1->9] [oct] [bksp]
"""


def test_parse() -> None:
    """Test input parsing."""
    result = parse(EXAMPLE)

    assert result


def test_part1_example() -> None:
    """Test part 1 with the official example."""
    assert part1(EXAMPLE) == 4268


def test_part2_example() -> None:
    """Test part 2 with the official example."""
    assert part2(EXAMPLE) == 35332647
