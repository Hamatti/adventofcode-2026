from typing import List, Literal

from utils import read_input, Coordinate, create_grid

type Direction = Literal["top"] | Literal["down"] | Literal["right"] | Literal["left"]
type Trace = str
type Board = dict[Coordinate, Trace]
type Neighbours = dict[Direction, Trace | None]

DAMAGED = "."
OBSTRUCTION = "#"
VERTICAL = "|"
HORIZONTAL = "-"
TOP_LEFT = "F"
TOP_RIGHT = "7"
BOTTOM_LEFT = "L"
BOTTOM_RIGHT = "J"

NO_TOP = set([None, OBSTRUCTION, HORIZONTAL, BOTTOM_LEFT, BOTTOM_RIGHT])
NO_DOWN = set([None, OBSTRUCTION, HORIZONTAL, TOP_LEFT, TOP_RIGHT])
NO_LEFT = set([None, OBSTRUCTION, VERTICAL, TOP_RIGHT, BOTTOM_RIGHT])
NO_RIGHT = set([None, OBSTRUCTION, VERTICAL, TOP_LEFT, BOTTOM_LEFT])

CANT_CONNECT_TO = {"top": NO_TOP, "right": NO_RIGHT, "down": NO_DOWN, "left": NO_LEFT}

INPUT_MAP = {
    "|": VERTICAL,
    "-": HORIZONTAL,
    "F": TOP_LEFT,
    "7": TOP_RIGHT,
    "J": BOTTOM_RIGHT,
    "L": BOTTOM_LEFT,
    "#": OBSTRUCTION,
    ".": DAMAGED,
}

DIRECTIONS = set(["top", "right", "down", "left"])


def mapper(line: str) -> List[str]:
    """
    Each line is_forced a row in grid and each character
    maps to a constant in INPUT_MAP.
    """
    return [INPUT_MAP[ch] for ch in line]


def how_long_to_print(board: Board) -> int:
    """
    Calculates a print time of a board based on
    a formula of (1 + x + y) * base_time where
    x and y are coordinates and base_time is the
    cost of printing a specific trace.

    If a trace is damaged or obstructed, it
    does not cost anything.
    """
    print_times = {
        VERTICAL: 2,
        HORIZONTAL: 3,
        TOP_LEFT: 5,
        TOP_RIGHT: 7,
        BOTTOM_LEFT: 11,
        BOTTOM_RIGHT: 13,
    }
    print_time = 0
    for coord, trace in board.items():
        if trace in (DAMAGED, OBSTRUCTION):
            continue
        position_factor = 1 + (coord.x * 1000) + (coord.y)
        base_time = print_times[trace]
        print_time += position_factor * base_time
    return print_time


def fix_corners(board: Board) -> Board:
    """
    Fix traces in corners to be 90 degree angles.
    """
    max_y = max(coord.y for coord in board)
    max_x = max(coord.x for coord in board)

    if board[Coordinate(0, 0)] != OBSTRUCTION:
        board[Coordinate(0, 0)] = TOP_LEFT
    if board[Coordinate(0, max_y)] != OBSTRUCTION:
        board[Coordinate(0, max_y)] = BOTTOM_LEFT
    if board[Coordinate(max_x, 0)] != OBSTRUCTION:
        board[Coordinate(max_x, 0)] = TOP_RIGHT
    if board[Coordinate(max_x, max_y)] != OBSTRUCTION:
        board[Coordinate(max_x, max_y)] = BOTTOM_RIGHT

    return board


def get_neighbours(coord: Coordinate, board: Board) -> Neighbours:
    """
    Returns the orthogonal neighbours for a given coordinate
    or None if the coordinate lands outside the board
    """
    return {
        "top": board.get(Coordinate(coord.x, coord.y - 1), None),
        "right": board.get(Coordinate(coord.x + 1, coord.y), None),
        "down": board.get(Coordinate(coord.x, coord.y + 1), None),
        "left": board.get(Coordinate(coord.x - 1, coord.y), None),
    }


def can_connect_to_top(neighbours: Neighbours) -> bool:
    """
    Does the top neighbour have a trace pointing down?
    """
    return neighbours["top"] in set([VERTICAL, TOP_LEFT, TOP_RIGHT])


def can_connect_to_right(neighbours: Neighbours) -> bool:
    """
    Does the right neighbour have a trace pointing left?
    """
    return neighbours["right"] in set([HORIZONTAL, TOP_RIGHT, BOTTOM_RIGHT])


