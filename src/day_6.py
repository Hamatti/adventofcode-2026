# /// script
# requires-python = ">=3.14"
# dependencies = [
#     "networkx>=3.7",
#     "types-networkx>=3.6.1.20261204",
# ]
# ///

from typing import Tuple, List
import math

import networkx as nx
from networkx.algorithms.distance_measures import center

from utils import read_input, Coordinate

type Grid = dict[Coordinate, str]


def mapper(line: str) -> Tuple[str, List[str]]:
    """
    Input consists of a light id, dash and
    a comma separated line of other light ids

    eg. 5-7,6,2
    which means that light 5 is connected to
    lights 7, 6 and 2.

    All light ids are numbers but we don't need
    to do any math with them so we can treat them
    as strings.
    """
    light_id, rest = line.split("-")
    connections = rest.split(",")

    return (light_id, connections)


def create_graph(lights: List[Tuple[str, List[str]]]) -> nx.Graph[str]:
    """
    Create a graph with all the lights and edges
    between them according to input data.
    """
    graph: nx.Graph[str] = nx.Graph()
    for light, connections in lights:
        for connection in connections:
            graph.add_edge(light, connection)
    return graph


def part_1() -> str:
    """
    Given light connections, find out which
    light is in the middle when all lights
    are laid out in a grid.
    """
    lights = read_input(6, mapper)
    graph = create_graph(lights)

    center_node = center(graph)
    return center_node[0]


def print_grid(grid: Grid):
    """
    Print a grid. If a value is None, print '.'
    instead.

    For debugging purposes.
    """
    height = max(coord.y for coord in grid) + 1
    width = max(coord.x for coord in grid) + 1
    for y in range(height):
        for x in range(width):
            if (v := grid.get(Coordinate(x, y))) is not None:
                print(v, end="")
            else:
                print(".", end="")
        print()


def initialise_grid(graph: nx.Graph[str]) -> Grid:
    """
    Given a graph, create a corresponding grid with
    corners populated with correct values and rest filled with None.
    """

    # Find corners
    c1, c2, c3, c4 = [node for node, degree in graph.degree() if degree == 2]

    # The distance from opposing corners to each other is longer than the distances
    # between adjacent corners so find out which corner needs to be opposite of c1
    d1_2 = len(nx.shortest_path(graph, c1, c2))
    d1_3 = len(nx.shortest_path(graph, c1, c3))
    d1_4 = len(nx.shortest_path(graph, c1, c4))
    corner_distances = [(c2, d1_2), (c3, d1_3), (c4, d1_4)]
    opposite_from_c1 = max(
        ((node, length) for node, length in corner_distances), key=lambda x: x[1]
    )[0]

    # The other two form the other pair of opposite corners
    other_opposites = [node for node in (c2, c3, c4) if node != opposite_from_c1]

    # Create a square grid where every coordinate points to an unknown light
    width = int(math.sqrt(len(graph.nodes)))
    grid = {}
    for y in range(width):
        for x in range(width):
            grid[Coordinate(x, y)] = None

    # Populate corners
    grid[Coordinate(0, 0)] = c1
    grid[Coordinate(width - 1, width - 1)] = opposite_from_c1
    grid[Coordinate(0, width - 1)] = other_opposites[0]
    grid[Coordinate(width - 1, 0)] = other_opposites[1]

    return grid


def fill_line(graph: nx.Graph[str], grid: Grid, y: int) -> Grid:
    """
    Given a graph, grid and a row,
    fill the row with correct lights based on the
    neighbors of the node in the graph.

    Then, fill the ends of the next row.
    """
    max_x = max(coord.x for coord in grid)
    first = grid[Coordinate(0, y)]
    last = grid[Coordinate(max_x, y)]

    # A straight line is always the shortest path
    path = nx.shortest_path(graph, first, last)
    assert path[0] == first and path[-1] == last

    # Fill in the missing pieces in the middle
    for x, node in zip(range(1, max_x), path[1:-1]):
        grid[Coordinate(x, y)] = node

    # If we're not on the penultimate or final row,
    # Find the last neighbour for first and last items
    # in the row and populate it to a position one row
    # below.
    if y < max_x - 1:
        below_first = [
            node for node in graph.neighbors(first) if node not in grid.values()
        ][0]
        grid[Coordinate(0, y + 1)] = below_first

        below_last = [
            node for node in graph.neighbors(last) if node not in grid.values()
        ][0]
        grid[Coordinate(max_x, y + 1)] = below_last
    return grid


