
"""Solution for day 07 of Advent of Code 2026."""

import re
from fractions import Fraction

Point = tuple[int, int]
Equation = tuple[dict[str, Fraction], Fraction]


def parse(data: str) -> list[str]:
    """Turn the raw puzzle input into a usable structure.

    :param data: raw content of the file
    :return: non-empty instructions
    """
    return data.strip().splitlines()


def solve(data: str, target: str) -> Point:
    """Resolve location coordinates using linear equations.

    :param data: raw puzzle input
    :param target: name of the location to find
    :return: coordinates of the target
    """
    absolute_pattern = re.compile(
        r"^([A-Z]+) is at (-?\d+),(-?\d+)$"
    )
    relative_pattern = re.compile(
        r"^([A-Z]+) is ([+-]\d+),([+-]\d+) from ([A-Z]+)$"
    )
    midpoint_pattern = re.compile(
        r"^([A-Z]+) is between ([A-Z]+) and ([A-Z]+)$"
    )

    absolute: dict[str, Point] = {}
    relative: list[tuple[str, str, int, int]] = []
    midpoints: list[tuple[str, str, str]] = []

    for line in parse(data):
        if match := absolute_pattern.match(line):
            name, x, y = match.groups()
            absolute[name] = (int(x), int(y))

        elif match := relative_pattern.match(line):
            name, dx, dy, reference = match.groups()
            relative.append(
                (name, reference, int(dx), int(dy))
            )

        elif match := midpoint_pattern.match(line):
            name, first, second = match.groups()
            midpoints.append((name, first, second))

    # Identify all locations connected to the target.
    dependencies: dict[str, set[str]] = {}

    for name, reference, _, _ in relative:
        dependencies.setdefault(name, set()).add(reference)
        dependencies.setdefault(reference, set()).add(name)

    for name, first, second in midpoints:
        dependencies.setdefault(name, set()).update((first, second))
        dependencies.setdefault(first, set()).add(name)
        dependencies.setdefault(second, set()).add(name)

    relevant = {target}
    stack = [target]

    while stack:
        current = stack.pop()

        for neighbor in dependencies.get(current, set()):
            if neighbor not in relevant:
                relevant.add(neighbor)
                stack.append(neighbor)

    names = sorted(relevant)
    indexes = {name: index for index, name in enumerate(names)}
    size = len(names)

    def build_equations(axis: int) -> list[Equation]:
        """Build the equations for one coordinate axis."""
        equations = []

        def add_coefficient(
            coefficients: dict[str, Fraction],
            name: str,
            value: Fraction,
        ) -> None:
            """Add a coefficient while combining repeated variables."""
            coefficients[name] = (
                coefficients.get(name, Fraction(0)) + value
            )

        for name, point in absolute.items():
            if name in relevant:
                equations.append((
                    {name: Fraction(1)},
                    Fraction(point[axis]),
                ))

        for name, reference, dx, dy in relative:
            if name not in relevant:
                continue

            offset = dx if axis == 0 else dy

            coefficients = {}
            add_coefficient(coefficients, name, Fraction(1))
            add_coefficient(coefficients, reference, Fraction(-1))

            equations.append((coefficients, Fraction(offset)))

        for name, first, second in midpoints:
            if name not in relevant:
                continue

            coefficients = {}
            add_coefficient(coefficients, name, Fraction(2))
            add_coefficient(coefficients, first, Fraction(-1))
            add_coefficient(coefficients, second, Fraction(-1))

            equations.append((coefficients, Fraction(0)))

        return equations

    def gaussian_elimination(
        equations: list[Equation],
    ) -> Fraction:
        """Determine the target coordinate using Gauss-Jordan."""
        matrix = []

        for coefficients, result in equations:
            row = [Fraction(0) for _ in range(size + 1)]

            for name, coefficient in coefficients.items():
                row[indexes[name]] += coefficient

            row[-1] = result
            matrix.append(row)

        pivot_row = 0
        pivots: dict[int, int] = {}

        # Reduce the matrix to reduced row-echelon form.
        for column in range(size):
            pivot = next(
                (
                    row
                    for row in range(pivot_row, len(matrix))
                    if matrix[row][column] != 0
                ),
                None,
            )

            if pivot is None:
                continue

            matrix[pivot_row], matrix[pivot] = (
                matrix[pivot],
                matrix[pivot_row],
            )

            divisor = matrix[pivot_row][column]
            matrix[pivot_row] = [
                value / divisor
                for value in matrix[pivot_row]
            ]

            for row in range(len(matrix)):
                if row == pivot_row:
                    continue

                factor = matrix[row][column]

                if factor == 0:
                    continue

                matrix[row] = [
                    value - factor * pivot_value
                    for value, pivot_value in zip(
                        matrix[row],
                        matrix[pivot_row], strict=False,
                    )
                ]

            pivots[column] = pivot_row
            pivot_row += 1

            if pivot_row == len(matrix):
                break

        # Detect contradictory equations.
        for row in matrix:
            if (
                all(value == 0 for value in row[:-1])
                and row[-1] != 0
            ):
                raise ValueError(
                    "Inconsistent location instructions."
                )

        target_column = indexes[target]

        # A free target variable cannot be determined.
        if target_column not in pivots:
            return 0

        target_row = matrix[pivots[target_column]]

        # Check whether free variables influence the target.
        free_columns = set(range(size)) - set(pivots)

        if any(target_row[column] != 0 for column in free_columns):
            raise ValueError(
                f"Coordinate of {target} depends on "
                "undetermined locations."
            )

        return target_row[-1]

    x = gaussian_elimination(build_equations(0))
    y = gaussian_elimination(build_equations(1))

    if x.denominator != 1 or y.denominator != 1:
        raise ValueError(
            f"Non-integer coordinates for {target}: {x}, {y}"
        )

    return int(x), int(y)


def part1(data: str) -> int | str | None:
    """Solve part 1."""
    x, y = solve(data, "SHOVEL")
    return f"{x},{y}"


def part2(data: str) -> int | str | None:
    """Solve part 2."""
    x, y = solve(data, "X")
    return f"{x},{y}"
