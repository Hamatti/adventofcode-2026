# /// script
# requires-python = ">=3.14"
# dependencies = [
#     "numpy>=2.5.5",
# ]
# ///

from abc import ABC
from collections import deque, defaultdict
from dataclasses import dataclass
import re
from typing import List, Tuple, cast

import numpy as np


from utils import read_input, Coordinate, debug

EXACT = re.compile(r"(?P<location>[A-Z]+) is at (?P<x>\d+),(?P<y>\d+)")
RELATIVE = re.compile(
    r"(?P<location>[A-Z]+) is (?P<dx>[+|-]\d+),(?P<dy>[+|-]\d+) from (?P<target>[A-Z]+)"
)
BETWEEN = re.compile(r"(?P<location>[A-Z]+) is between (?P<a>[A-Z]+) and (?P<b>[A-Z]+)")

type Location = str


@dataclass
class AbstractInstruction(ABC):
    location: Location


@dataclass
class ExactInstruction(AbstractInstruction):
    """
    Represents a case where exact position
    of a location is known.
    """

    location: Location
    coordinate: Coordinate


@dataclass
class RelativeInstruction(AbstractInstruction):
    """
    Represents a case where position is known
    relative to another location.
    """

    location: Location
    dx: int
    dy: int
    target: Location


@dataclass
class BetweenInstruction(AbstractInstruction):
    """
    Represents a case where position is known
    as midway point between two other locations.
    """

    location: Location
    a: Location
    b: Location


def mapper(line: str) -> AbstractInstruction:
    """
    Inputs come in three flavours:
    - Exact location: `A is at 10606,13707`
    - Relative location: `B is +17,-161 from A`
    - Between locations: `SHOVEL is between F and C`

    Each map to an instruction class.
    """
    matches = EXACT.match(line)
    if matches:
        matches = matches.groupdict()
        return ExactInstruction(
            location=matches["location"],
            coordinate=Coordinate(int(matches["x"]), int(matches["y"])),
        )
    matches = RELATIVE.match(line)
    if matches:
        matches = matches.groupdict()
        return RelativeInstruction(
            location=matches["location"],
            dx=int(matches["dx"]),
            dy=int(matches["dy"]),
            target=matches["target"],
        )
    matches = BETWEEN.match(line)
    if matches:
        matches = matches.groupdict()
        return BetweenInstruction(
            location=matches["location"], a=matches["a"], b=matches["b"]
        )

    raise ValueError(f"Invalid instruction: {line}")


def midway(source: Coordinate, target: Coordinate) -> Coordinate:
    """
    Calculate a position exactly midway two coordinates
    """
    sx = source.x
    tx = target.x
    nx = sx - (sx - tx) // 2

    sy = source.y
    ty = target.y
    ny = sy - (sy - ty) // 2
    return Coordinate(nx, ny)


def create_maps(
    data: List[AbstractInstruction],
) -> Tuple[dict[str, AbstractInstruction], set[AbstractInstruction]]:
    """
    Given a list of instructions, creates two maps:
    - A dictionary where each location name maps to its instruction
    - A set of known locations
    """
    treasure_map = {}
    known_locations = set()
    for datapoint in data:
        treasure_map[datapoint.location] = datapoint
        if isinstance(datapoint, ExactInstruction):
            known_locations.add(datapoint.location)

    return treasure_map, known_locations


def handle_relative_instruction(
    current: RelativeInstruction,
    to_solve: deque,
    treasure_map: dict,
    known_locations: set,
):
    location = current.location
    target = current.target
    if target in known_locations:
        target = treasure_map[target]
        treasure_map[location] = ExactInstruction(
            location,
            Coordinate(
                target.coordinate.x + current.dx,
                target.coordinate.y + current.dy,
            ),
        )
        known_locations.add(location)
    else:
        if target not in to_solve:
            to_solve.append(target)
        if location not in to_solve:
            to_solve.append(location)


def handle_between_instruction(
    current: BetweenInstruction,
    to_solve: deque,
    treasure_map: dict,
    known_locations: set,
):
    loca = current.a
    locb = current.b
    location = current.location
    a = treasure_map[loca]
    b = treasure_map[locb]
    if loca in known_locations and locb in known_locations:
        new_location = midway(a.coordinate, b.coordinate)
        treasure_map[location] = ExactInstruction(location, new_location)
        known_locations.add(location)
    else:
        if loca not in known_locations and loca not in to_solve:
            to_solve.append(loca)
        if locb not in known_locations and locb not in to_solve:
            to_solve.append(locb)
        to_solve.append(location)


def find_target(
    target: Location, treasure_map: dict, known_locations: set
) -> Coordinate:
    to_solve = deque([target])
    while len(to_solve) > 0:
        location = to_solve.popleft()
        current = treasure_map[location]
        match current:
            case ExactInstruction():
                continue
            case RelativeInstruction():
                handle_relative_instruction(
                    current, to_solve, treasure_map, known_locations
                )
            case BetweenInstruction():
                handle_between_instruction(
                    current, to_solve, treasure_map, known_locations
                )
            case _:
                raise NotImplementedError(f"Unknown instruction, {current}")

    return treasure_map[target].coordinate


def part_1() -> Coordinate:
    data = read_input(7, mapper)
    treasure_map, known_locations = create_maps(data)

    return find_target("SHOVEL", treasure_map, known_locations)


def part_2() -> Coordinate:
    """
    Find X.

    I did not come up with this code, my understanding of linear algebra
    is not at a high enough level.

    Thanks Toni (https://github.com/lamperi/aoc/blob/main/2026/7/solve.py)
    for his MIT licensed solution that I mostly just copied.
    """
    data = read_input(7, mapper)

    # Collect all locations into a set
    locations = set()
    for instruction in data:
        match instruction:
            case ExactInstruction():
                locations.add(instruction.location)
            case RelativeInstruction():
                locations.add(instruction.location)
                locations.add(instruction.target)
            case BetweenInstruction():
                locations.add(instruction.location)
                locations.add(instruction.a)
                locations.add(instruction.b)
            case _:
                raise NotImplementedError()

    location_index = {v: i for i, v in enumerate(locations)}
    height = len(data)
    width = len(locations)

    # Something something linear algebra
    A = np.zeros((height, width), dtype=int)
    B = np.zeros((height, 2), dtype=int)
    rule = 0

    for instruction in data:
        match instruction:
            case ExactInstruction():
                A[rule, location_index[instruction.location]] = 1
                B[rule, :] = (instruction.coordinate.x, instruction.coordinate.y)
            case RelativeInstruction():
                A[rule, location_index[instruction.location]] = 1
                A[rule, location_index[instruction.target]] = -1
                B[rule, :] = instruction.dx, instruction.dy
            case BetweenInstruction():
                A[rule, location_index[instruction.location]] = -2
                A[rule, location_index[instruction.a]] = 1
                A[rule, location_index[instruction.b]] = 1
            case _:
                raise NotImplementedError()
        rule += 1

    # Oh look, we found X
    x, _, _, _ = np.linalg.lstsq(A, B)
    xspot = location_index["X"]
    x, y = x[xspot, :]
    return Coordinate(int(x), int(y))


if __name__ == "__main__":
    part_1_result = part_1()
    print(f"Part 1: {part_1_result}")
    assert part_1_result == Coordinate(x=13317, y=17582)

    part_2_result = part_2()
    print(f"Part 2: {part_2_result}")
    assert part_2_result == Coordinate(x=12080, y=15922)