def create_grid(graph: nx.Graph[str]) -> Grid:
    """
    Turns an undirected graph into a 2D cartesian grid.

    First, it populates the corners and then fills each row.
    """
    grid = initialise_grid(graph)
    width = int(math.sqrt(len(graph.nodes)))
    for y in range(0, width):
        grid = fill_line(graph, grid, y)
    return grid


def rotate_grid(grid: Grid) -> Grid:
    """
    Rotates grid counter-clockwise.
    """
    new_grid = dict()
    max_x = max(c.x for c in grid)
    for coord in grid:
        new_x = coord.y
        new_y = max_x - coord.x
        new_coord = Coordinate(new_x, new_y)
        new_grid[new_coord] = grid[coord]
    return new_grid


def flip_grid(grid: Grid, /, horizontal=True) -> Grid:
    """
    Flips a 2D grid either horizontally or vertically.
    """
    new_grid = dict()
    max_x = max(c.x for c in grid)
    for coord in grid:
        if horizontal:
            new_x = max_x - coord.x
            new_y = coord.y
        else:
            new_y = max_x - coord.y
            new_x = coord.x
        new_coord = Coordinate(new_x, new_y)
        new_grid[new_coord] = grid[coord]
    return new_grid


def is_correct_orientation(grid: Grid, target_lights: dict[str, Coordinate]) -> bool:
    """
    A grid is aligned if the positions of the target coordinates
    are in the same position in relation to each other in both the target
    and the grid.
    """

    lights = []
    for light_id in target_lights:
        light = [
            (coord, value) for (coord, value) in grid.items() if value == light_id
        ][0]
        lights.append(light)

    sorted_by_x = [val for _, val in sorted(lights, key=lambda x: x[0].x)]
    sorted_by_y = [val for _, val in sorted(lights, key=lambda x: x[0].y)]

    correct_x_order = [
        light_id
        for light_id, _ in sorted(target_lights.items(), key=lambda item: item[1].x)
    ]
    correct_y_order = [
        light_id
        for light_id, _ in sorted(target_lights.items(), key=lambda item: item[1].y)
    ]

    return sorted_by_x == correct_x_order and sorted_by_y == correct_y_order


def shift(grid: Grid, target_lights: dict[str, Coordinate]) -> Grid:
    """
    Shifts grid coordinates based on target coordinate values.
    """
    lights = []
    for light_id in target_lights:
        light = [coord for (coord, value) in grid.items() if value == light_id][0]
        lights.append(light)

    target_coordinates = list(target_lights.values())
    new_grid = {}
    dx = abs(lights[0].x - target_coordinates[0].x)
    dy = abs(lights[0].y - target_coordinates[0].y)
    for coord in grid:
        x = coord.x
        y = coord.y
        new_grid[Coordinate(x=x + dx, y=y + dy)] = grid[coord]
    return new_grid


def part_2() -> Coordinate:
    """
    What is the coordinate of light with id of '2026'
    if the grid is rotated and aligned so that it matches
    provided target_coordinates
    """
    example = False
    lights = read_input(6, mapper, example)
    if example:
        target_id = "7"
        target_coordinates = {
            "1": Coordinate(11, 20),
            "2": Coordinate(10, 22),
            "3": Coordinate(12, 20),
        }
    else:
        target_id = "2026"
        target_coordinates = {
            "1": Coordinate(47, 30),
            "2": Coordinate(29, 59),
            "3": Coordinate(56, 35),
        }

    graph = create_graph(lights)
    grid = create_grid(graph)

    rotations = 0
    while True:
        # Rotate counter-clockwise once
        grid = rotate_grid(grid)
        rotations += 1
        if is_correct_orientation(grid, target_coordinates):
            break

        # Flip horizontal
        grid = flip_grid(grid, horizontal=True)
        if is_correct_orientation(grid, target_coordinates):
            break
        else:
            # Reset
            grid = flip_grid(grid, horizontal=True)

        # Flip vertical
        grid = flip_grid(grid, horizontal=False)
        if is_correct_orientation(grid, target_coordinates):
            break
        else:
            # Reset
            grid = flip_grid(grid, horizontal=False)

        assert rotations <= 4, "Stuck in endless loop"

    grid = shift(grid, target_coordinates)
    result = [coord for coord, value in grid.items() if value == target_id][0]
    return result


if __name__ == "__main__":
    part_1_result = part_1()
    print(f"Part 1: {part_1_result}")
    assert part_1_result == "1555"

    part_2_result = part_2()
    print(f"Part 2: {part_2_result}")
    assert part_2_result == Coordinate(30, 50)
