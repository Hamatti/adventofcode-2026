from collections import defaultdict, deque
import heapq
import math
from typing import List, Tuple
from utils import read_multisection_input, Coordinate, create_grid, print_color

type Grid = dict[Coordinate, str]

PATH = "."
CRYSTAL = "#"
ROBOT = "@"
SHELTER = "S"


class PathFindingException(Exception):
    pass


def section_mapper(section: str) -> Grid:
    """
    Each section is an independent grid
    """
    return create_grid([list(line) for line in section.splitlines()])


def print_grid(grid: Grid):
    height = max(coord.y for coord in grid) + 1
    width = max(coord.x for coord in grid) + 1

    for row in range(height):
        for col in range(width):
            cell = grid[Coordinate(col, row)]
            if cell == CRYSTAL:
                print_color(cell, "purple", end="")
            elif cell == ROBOT:
                print_color(cell, "green", end="")
            elif cell == SHELTER:
                print_color(cell, "red", end="")
            else:
                print(cell, end="")
        print()


def find_exit(grid: Grid, robot: Coordinate) -> Tuple[Coordinate, Coordinate]:
    """
    Every exit for a given robot is the closest
    shelter to down and right.
    """
    shelters = [
        (shelter, shelter.x - robot.x)
        for shelter, value in grid.items()
        if value == SHELTER
    ]
    return (
        robot,
        min(
            ((shelter, distance) for shelter, distance in shelters if distance > 0),
            key=lambda x: x[1],
        )[0],
    )


def reconstruct_path(
    came_from: dict[Coordinate, Coordinate], current: Coordinate
) -> List[Coordinate]:
    """
    Builds a path from end to start following
    the connections in the dictionary.
    """

    path = []
    while current in came_from:
        current = came_from[current]
        path.append(current)
    return path


def allowed_moves(position: Coordinate, grid: Grid) -> List[Coordinate]:
    """
    Returns all positions a robot can move.

    Robot moves one step at a time orthogonally
    and can only step on path and shelter tiles.
    """
    x = position.x
    y = position.y
    return [
        pos
        for pos in [
            Coordinate(x - 1, y),
            Coordinate(x + 1, y),
            Coordinate(x, y - 1),
            Coordinate(x, y + 1),
        ]
        if grid.get(pos) in (PATH, SHELTER)
    ]


def manhattan_distance(start: Coordinate, end: Coordinate) -> int:
    """
    Manhattan distance is the distance between two points
    in a 2D grid, traversed by moving orthogonally.
    """
    return abs(start.x - end.x) + abs(start.y - end.y)


def find_shortest_path_to_shelter(
    start: Coordinate, shelter: Coordinate, grid: Grid
) -> List[Coordinate]:
    """
    Using A* pathfinding algorithm, find the shortest path from
    robot's starting position to its shelter.
    """
    unsolved_positions = [(0.0, start)]
    path: dict[Coordinate, Coordinate] = {}

    steps_from_start: dict[Coordinate, float] = defaultdict(lambda: math.inf)
    steps_from_start[start] = 0

    # steps_to_shelter is our current best estimate for the distance from
    # start to finish if gone through node.
    steps_to_shelter: dict[Coordinate, float] = defaultdict(lambda: math.inf)
    steps_to_shelter[start] = manhattan_distance(start, shelter)

    while unsolved_positions:
        _, current = heapq.heappop(unsolved_positions)
        if current == shelter:
            return reconstruct_path(path, shelter)

        for neighbour in allowed_moves(current, grid):
            steps_to_neighbour = steps_from_start[current] + 1
            if steps_to_neighbour < steps_from_start[neighbour]:
                path[neighbour] = current
                steps_from_start[neighbour] = steps_to_neighbour
                steps_to_shelter[neighbour] = steps_to_neighbour + manhattan_distance(
                    neighbour, shelter
                )
                if neighbour not in unsolved_positions:
                    heapq.heappush(
                        unsolved_positions, (steps_to_shelter[neighbour], neighbour)
                    )

    # If we went through every possible position
    # but couldn't find the end, raise an exception
    raise PathFindingException("Could not find path to end")


