
"""Solution for day 02 of Advent of Code 2026.

This module implements the solutions for both parts of the puzzle.
"""

from collections import Counter

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

COLOR_PATTERN = "roygbv"
PATTERN_LENGTH = len(COLOR_PATTERN)


# ---------------------------------------------------------------------------
# Input parsing
# ---------------------------------------------------------------------------

def parse(data: str) -> str:
    """Parse the raw puzzle input.

    :param data: Raw content of the puzzle input.
    :return: Robot movement instructions.
    """
    return data.strip()


# ---------------------------------------------------------------------------
# Common functions
# ---------------------------------------------------------------------------

def calculate_distance(program: str) -> int:
    """Calculate the total distance traveled by the robot.

    The robot follows a repeating sequence of six colors.
    For each instruction, it moves to the next waypoint
    matching the requested color.

    :param program: Sequence of color instructions.
    :return: Total distance traveled.
    """
    # Build a sufficiently long repeating color sequence.
    track = COLOR_PATTERN * (len(program) + 1)

    current_position = 0
    total_distance = 0

    # Process each instruction in its original order.
    for instruction in program:

        # Find the next occurrence of the requested color.
        next_position = track.index(
            instruction,
            current_position + 1,
        )

        # Accumulate the traveled distance.
        total_distance += next_position - current_position

        # Update the robot's current position.
        current_position = next_position

    return total_distance


# ---------------------------------------------------------------------------
# Puzzle solutions
# ---------------------------------------------------------------------------

def part1(data: str) -> int:
    """Solve part 1.

    Calculate the total distance traveled using the original program.

    :param data: Raw content of the puzzle input.
    :return: Total distance traveled.
    """
    program = parse(data)

    return calculate_distance(program)


def part2(data: str) -> int:
    """Solve part 2.

    Count the occurrences of each color, then rebuild the program
    by processing colors in descending order of their first
    occurrence on the repeating track.

    :param data: Raw content of the puzzle input.
    :return: Total distance traveled.
    """
    program = parse(data)

    # Count the occurrences of each color.
    color_counts = Counter(program)

    # Determine the first occurrence of each color on the track.
    track = COLOR_PATTERN * (len(program) + 1)

    color_positions = {
        color: track.index(color, 1)
        for color in COLOR_PATTERN
    }

    # Sort colors by descending position on the track.
    ordered_colors = sorted(
        color_positions,
        key=color_positions.__getitem__,
        reverse=True,
    )

    # Rebuild the program while preserving color frequencies.
    reordered_program = "".join(
        color * color_counts[color]
        for color in ordered_colors
    )

    return calculate_distance(reordered_program)
