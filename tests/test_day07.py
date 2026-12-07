"""Tests for Advent of Code 2026 - Day 07."""

import pytest

from days.day07.solution import parse, part1, part2


EXAMPLE = """\
A is at 10606,13707

B is +17,-161 from A

C is -91,+60 from D

E is at 10379,13888

G is +0,-0 from H

SHOVEL is between F and C

F is at 9960,13817

D is between E and B
"""


def test_parse() -> None:
    """Test input parsing."""
    result = parse(EXAMPLE)

    assert result


def test_part1_example() -> None:
    """Test part 1 with the official example."""
    assert part1(EXAMPLE) == "10185,13797"


def test_part2_missing_location() -> None:
    """Test that an unknown target location is reported."""
    assert part2(EXAMPLE) == "0,0"
