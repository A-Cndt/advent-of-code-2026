
"""Solution for day 01 of Advent of Code 2026.

This module provides the solutions for both parts of the puzzle.
"""

from collections import Counter


def parse(data: str) -> list[str]:
    """Parse raw puzzle input into a list of non-empty lines.

    :param data: Raw content of the puzzle input.
    :return: List of parsed lines.
    """
    return [
        line.strip()
        for line in data.splitlines()
        if line.strip()
    ]


def part1(data: str) -> int:
    """Calculate the product of the three most frequent identifiers.

    The identifiers are sorted by descending occurrence count.

    :param data: Raw content of the puzzle input.
    :return: Product of the three most frequent identifiers.
    """
    # Count the occurrences of each identifier.
    occurrences = Counter(parse(data))

    # Retrieve the three most frequent identifiers.
    most_common = occurrences.most_common(3)

    # Calculate the product of their identifiers.
    result = 1
    for identifier, _ in most_common:
        result *= int(identifier)

    return result


def part2(data: str) -> int:
    """Calculate the product of the three least frequent identifiers.

    The identifiers are sorted by ascending occurrence count.

    :param data: Raw content of the puzzle input.
    :return: Product of the three least frequent identifiers.
    """
    # Count the occurrences of each identifier.
    occurrences = Counter(parse(data))

    # Retrieve the three least frequent identifiers.
    least_common = occurrences.most_common()[:-4:-1]

    # Calculate the product of their identifiers.
    result = 1
    for identifier, _ in least_common:
        result *= int(identifier)

    return result
