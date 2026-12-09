"""Solution for day 09 of Advent of Code 2026."""

# =============================================================================
# Constants
# =============================================================================

# Directions: up, down, left, right.
DIRECTIONS = (
    (-1, 0),
    (1, 0),
    (0, -1),
    (0, 1),
)

# Connections of each trace shape.
CONNECTIONS: dict[str, frozenset[tuple[int, int]]] = {
    "|": frozenset({(-1, 0), (1, 0)}),
    "-": frozenset({(0, -1), (0, 1)}),
    "F": frozenset({(1, 0), (0, 1)}),
    "7": frozenset({(1, 0), (0, -1)}),
    "L": frozenset({(-1, 0), (0, 1)}),
    "J": frozenset({(-1, 0), (0, -1)}),
}

# Base printing time of each trace shape.
PRINT_TIMES: dict[str, int] = {
    "|": 2,
    "-": 3,
    "F": 5,
    "7": 7,
    "L": 11,
    "J": 13,
}

# Reverse mapping: connections -> trace shape.
SHAPES = {
    connections: shape
    for shape, connections in CONNECTIONS.items()
}

# Possible states of an edge in the circuit solver.
UNKNOWN = -1
DISCONNECTED = 0
CONNECTED = 1


# =============================================================================
# Parsing and helpers
# =============================================================================

def parse(data: str) -> list[str]:
    """Turn the raw puzzle data into a usable structure.

    :param data: raw content of the file (example or personal input)
    :return: non-empty lines
    """
    return data.strip().splitlines()


def get_connections(tile: str) -> frozenset[tuple[int, int]]:
    """Return the connections of a tile.

    :param tile: tile character
    :return: connected directions
    """
    return CONNECTIONS.get(tile, frozenset())


def can_connect(
    tile: str,
    neighbor: str,
    direction: tuple[int, int],
) -> bool:
    """Check whether two adjacent tiles have compatible connections.

    :param tile: current tile
    :param neighbor: adjacent tile
    :param direction: direction towards the neighbor
    :return: True if both connections are compatible
    """
    opposite = (-direction[0], -direction[1])

    return (
        (direction in get_connections(tile))
        == (opposite in get_connections(neighbor))
    )


# =============================================================================
# Part 1: local deduction
# =============================================================================

def deduce_board(lines: list[str]) -> list[str]:
    """Deduce damaged traces using local constraints.

    :param lines: initial board
    :return: partially repaired board
    """
    height = len(lines)
    width = len(lines[0])

    # Candidate shapes of each tile.
    domains: dict[tuple[int, int], set[str]] = {}

    for row in range(height):
        for col in range(width):
            tile = lines[row][col]
            domains[row, col] = (
                set(CONNECTIONS) if tile == "." else {tile}
            )

    changed = True

    # Remove inconsistent candidates until a fixed point is reached.
    while changed:
        changed = False

        for row in range(height):
            for col in range(width):
                candidates = domains[row, col]
                remaining = set()

                for candidate in candidates:
                    valid = True

                    for dr, dc in DIRECTIONS:
                        nr = row + dr
                        nc = col + dc
                        direction = (dr, dc)

                        # Out of the board: no connection allowed.
                        if not (0 <= nr < height and 0 <= nc < width):
                            if direction in get_connections(candidate):
                                valid = False
                                break

                            continue

                        neighbors = domains[nr, nc]

                        # At least one neighbor candidate must fit.
                        if not any(
                            can_connect(candidate, neighbor, direction)
                            for neighbor in neighbors
                        ):
                            valid = False
                            break

                    if valid:
                        remaining.add(candidate)

                if remaining != candidates:
                    domains[row, col] = remaining
                    changed = True

    # Fill in every tile that has a single remaining candidate.
    repaired = [list(line) for line in lines]

    for (row, col), candidates in domains.items():
        if len(candidates) == 1 and repaired[row][col] == ".":
            repaired[row][col] = next(iter(candidates))

    return ["".join(line) for line in repaired]


