"""Tests for day 03 of Advent of Code 2026."""

import sys

import pytest

sys.path.append(".")
sys.path.append("..")
from days.day03.solution import count_rotated_squares, get_trees, parse, part1, part2


# ============================================================
# Helpers
# ============================================================
def make_map(*rows: str) -> str:
    """Build a raw puzzle map from its rows.

    :param rows: map rows (``#`` is a tree, ``.`` is ground)
    :return: raw map as it would appear in an input file
    """
    return "\n".join(rows) + "\n"


# ============================================================
# Examples from the puzzle statement
# ============================================================
PART1_EXAMPLES = [
    (make_map("#...#", ".....", ".....", ".....", "#...#"), 1),
    (make_map(".#..#", ".....", ".....", ".#..#", "....."), 1),
    (make_map(".....", ".....", ".##..", ".##..", "....."), 1),
    (make_map("#.###", ".##.#", "##.##", ".#.#.", ".##.#"), 1),
    (make_map("#..#", ".##.", ".##.", "#..#"), 2),
    (make_map("#...#", ".....", "..#.#", ".....", "#.#.#"), 2),
    (
        make_map(
            "#...#..",
            ".......",
            "..#...#",
            ".......",
            "#...#..",
            ".......",
            "..#...#",
        ),
        2,
    ),
    (make_map(".##..", ".##.#", ".....", "#.##.", "..##."), 2),
    (make_map("#.#.#", ".....", "#.#.#", ".....", "#.#.#"), 5),
    (make_map("#####", "#####", "#####", "#####", "#####"), 30),
]

PART2_EXAMPLES = [
    (make_map("#...#", ".....", ".....", ".....", "#...#"), 1),
    (make_map(".#...", "....#", ".....", "#....", "...#."), 1),
    (make_map("..#..", ".....", "#...#", ".....", "..#.."), 1),
    (
        make_map(
            "....#..",
            ".......",
            "#......",
            ".......",
            "......#",
            ".......",
            "..#....",
        ),
        1,
    ),
    (
        make_map(
            "#..#..#",
            ".......",
            ".......",
            "#..#..#",
            ".......",
            ".......",
            "#..#..#",
        ),
        6,
    ),
    (
        make_map(
            "..#....",
            "....#..",
            ".#....#",
            "...#...",
            "#....#.",
            "..#....",
            "....#..",
        ),
        6,
    ),
    (make_map("#.###", ".##.#", "##.##", ".#.#.", ".##.#"), 5),
    (make_map(*["#######"] * 7), 196),
]


# ============================================================
# Parsing
# ============================================================
def test_parse_strips_and_splits_lines():
    """The parser returns the non-empty rows of the map."""
    assert parse("#.\n.#\n") == ["#.", ".#"]


def test_get_trees_returns_coordinates():
    """Tree coordinates are given as ``(row, column)``."""
    assert get_trees(["#.", ".#"]) == {(0, 0), (1, 1)}


# ============================================================
# Part 1
# ============================================================
@pytest.mark.parametrize(("data", "expected"), PART1_EXAMPLES)
def test_part1_examples(data, expected):
    """Part 1 matches every example of the statement."""
    assert part1(data) == expected


# ============================================================
# Part 2
# ============================================================
@pytest.mark.parametrize(("data", "expected"), PART2_EXAMPLES)
def test_part2_examples(data, expected):
    """Part 2 matches every example of the statement."""
    assert part2(data) == expected


# ============================================================
# Edge cases and consistency
# ============================================================
@pytest.mark.parametrize("data", ["", "...\n...\n...\n", "#\n"])
def test_no_square_possible(data):
    """Empty maps, maps without trees and single trees contain no square."""
    assert part1(data) == 0
    assert part2(data) == 0


def test_rotated_count_includes_aligned_squares():
    """Allowing rotations can never reduce the number of squares."""
    for data, _ in PART1_EXAMPLES:
        assert part2(data) >= part1(data)


def test_count_rotated_squares_accepts_lines():
    """The helper works directly on parsed lines."""
    lines = parse(make_map("#...#", ".....", ".....", ".....", "#...#"))
    assert count_rotated_squares(lines) == 1
