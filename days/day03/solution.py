"""Solution for day 03 of Advent of Code 2026."""


# ============================================================
# Parsing
# ============================================================
def parse(data: str) -> list[str]:
    """Turn the raw puzzle data into a usable structure.

    :param data: raw content of the file (example or personal input)
    :return: non-empty lines
    """
    return data.strip().splitlines()


# ============================================================
# Helpers
# ============================================================
def get_trees(lines: list[str]) -> set[tuple[int, int]]:
    """Collect the coordinates of every tree on the map.

    :param lines: map rows (``#`` is a tree, ``.`` is ground)
    :return: set of ``(row, column)`` coordinates of the trees
    """
    return {
        (r, c)
        for r, line in enumerate(lines)
        for c, char in enumerate(line)
        if char == "#"
    }


def count_squares(lines: list[str]) -> int:
    """Count the grid-aligned squares whose four corners are trees.

    Each square is identified by its top-left corner ``(r, c)`` and its
    side ``k``, so no square is counted twice.

    :param lines: map rows
    :return: number of squares
    """
    trees = get_trees(lines)
    height = len(lines)
    width = max((len(line) for line in lines), default=0)

    total = 0
    for r, c in trees:
        # The side is bounded by the bottom and right edges of the grid
        max_side = min(height - 1 - r, width - 1 - c)
        for k in range(1, max_side + 1):
            # Check the three other corners of the square
            if (
                (r, c + k) in trees
                and (r + k, c) in trees
                and (r + k, c + k) in trees
            ):
                total += 1
    return total

def count_rotated_squares(lines: list[str]) -> int:
    """Count squares at any rotation whose four corners are all trees.

    A square is defined by a vertex ``p`` and a side vector
    ``v = (a, b)`` with ``a >= 1`` and ``b >= 0``. The four 90° rotations
    of a given side describe the same square, and only one of them
    satisfies this constraint, so no square is counted twice.
    The vertices are ``p``, ``p + v``, ``p + v + w`` and ``p + w``, where
    ``w = (-b, a)`` is the vector ``v`` rotated by 90°.

    :param lines: map rows
    :return: number of squares
    """
    trees = get_trees(lines)
    height = len(lines)
    width = max((len(line) for line in lines), default=0)

    # The bounding box of a square is a + b wide: this sum cannot
    # exceed the smallest grid dimension minus 1
    max_extent = min(height, width) - 1

    total = 0
    for r, c in trees:
        for a in range(1, max_extent + 1):
            for b in range(0, max_extent - a + 1):
                # Out-of-grid points are not in the set, so there is
                # no need to check the borders explicitly
                if (
                    (r + a, c + b) in trees
                    and (r + a - b, c + b + a) in trees
                    and (r - b, c + a) in trees
                ):
                    total += 1
    return total

# ============================================================
# Parts
# ============================================================
def part1(data: str) -> int | str | None:
    """Solve part 1."""
    lines = parse(data)
    return count_squares(lines)


def part2(data: str) -> int | str | None:
    """Solve part 2."""
    lines = parse(data)
    return count_rotated_squares(lines)
