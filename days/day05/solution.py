
"""Solution for day 05 of Advent of Code 2026."""

import re
from collections import deque


def parse(data: str) -> list[str]:
    """Turn the raw puzzle input into a usable structure.

    :param data: raw content of the file
    :return: list of available microwave buttons
    """
    return re.findall(r"\[([^\]]+)\]", data)


def press_button(value: int, button: str, max_value: int | None = None) -> int:
    """Apply a button operation to the displayed value.

    :param value: current displayed value
    :param button: button operation to apply
    :param max_value: optional maximum allowed displayed value
    :return: resulting displayed value
    """
    if button.isdigit():
        result = int(str(value) + button) if value else int(button)

    elif button.startswith("*"):
        result = value * int(button[1:])

    elif button.startswith("/"):
        result = value // int(button[1:])

    elif "->" in button:
        source, target = button.split("->")
        result = int(str(value).replace(source, target))

    elif button == "oct":
        result = int(format(value, "o"))

    elif button == "bksp":
        result = int(str(value)[:-1] or "0")

    else:
        raise ValueError(f"Unknown button: {button}")

    if max_value is not None and result > max_value:
        return value

    return result


def part1(data: str) -> int | str | None:
    """Solve part 1."""
    buttons = parse(data)

    reachable = {0}
    frontier = {0}

    for _ in range(3):
        next_states = {
            press_button(value, button)
            for value in frontier
            for button in buttons
        }

        frontier = next_states - reachable
        reachable.update(frontier)

    return sum(reachable)


def part2(data: str) -> int | str | None:
    """Solve part 2."""
    buttons = parse(data)

    max_value = 9999
    reachable = {0}
    queue = deque([0])

    while queue:
        value = queue.popleft()

        for button in buttons:
            result = press_button(value, button, max_value)

            if result in reachable:
                continue

            reachable.add(result)
            queue.append(result)

    return sum(reachable)
