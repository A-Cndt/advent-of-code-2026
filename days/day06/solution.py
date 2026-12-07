
"""Solution for day 06 of Advent of Code 2026."""

from collections import deque
from itertools import permutations

ANCHORS = {
    1: (47, 30),
    2: (29, 59),
    3: (56, 35),
}


def parse(data: str) -> dict[int, set[int]]:
    """Turn the raw puzzle input into a usable structure.

    :param data: raw content of the file
    :return: undirected graph of light connections
    """
    graph = {}

    for line in data.strip().splitlines():
        light, connections = line.split("-")
        light = int(light)

        graph.setdefault(light, set())

        for connection in connections.split(","):
            neighbor = int(connection)
            graph[light].add(neighbor)
            graph.setdefault(neighbor, set()).add(light)

    return graph


def bfs(graph: dict[int, set[int]], start: int) -> dict[int, int]:
    """Calculate shortest distances from a starting light.

    :param graph: undirected graph
    :param start: starting light ID
    :return: shortest distances to reachable lights
    """
    distances = {start: 0}
    queue = deque([start])

    while queue:
        current = queue.popleft()

        for neighbor in graph[current]:
            if neighbor in distances:
                continue

            distances[neighbor] = distances[current] + 1
            queue.append(neighbor)

    return distances


def grid_coordinates(
    graph: dict[int, set[int]],
) -> tuple[dict[int, tuple[int, int]], int]:
    """Reconstruct grid coordinates using its four corners.

    :param graph: undirected graph of light connections
    :return: local coordinates of every light and grid dimension
    """
    corners = [
        light
        for light, neighbors in graph.items()
        if len(neighbors) == 2
    ]

    if len(corners) != 4:
        raise ValueError(
            f"Expected four corners, found {len(corners)}."
        )

    distances = {
        corner: bfs(graph, corner)
        for corner in corners
    }

    for top_left, top_right, bottom_left, bottom_right in permutations(
        corners
    ):
        length = distances[top_left][top_right]

        # Check whether the four corners form a square.
        if (
            distances[top_left][bottom_left] != length
            or distances[top_right][bottom_right] != length
            or distances[bottom_left][bottom_right] != length
            or distances[top_left][bottom_right] != 2 * length
            or distances[top_right][bottom_left] != 2 * length
        ):
            continue

        coordinates = {}

        for light in graph:
            d_tl = distances[top_left][light]
            d_tr = distances[top_right][light]
            d_bl = distances[bottom_left][light]

            x_num = d_tl - d_tr + length
            y_num = d_tl - d_bl + length

            if x_num % 2 or y_num % 2:
                break

            x = x_num // 2
            y = y_num // 2

            if not (0 <= x <= length and 0 <= y <= length):
                break

            coordinates[light] = (x, y)

        else:
            return coordinates, length

    raise ValueError("Unable to reconstruct the square grid.")


def part1(data: str) -> int | str | None:
    """Solve part 1."""
    graph = parse(data)
    coordinates, length = grid_coordinates(graph)

    center = (length // 2, length // 2)

    return next(
        (
            light
            for light, position in coordinates.items()
            if position == center
        ),
        None,
    )


def part2(data: str) -> int | str | None:
    """Solve part 2."""
    graph = parse(data)
    coordinates, length = grid_coordinates(graph)

    if 2026 not in coordinates:
        raise ValueError("Light 2026 does not exist.")

    # Eight possible rotations and reflections.
    transformations = (
        lambda x, y: (x, y),
        lambda x, y: (length - x, y),
        lambda x, y: (x, length - y),
        lambda x, y: (length - x, length - y),
        lambda x, y: (y, x),
        lambda x, y: (length - y, x),
        lambda x, y: (y, length - x),
        lambda x, y: (length - y, length - x),
    )

    solutions = set()

    for transform in transformations:
        # Transform the first reference light.
        x1, y1 = transform(*coordinates[1])

        # Calculate the translation offset.
        offset_x = ANCHORS[1][0] - x1
        offset_y = ANCHORS[1][1] - y1

        # Verify the other reference lights.
        valid = True

        for light, (expected_x, expected_y) in ANCHORS.items():
            local_x, local_y = transform(*coordinates[light])

            actual_x = local_x + offset_x
            actual_y = local_y + offset_y

            if (actual_x, actual_y) != (expected_x, expected_y):
                valid = False
                break

        if not valid:
            continue

        # Calculate the target light coordinates.
        target_x, target_y = transform(*coordinates[2026])

        solutions.add((
            target_x + offset_x,
            target_y + offset_y,
        ))

    if len(solutions) != 1:
        raise ValueError(
            f"Expected one solution, found: {solutions}"
        )

    x, y = solutions.pop()

    return f"{x},{y}"
