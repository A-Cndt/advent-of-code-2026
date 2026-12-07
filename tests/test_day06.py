"""Tests for Advent of Code 2026 - Day 06."""

from days.day06.solution import parse, part1


EXAMPLE = """\
7-8
6-9,8
1-4,6
5-7,6,2
9-2,4
3-1
8-3
"""


def test_parse() -> None:
    """Test input parsing."""
    result = parse(EXAMPLE)

    assert isinstance(result, dict)
    assert len(result) == 9

    # Every connection must be bidirectional.
    for node, neighbors in result.items():
        for neighbor in neighbors:
            assert node in result[neighbor]


def test_part1_example() -> None:
    """Test part 1 with the official example."""
    assert part1(EXAMPLE) == 6
