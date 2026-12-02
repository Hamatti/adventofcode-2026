from collections import Counter
from itertools import pairwise
from typing import List, Literal

from utils import read_input


def mapper(line: str) -> List[str]:
    """
    Input is a string of characters,

    eg. obbvb
    """
    return list(line)


def distance(waypoint_a: str, waypoint_b: str, order: List[str]) -> int:
    """
    Calculate the travel distance from waypoint_a to
    waypoint_b in order so that every step adds one distance
    and if it reaches the end, it wraps back again.
    """
    a_idx = order.index(waypoint_a)
    b_idx = order.index(waypoint_b)

    if a_idx < b_idx:
        return b_idx - a_idx
    else:
        return len(order) - a_idx + b_idx


def program_distance(program: List[str], order: List[str]) -> int:
    """
    Calculate total distance the program instructs the robot
    to take, given a list of instructions and the waypoint order.
    """
    travelled = 0
    for current, destination in pairwise(program):
        travelled += distance(current, destination, order)
    return travelled


def part_1() -> int:
    """
    Given a program (like "obbvb"),
    calculate how many steps does a robot
    following it take.
    """
    program = read_input(2, mapper)[0]
    order = ["r", "o", "y", "g", "b", "v"]
    return program_distance(["r"] + program, order)


def get_next_waypoint(current: str, available: dict[str, int], order: List[str]) -> str:
    """
    Given a starting waypoint and a dictionary of available waypoints
    and their counts, calculate the next waypoint that is the furthest
    away from current.
    """
    furthest_away: str = ""
    for waypoint in available:
        if furthest_away == "":
            furthest_away = waypoint
            continue

        if distance(current, waypoint, order) > distance(current, furthest_away, order):
            furthest_away = waypoint

    available[furthest_away] -= 1
    if available[furthest_away] == 0:
        del available[furthest_away]

    return furthest_away


def reprogram(program: List[str], order: List[str]) -> List[str]:
    """
    Given a program, reorganise its instructions so that each move
    takes the furthest amount of steps possible.
    """
    available = Counter(program)
    new_program = ["r"]
    while len(available) > 0:
        new_program.append(get_next_waypoint(new_program[-1], available, order))
    return new_program


def part_2() -> int:
    """
    If we reorganise the given program input in a way
    where each move takes maximum amount of steps possible,
    how far does the robot go.
    """
    program = read_input(2, mapper)[0]
    order = ["r", "o", "y", "g", "b", "v"]
    new_program = reprogram(program, order)
    return program_distance(new_program, order)


if __name__ == "__main__":
    part_1_result = part_1()
    print(f"Part 1: {part_1_result}")
    assert part_1_result == 3930

    part_2_result = part_2()
    print(f"Part 2: {part_2_result}")
    assert part_2_result == 6433