def solve_grid(grid: Grid) -> int:
    """
    Calculates the steps taken by all robots
    in the grid to their shelters in shortest
    possible path.
    """
    robots = [coord for coord, cell in grid.items() if cell == ROBOT]
    robots_and_shelters = [find_exit(grid, robot) for robot in robots]
    steps = 0
    for robot, shelter in robots_and_shelters:
        path = find_shortest_path_to_shelter(robot, shelter, grid)
        steps += len(path)
    return steps


def distances_to_goal(
    shelters: List[Coordinate], grid: Grid
) -> defaultdict[Coordinate, int]:
    """
    For a list of shelters, calculates how far
    every other reachable tile is.
    """
    distances = defaultdict(int)
    for shelter in shelters:
        distances[shelter] = 0
    queue = deque(shelters)
    while queue:
        current = queue.popleft()
        for neighbour in allowed_moves(current, grid):
            if neighbour not in distances:
                queue.append((neighbour))
                distances[neighbour] = distances[current] + 1
    return distances


def get_next_moves(
    positions: Tuple[Coordinate, ...], grid: Grid
) -> Tuple[Tuple[Coordinate, ...]]:
    """
    For all robot locations, calculates where the robot would
    end up if instructed to move to each direction.
    """
    next_moves = []
    for dx, dy in [(0, 1), (0, -1), (1, 0), (-1, 0)]:
        robot_moves = []
        for current in positions:
            next_position = Coordinate(current.x + dx, current.y + dy)
            # Move if you can, otherwise stay put.
            if grid[next_position] == CRYSTAL:
                robot_moves.append(current)
            else:
                robot_moves.append(next_position)
        next_moves.append(tuple(robot_moves))

    return tuple(next_moves)


def find_shortest_broadcast_paths(grid: Grid):
    """
    Find the lowest amount of instructions given
    to all robots in a grid simultaneously
    so that they all reach their shelter
    at the same time.

    If a robot is given an instruction to move
    that they cannot follow, they stay put.
    """
    robots = tuple(position for position, tile in grid.items() if tile == ROBOT)
    shelters = [coord for coord, tile in grid.items() if tile == SHELTER]
    costs = distances_to_goal(shelters, grid)

    unsolved_positions = [(0, robots, 0)]
    best_distance = defaultdict(lambda: math.inf)
    while unsolved_positions:
        _, robot_positions, distance = heapq.heappop(unsolved_positions)
        if distance > best_distance[robot_positions]:
            continue
        if all(grid.get(robot) == SHELTER for robot in robot_positions):
            return distance
        next_distance = distance + 1
        for next_moves in get_next_moves(robot_positions, grid):
            if next_distance < best_distance[next_moves]:
                heapq.heappush(
                    unsolved_positions,
                    (
                        next_distance + max(costs[position] for position in next_moves),
                        next_moves,
                        next_distance,
                    ),
                )
                best_distance[next_moves] = next_distance

    # If we went through every possible position
    # but couldn't find the end, raise an exception
    raise PathFindingException("Could not find path to end")


def part_1() -> int:
    """
    Given multiple grids, calculate the shortest
    amount of steps in each grid for each robot to
    reach its shelter.

    Then multiply the steps per grid together for
    final score.
    """
    grids = read_multisection_input(10, [section_mapper])
    score = 1
    for grid in grids:
        steps_taken = solve_grid(grid)
        score *= steps_taken

    return score


def part_2() -> int:
    """
    In part 2, instead of instructing the robots individually,
    we can only broadcast instructions that all robots
    in the same grid will follow.

    Then multiply the steps per grid together for
    final score.
    """
    grids = read_multisection_input(10, [section_mapper])
    score = 1
    for grid in grids:
        steps_taken = find_shortest_broadcast_paths(grid)
        score *= steps_taken
    return score


if __name__ == "__main__":
    part_1_result = part_1()
    print(f"Part 1: {part_1_result}")
    assert part_1_result == 38849740800

    part_2_result = part_2()
    print(f"Part 2: {part_2_result}")
    assert part_2_result == 735112300