def calculate_print_time(lines: list[str]) -> int:
    """Calculate the total printing time of all known traces.

    The position factor is 1 + row + 1000 * col.

    :param lines: repaired or partially repaired board
    :return: total printing time in microseconds
    """
    total = 0

    for row, line in enumerate(lines):
        for col, tile in enumerate(line):
            if tile in PRINT_TIMES:
                position_factor = 1 + row + 1000 * col
                total += PRINT_TIMES[tile] * position_factor

    return total


# =============================================================================
# Part 2: single closed circuit
# =============================================================================

class CircuitSolver:
    """Find a single closed circuit going through every tile.

    The solver combines:

    * work-queue constraint propagation (each vertex must have exactly
      two connected edges);
    * path-end tracking to forbid, in O(1), a premature cycle closure;
    * backtracking with a trail (no state copy);
    * branching in reading order of the grid.

    :param lines: initial board
    """

    def __init__(self, lines: list[str]) -> None:
        self.lines = lines

        # --- Graph ----------------------------------------------------------
        self.vertices: list[tuple[int, int]] = []
        self.adjacency: list[list[int]] = []
        self.direction_edge: list[dict[tuple[int, int], int]] = []
        self.edge_u: list[int] = []
        self.edge_v: list[int] = []
        self.edge_dir: list[tuple[int, int]] = []
        self._build_graph()

        count = len(self.vertices)
        self.vertex_count = count

        # --- Search state ---------------------------------------------------
        # State of each edge (UNKNOWN / DISCONNECTED / CONNECTED).
        self.states = [UNKNOWN] * len(self.edge_u)
        # Number of connected edges per vertex.
        self.degree = [0] * count
        # Number of undecided edges per vertex.
        self.unknown = [len(edges) for edges in self.adjacency]
        # For a path end: the other end of the same path.
        self.other = list(range(count))
        # Total number of connected edges.
        self.selected = 0
        # Journal of changes used for backtracking.
        self.trail: list[tuple[int, int, int, int, int]] = []
        # Queue of vertices to re-check.
        self.queue: list[int] = []

    # -------------------------------------------------------------------------
    # Graph construction
    # -------------------------------------------------------------------------

    def _build_graph(self) -> None:
        """Build the vertices (non-obstruction tiles) and the edges."""
        height = len(self.lines)
        width = len(self.lines[0])

        vertex_ids: dict[tuple[int, int], int] = {}

        for row in range(height):
            for col in range(width):
                if self.lines[row][col] != "#":
                    vertex_ids[row, col] = len(self.vertices)
                    self.vertices.append((row, col))

        self.adjacency = [[] for _ in self.vertices]
        self.direction_edge = [{} for _ in self.vertices]

        for vertex, (row, col) in enumerate(self.vertices):
            # Only right and down edges are created, so each edge
            # is created exactly once.
            for dr, dc in ((0, 1), (1, 0)):
                neighbor = vertex_ids.get((row + dr, col + dc))

                if neighbor is None:
                    continue

                edge = len(self.edge_u)
                self.edge_u.append(vertex)
                self.edge_v.append(neighbor)
                self.edge_dir.append((dr, dc))

                self.adjacency[vertex].append(edge)
                self.adjacency[neighbor].append(edge)

                self.direction_edge[vertex][dr, dc] = edge
                self.direction_edge[neighbor][-dr, -dc] = edge

    # -------------------------------------------------------------------------
    # Edge assignment, propagation and undo
    # -------------------------------------------------------------------------

    def _set_edge(self, edge: int, value: int) -> bool:
        """Set the state of an edge and update the data structures.

        A connected edge must never close a cycle, unless it is the
        very last edge of the circuit.

        :param edge: edge index
        :param value: CONNECTED or DISCONNECTED
        :return: False if the assignment creates a contradiction
        """
        state = self.states[edge]

        # Already decided: only check consistency.
        if state != UNKNOWN:
            return state == value

        u = self.edge_u[edge]
        v = self.edge_v[edge]

        # --- Disconnected edge ----------------------------------------------
        if value == DISCONNECTED:
            self.states[edge] = DISCONNECTED
            self.unknown[u] -= 1
            self.unknown[v] -= 1
            self.trail.append((edge, -1, 0, 0, 0))
            self.queue.append(u)
            self.queue.append(v)
            return True

        # --- Connected edge -------------------------------------------------
        if self.degree[u] >= 2 or self.degree[v] >= 2:
            return False

        end_u = self.other[u]
        end_v = self.other[v]
        closing = end_u == v

        # Closing a cycle is only allowed for the very last edge.
        if closing and self.selected != self.vertex_count - 1:
            return False

        self.states[edge] = CONNECTED
        self.unknown[u] -= 1
        self.unknown[v] -= 1
        self.degree[u] += 1
        self.degree[v] += 1
        self.selected += 1
        self.queue.append(u)
        self.queue.append(v)

        if closing:
            self.trail.append((edge, -1, 0, 0, 0))
            return True

        # Merge the two paths: update their ends.
        self.trail.append(
            (edge, end_u, self.other[end_u], end_v, self.other[end_v])
        )
        self.other[end_u] = end_v
        self.other[end_v] = end_u

        # An edge joining the two new ends would close a premature
        # cycle: forbid it.
        if self.selected < self.vertex_count - 1:
            for candidate in self.adjacency[end_u]:
                if self.states[candidate] != UNKNOWN:
                    continue

                if end_v in (self.edge_u[candidate], self.edge_v[candidate]):  # noqa: SIM102
                    if not self._set_edge(candidate, DISCONNECTED):
                        return False

        return True

    def _propagate(self) -> bool:
        """Propagate degree constraints until a fixed point is reached.

        Every vertex must end up with exactly two connected edges.

        :return: False if a contradiction is detected
        """
        queue = self.queue

        while queue:
            vertex = queue.pop()
            degree = self.degree[vertex]
            unknown = self.unknown[vertex]

            # Too many connections, or not enough edges left.
            if degree > 2 or degree + unknown < 2:
                queue.clear()
                return False

            if unknown == 0:
                continue

            # Two edges already connected: all the others are disconnected.
            if degree == 2:
                value = DISCONNECTED
            # Exactly enough edges left: all of them must be connected.
            elif degree + unknown == 2:
                value = CONNECTED
            else:
                continue

            for edge in self.adjacency[vertex]:
                if self.states[edge] == UNKNOWN and not self._set_edge(edge, value):
                    queue.clear()
                    return False

        return True

    def _assign(self, edge: int, value: int) -> bool:
        """Assign an edge, then propagate the consequences.

        :param edge: edge index
        :param value: CONNECTED or DISCONNECTED
        :return: False if a contradiction is detected
        """
        if not self._set_edge(edge, value):
            self.queue.clear()
            return False

        return self._propagate()

    def _undo(self, mark: int) -> None:
        """Undo the changes until the journal reaches the given size.

        :param mark: journal size to go back to
        """
        trail = self.trail

        while len(trail) > mark:
            edge, end_u, old_u, end_v, old_v = trail.pop()
            u = self.edge_u[edge]
            v = self.edge_v[edge]

            self.unknown[u] += 1
            self.unknown[v] += 1

            if self.states[edge] == CONNECTED:
                self.degree[u] -= 1
                self.degree[v] -= 1
                self.selected -= 1

                # Restore the path ends (not needed for a closing edge).
                if end_u >= 0:
                    self.other[end_u] = old_u
                    self.other[end_v] = old_v

            self.states[edge] = UNKNOWN

    # -------------------------------------------------------------------------
    # Initial constraints
    # -------------------------------------------------------------------------

    def _check_parity(self) -> None:
        """Check the parity condition of a Hamiltonian cycle on a grid.

        The grid is bipartite: both chessboard colors must have the
        same number of tiles.

        :raises ValueError: if the two colors are not balanced
        """
        even = sum((row + col) % 2 == 0 for row, col in self.vertices)

        if self.vertex_count == 0 or 2 * even != self.vertex_count:
            raise ValueError("No valid single closed circuit found")

    def _apply_fixed_tiles(self) -> None:
        """Apply the connections imposed by the existing traces.

        :raises ValueError: if the existing traces are incompatible
        """
        for vertex, (row, col) in enumerate(self.vertices):
            tile = self.lines[row][col]

            if tile == ".":
                continue

            required = get_connections(tile)

            for direction in DIRECTIONS:
                edge = self.direction_edge[vertex].get(direction)
                must_connect = direction in required

                if edge is None:
                    if must_connect:
                        raise ValueError(
                            f"Invalid connection at ({row}, {col})"
                        )
                    continue

                value = CONNECTED if must_connect else DISCONNECTED

                if not self._set_edge(edge, value):
                    raise ValueError("Incompatible existing connections")

        # Initial propagation from every vertex.
        self.queue.extend(range(self.vertex_count))

        if not self._propagate():
            raise ValueError("No valid single closed circuit found")

    # -------------------------------------------------------------------------
    # Search
    # -------------------------------------------------------------------------

    def solve(self) -> list[str]:
        """Run the search and return the repaired board.

        The search is an iterative DFS: each frame stores the journal
        size, the branching edge, the vertex and the value being tried.

        :return: completely repaired board
        :raises ValueError: if no valid circuit exists
        """
        self._check_parity()
        self._apply_fixed_tiles()

        # Each frame: [journal size, edge, vertex, value tried].
        frames: list[list[int]] = []
        position = 0
        consistent = True

        while True:
            if consistent:
                # First vertex that still has undecided edges.
                while (
                    position < self.vertex_count
                    and self.unknown[position] == 0
                ):
                    position += 1

                # Everything is decided: the circuit is complete.
                if position == self.vertex_count:
                    return self._to_board()

                edge = next(
                    e for e in self.adjacency[position]
                    if self.states[e] == UNKNOWN
                )
                frames.append([len(self.trail), edge, position, CONNECTED])
                consistent = self._assign(edge, CONNECTED)
                continue

            # Backtrack: try the opposite value, otherwise go back up.
            while frames:
                frame = frames[-1]
                self._undo(frame[0])

                if frame[3] == CONNECTED:
                    frame[3] = DISCONNECTED
                    position = frame[2]
                    consistent = self._assign(frame[1], DISCONNECTED)
                    break

                frames.pop()
            else:
                raise ValueError("No valid single closed circuit found")

    # -------------------------------------------------------------------------
    # Board reconstruction
    # -------------------------------------------------------------------------

    def _to_board(self) -> list[str]:
        """Convert the selected edges back into trace shapes.

        :return: board as a list of strings
        :raises ValueError: if a trace configuration is invalid
        """
        directions: list[set[tuple[int, int]]] = [
            set() for _ in self.vertices
        ]

        for edge, state in enumerate(self.states):
            if state != CONNECTED:
                continue

            dr, dc = self.edge_dir[edge]
            directions[self.edge_u[edge]].add((dr, dc))
            directions[self.edge_v[edge]].add((-dr, -dc))

        repaired = [list(line) for line in self.lines]

        for vertex, (row, col) in enumerate(self.vertices):
            shape = SHAPES.get(frozenset(directions[vertex]))

            if shape is None:
                raise ValueError(
                    f"Invalid trace configuration at ({row}, {col})"
                )

            repaired[row][col] = shape

        return ["".join(line) for line in repaired]


def solve_circuit(lines: list[str]) -> list[str]:
    """Find a single closed circuit covering every trace.

    :param lines: initial board
    :return: completely repaired board
    :raises ValueError: if no valid circuit exists
    """
    return CircuitSolver(lines).solve()


# =============================================================================
# Entry points
# =============================================================================

def part1(data: str) -> int | str | None:
    """Solve part 1."""
    lines = parse(data)
    repaired = deduce_board(lines)

    return calculate_print_time(repaired)


def part2(data: str) -> int | str | None:
    """Solve part 2."""
    lines = parse(data)
    repaired = solve_circuit(lines)

    return calculate_print_time(repaired)
