"""
Advent of Code 2026, day 1
https://adventofcode.com/2026/day/1
"""

from collections import Counter
from utils import read_input


def mapper(line: str) -> int:
    """
    The input is a number on each
    line and we need to do math on those
    numbers so let's parse it into an
    integer.

    eg. "74" -> 74
    """
    return int(line)


def part_1() -> int:
    """
    Our input is a list of container IDs
    and we need to find three most common
    IDs in the list.

    Our result is the product of these three
    IDs.
    """
    container_ids = read_input(1, mapper)
    counts = Counter(container_ids)
    most_common = counts.most_common(3)

    puzzle_solution = 1
    for container_id, count in most_common:
        puzzle_solution *= container_id
    return puzzle_solution


def part_2() -> int:
    """
    Our input is a list of container IDs
    and we need to find three least common
    IDs in the list.

    Our result is the product of these three
    IDs.
    """
    container_ids = read_input(1, mapper)
    counts = Counter(container_ids)
    least_common = counts.most_common()[-3:]

    puzzle_solution = 1
    for container_id, count in least_common:
        puzzle_solution *= container_id
    return puzzle_solution


if __name__ == "__main__":
    part_1_result = part_1()
    print(f"Part 1: {part_1_result}")
    assert part_1_result == 39288496

    part_2_result = part_2()
    print(f"Part 2: {part_2_result}")
    assert part_2_result == 102181716