def can_connect_to_down(neighbours: Neighbours) -> bool:
    """
    Does the down neighbour have a trace pointing up?
    """
    return neighbours["down"] in set([VERTICAL, BOTTOM_LEFT, BOTTOM_RIGHT])


def can_connect_to_left(neighbours: Neighbours) -> bool:
    """
    Does the left neighbour have a trace pointing right?
    """
    return neighbours["left"] in set([HORIZONTAL, TOP_LEFT, BOTTOM_LEFT])


def is_forced(one: Direction, other: Direction, neighbours: Neighbours) -> bool:
    """
    Looking at the corresponding neighbours, find out if the trace can only
    be fixed one way.
    """
    one_trace = neighbours[one]
    other_trace = neighbours[other]
    return one_trace in CANT_CONNECT_TO[one] and other_trace in CANT_CONNECT_TO[other]


def find_forced_trace(neighbours: Neighbours) -> str:
    """
    If neighbouring traces make it possible to only
    have one trace in current position, return that.

    Otherwise return DAMAGED.
    """
    if is_forced("left", "right", neighbours):
        return VERTICAL

    if is_forced("top", "down", neighbours):
        return HORIZONTAL

    if is_forced("left", "down", neighbours):
        return BOTTOM_LEFT

    if is_forced("top", "right", neighbours):
        return TOP_RIGHT

    if is_forced("right", "down", neighbours):
        return BOTTOM_RIGHT

    if is_forced("top", "left", neighbours):
        return TOP_LEFT

    return DAMAGED


def find_trace(coord: Coordinate, board: Board) -> str:
    """
    Returns the currently knowable trace state
    based on the current board state.

    If a correct state cannot be figured out,
    return DAMAGED.
    """
    if board[coord] != DAMAGED:
        return board[coord]

    neighbours = get_neighbours(coord, board)

    if can_connect_to_top(neighbours):
        if can_connect_to_left(neighbours) or is_forced("right", "down", neighbours):
            return BOTTOM_RIGHT
        if can_connect_to_right(neighbours) or is_forced("left", "down", neighbours):
            return BOTTOM_LEFT
        if can_connect_to_down(neighbours) or is_forced("left", "right", neighbours):
            return VERTICAL
        return DAMAGED

    if can_connect_to_right(neighbours):
        if can_connect_to_top(neighbours) or is_forced("down", "left", neighbours):
            return BOTTOM_LEFT
        if can_connect_to_down(neighbours) or is_forced("top", "left", neighbours):
            return TOP_LEFT
        if can_connect_to_left(neighbours) or is_forced("top", "down", neighbours):
            return HORIZONTAL
        return DAMAGED

    if can_connect_to_down(neighbours):
        if can_connect_to_top(neighbours) or is_forced("left", "right", neighbours):
            return VERTICAL
        if can_connect_to_right(neighbours) or is_forced("left", "top", neighbours):
            return TOP_LEFT
        if can_connect_to_left(neighbours) or is_forced("top", "right", neighbours):
            return TOP_RIGHT
        return DAMAGED

    if can_connect_to_left(neighbours):
        if can_connect_to_right(neighbours) or is_forced("top", "down", neighbours):
            return HORIZONTAL
        if can_connect_to_top(neighbours) or is_forced("right", "down", neighbours):
            return BOTTOM_RIGHT
        if can_connect_to_down(neighbours) or is_forced("right", "top", neighbours):
            return TOP_RIGHT
        return DAMAGED

    return find_forced_trace(neighbours)


def fix_traces(board: Board) -> Board:
    """
    Fixes every damaged trace that can be fixed
    based on its immediate neighbours.
    """
    board = fix_corners(board)
    while True:
        to_fix = [coord for coord, trace in board.items() if trace == DAMAGED]
        changes = 0
        for coord in to_fix:
            new_trace = find_trace(coord, board)
            if new_trace != DAMAGED:
                changes += 1
            board[coord] = new_trace
        if changes == 0:
            break
    return board


def part_1() -> int:
    """
    Given a very broken ice cream
    machine PCB, fix what can be fixed
    by deducting the right parts
    based on immediate neighbours.

    Then calculate how long it takes
    to print the new board.
    """
    data = read_input(9, mapper)
    board = create_grid(data)

    board = fix_traces(board)
    print_time = how_long_to_print(board)

    return print_time


def part_2() -> int:
    """
    Part 1 took me the entire day
    so I need to postpone part 2
    to a future day."""
    raise NotImplementedError()


if __name__ == "__main__":
    part_1_result = part_1()
    print(f"Part 1: {part_1_result}")
    assert part_1_result == 8048844179

    part_2_result = part_2()
    print(f"Part 2: {part_2_result}")
