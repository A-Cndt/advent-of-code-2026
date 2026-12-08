"""Solution for day 08 of Advent of Code 2026."""

# =============================================================================
# 1. IMPORTS
# =============================================================================
from __future__ import annotations

# =============================================================================
# 2. CONFIGURATION
# =============================================================================
PART2_OFFSET = 100_000_000_000_000  # starting offset for part 2


# =============================================================================
# 3. PARSING
# =============================================================================
def parse(data: str) -> list[str]:
    """Parse the raw puzzle input.

    :param data: Raw content of the puzzle input.
    :return: Non-empty input lines.
    """
    return [line.strip() for line in data.strip().splitlines() if line.strip()]


# =============================================================================
# 4. STRING BUILDING HELPERS
# =============================================================================
def triangular(count: int) -> int:
    """Compute the sum of the integers from 1 to ``count``.

    :param count: Upper bound of the sum.
    :return: Sum ``1 + 2 + ... + count``.
    """
    return count * (count + 1) // 2


def grow_seed(seed: bytearray, step: int, target_length: int) -> int:
    """Grow the seed until it reaches a given length.

    At step ``k``, ``seed[k-1:2k-1]`` reversed is appended (same result as
    the original loop, where only the last iteration matters).

    :param seed: Seed, modified in place.
    :param step: Number of steps already performed.
    :param target_length: Minimum length to reach.
    :return: New number of steps performed.
    """
    while len(seed) < target_length:
        step += 1
        seed.extend(seed[step - 1:2 * step - 1][::-1])
    return step


def find_last_step(base_length: int, step: int, end: int) -> int:
    """Find the first step whose cumulative length reaches ``end``.

    Assumes that every following step appends exactly ``k`` characters.

    :param base_length: Seed length after ``step`` steps.
    :param step: Number of steps already performed.
    :param end: Length to reach (exclusive end of the password).
    :return: Smallest step ``k`` such that the length is >= ``end``.
    """
    done = triangular(step)

    def length_after(k: int) -> int:
        """Return the seed length after step ``k`` (regular regime)."""
        return base_length + triangular(k) - done

    # Binary search: first double the upper bound until it is large enough.
    high = step + 1
    while length_after(high) < end:
        high *= 2
    low = step + 1
    while low < high:
        mid = (low + high) // 2
        if length_after(mid) >= end:
            high = mid
        else:
            low = mid + 1
    return low


# =============================================================================
# 5. PASSWORD GENERATION
# =============================================================================
def get_pwd(
    lines: list[str],
    offset: int = 0,
) -> str:
    """Generate the password from the input configuration.

    The full string is never built: only its beginning is simulated, and
    far-away characters are retrieved by computing the block they belong to.

    :param lines: Parsed puzzle input.
    :param offset: Additional starting offset.
    :return: Generated password.
    """
    # --- Read the configuration --------------------------------------------
    seed_text = lines[0].split(":", maxsplit=1)[1].strip()
    start = int(lines[1].split(":", maxsplit=1)[1]) + offset
    pwd_length = int(lines[2].split(":", maxsplit=1)[1])

    first = start - 1            # (0-based) index of the first character
    end = first + pwd_length     # exclusive end index

    # Assumption: the seed is ASCII (one byte per character).
    seed = bytearray(seed_text.encode("ascii"))
    step = 0

    # --- Phase 1: truncated steps at the beginning (seed too short) --------
    # As long as seed[k-1:2k-1] is incomplete, simulate step by step.
    while len(seed) < end and len(seed) < 2 * step + 1:
        step = grow_seed(seed, step, len(seed) + 1)

    if len(seed) >= end:
        return seed[first:end].decode("ascii")

    # --- Phase 2: regular regime (each step appends k characters) ----------
    last_step = find_last_step(len(seed), step, end)

    # The prefix must cover every index read by step ``last_step``.
    step = grow_seed(seed, step, 2 * last_step - 1)
    prefix_length = len(seed)
    done = triangular(step)

    # --- Phase 3: read the requested characters ----------------------------
    result = bytearray(seed[first:min(end, prefix_length)])

    for position in range(max(first, prefix_length), end):
        # Search for the block ``k`` containing ``position``.
        low, high = step + 1, last_step
        while low < high:
            mid = (low + high) // 2
            if prefix_length + triangular(mid) - done > position:
                high = mid
            else:
                low = mid + 1
        block_start = prefix_length + triangular(low - 1) - done
        # The block is seed[low-1:2*low-1], reversed.
        result.append(seed[2 * low - 2 - (position - block_start)])

    return result.decode("ascii")


# =============================================================================
# 6. PUZZLE PARTS
# =============================================================================
def part1(data: str) -> str:
    """Solve part 1."""
    return get_pwd(parse(data))


def part2(data: str) -> str:
    """Solve part 2."""
    return get_pwd(parse(data), offset=PART2_OFFSET)
