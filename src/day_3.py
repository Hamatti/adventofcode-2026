from typing import List, Iterable
from utils import read_input, create_grid, Coordinate, print_color

from itertools import combinations

TREE = "#"
GROUND = "."

type Grid = dict[Coordinate, str]


def mapper(line: str) -> List[str]:
    """
    Each line representes a row in
    a grid.

    eg. #...#
    """
    return list(line)


def is_tree(cell: str) -> bool:
    """
    A cell is a tree if it's value
    is `TREE`
    """
    return cell == TREE


def print_grid(grid: Grid):
    """
    Debug grid creation by printing it in color.
    """
    height = max(coord.y for coord in grid) + 1
    width = max(coord.x for coord in grid) + 1
    for y in range(height):
        for x in range(width):
            if Coordinate(x, y) in grid:
                print_color(TREE, "green", end="")
            else:
                print_color(GROUND, "gray", end="")
        print()


def get_corners(top_left: Coordinate, width: int) -> List[Coordinate]:
    """
    For a given size of a square and top left coordinate,
    return all four corner coordinates.
    """
    x = top_left.x
    y = top_left.y
    return [
        top_left,
        Coordinate(x + width, y),
        Coordinate(x, y + width),
        Coordinate(x + width, y + width),
    ]


def count_squares(coord: Coordinate, grid: Grid) -> int:
    """
    A square is defined as having a tree in each corner.

    For any given coordinate, calculate how many
    regular squares it is top left corner of by checking
    for all possible widths.
    """
    max_width = max(coord.y for coord in grid) + 1

    squares = 0
    for width in range(1, max_width):
        if all(c in grid for c in get_corners(coord, width)):
            squares += 1
    return squares


def part_1() -> int:
    """
    Given a grid of GROUND and TREE tiles, calculate how many
    squares are formed by a tree in each corner.
    """
    grid: Grid = create_grid(read_input(3, mapper), predicate=is_tree)

    squares = 0
    for coordinate in grid:
        squares += count_squares(coordinate, grid)
    return squares


def count_all_squares(grid: Grid) -> int:
    """
    Given a sparse Grid, count how many
    squares, including "diagonal" squares
    are found where each corner of the square
    is a tree (present in the grid).
    """
    pairs = combinations(grid.keys(), 2)
    squares = 0
    for top_left, top_right in pairs:
        d_x = top_right.x - top_left.x
        d_y = top_right.y - top_left.y

        bottom_right = Coordinate(x=top_right.x - d_y, y=top_right.y + d_x)
        bottom_left = Coordinate(x=bottom_right.x - d_x, y=bottom_right.y - d_y)

        if all(c in grid for c in [top_left, top_right, bottom_right, bottom_left]):
            squares += 1
    return squares // 2  # Every square is found twice


def part_2() -> int:
    """
    Given a grid of GROUND and TREE tiles, calculate how many
    squares are formed by a tree in each corner. Squares can
    be in any orientation (including "diagonal" squares).
    """
    grid: Grid = create_grid(read_input(3, mapper), predicate=is_tree)

    squares = count_all_squares(grid)
    return squares


if __name__ == "__main__":
    part_1_result = part_1()
    print(f"Part 1: {part_1_result}")
    assert part_1_result == 427

    part_2_result = part_2()
    print(f"Part 2: {part_2_result}")
    assert part_2_result == 2675
