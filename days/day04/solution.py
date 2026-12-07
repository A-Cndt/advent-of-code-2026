
"""Solution for day 04 of Advent of Code 2026."""


def parse(data: str) -> list[str]:
    """Turn the raw puzzle data into a usable structure.

    :param data: raw content of the file (example or personal input)
    :return: non-empty lines
    """
    return data.strip().splitlines()


def minimum_instructions(barcode: str) -> int:
    """Find the shortest repeating instruction sequence.

    Known colors at positions sharing the same modulo index
    must be identical. Unknown colors do not impose constraints.

    :param barcode: barcode containing colors and unknown positions
    :return: minimum number of instructions required
    """
    length = len(barcode)

    for period in range(1, length + 1):
        pattern = {}

        for index, color in enumerate(barcode):
            if color == "?":
                continue

            position = index % period
            previous = pattern.get(position)

            if previous is not None and previous != color:
                break

            pattern[position] = color
        else:
            return period

    return length


def part1(data: str) -> int | str | None:
    """Solve part 1."""
    lines = parse(data)

    return sum(
        minimum_instructions(barcode)
        for barcode in lines
    )


def part2(data: str) -> int | str | None:
    """Solve part 2."""
    barcode = "".join(parse(data))

    return minimum_instructions(barcode)
