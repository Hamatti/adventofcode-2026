from typing import Literal

from utils import Coordinate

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

type Board = dict[Coordinate, str]
type Neighbours = dict[
    Literal["top"] | Literal["down"] | Literal["right"] | Literal["left"], str | None
]


def check_connections(board: Board):
    for coord, trace in board.items():
        if trace == VERTICAL:
            if not is_vertical_ok(board, coord):
                print("Vertical pipe incorrect", coord)
                breakpoint()
        if trace == HORIZONTAL:
            if not is_horizontal_ok(board, coord):
                print("Horizontal pipe incorrect", coord)
                breakpoint()
        if trace == TOP_RIGHT:
            if not is_top_right_ok(board, coord):
                print("Top right incorrect", coord)
                breakpoint()
        if trace == TOP_LEFT:
            if not is_top_left_ok(board, coord):
                print("Top left incorrect", coord)
                breakpoint()
        if trace == BOTTOM_LEFT:
            if not is_bottom_left_ok(board, coord):
                print("Bottom left incorrect", coord)
                breakpoint()
        if trace == BOTTOM_RIGHT:
            if not is_bottom_right_ok(board, coord):
                print("Bottom right incorrect", coord)
                breakpoint()


def is_vertical_ok(board, coord) -> bool:
    return not (
        board.get(Coordinate(coord.x, coord.y - 1))
        not in set([VERTICAL, TOP_LEFT, TOP_RIGHT, DAMAGED])
        or board.get(Coordinate(coord.x, coord.y + 1))
        not in set([VERTICAL, BOTTOM_RIGHT, BOTTOM_LEFT, DAMAGED])
    )


def is_horizontal_ok(board, coord) -> bool:
    return not (
        board.get(Coordinate(coord.x - 1, coord.y))
        not in set([HORIZONTAL, TOP_LEFT, BOTTOM_LEFT, DAMAGED])
        or board.get(Coordinate(coord.x + 1, coord.y))
        not in set([HORIZONTAL, BOTTOM_RIGHT, TOP_RIGHT, DAMAGED])
    )


def is_top_right_ok(board, coord) -> bool:
    return not (
        board.get(Coordinate(coord.x - 1, coord.y))
        not in set([HORIZONTAL, TOP_LEFT, BOTTOM_LEFT, DAMAGED])
        or board.get(Coordinate(coord.x, coord.y + 1))
        not in set([VERTICAL, BOTTOM_RIGHT, BOTTOM_LEFT, DAMAGED])
    )


def is_top_left_ok(board, coord) -> bool:
    return not (
        board.get(Coordinate(coord.x + 1, coord.y))
        not in set([HORIZONTAL, TOP_RIGHT, BOTTOM_RIGHT, DAMAGED])
        or board.get(Coordinate(coord.x, coord.y + 1))
        not in set([VERTICAL, BOTTOM_RIGHT, BOTTOM_LEFT, DAMAGED])
    )


def is_bottom_left_ok(board, coord) -> bool:
    return not (
        board.get(Coordinate(coord.x + 1, coord.y))
        not in set([HORIZONTAL, TOP_RIGHT, BOTTOM_RIGHT, DAMAGED])
        or board.get(Coordinate(coord.x, coord.y - 1))
        not in set([VERTICAL, TOP_RIGHT, TOP_LEFT, DAMAGED])
    )


def is_bottom_right_ok(board, coord) -> bool:
    return not (
        board.get(Coordinate(coord.x - 1, coord.y))
        not in set([HORIZONTAL, TOP_LEFT, BOTTOM_LEFT, DAMAGED])
        or board.get(Coordinate(coord.x, coord.y - 1))
        not in set([VERTICAL, TOP_RIGHT, TOP_LEFT, DAMAGED])
    )


def draw_around(coord: Coordinate, board: Board):
    print(board.get(Coordinate(coord.x - 1, coord.y - 1), " "), end="")
    print(board.get(Coordinate(coord.x, coord.y - 1), " "), end="")
    print(board.get(Coordinate(coord.x + 1, coord.y - 1), " "))

    print(board.get(Coordinate(coord.x - 1, coord.y), " "), end="")
    print(board.get(Coordinate(coord.x, coord.y), " "), end="")
    print(board.get(Coordinate(coord.x + 1, coord.y), " "))

    print(board.get(Coordinate(coord.x - 1, coord.y + 1), " "), end="")
    print(board.get(Coordinate(coord.x, coord.y + 1), " "), end="")
    print(board.get(Coordinate(coord.x + 1, coord.y + 1), " "))


def debug_grid(board: Board):
    """
    Print the board for debugging.
    """
    height = max(coord.y for coord in board) + 1
    width = max(coord.x for coord in board) + 1
    for row in range(height):
        for col in range(width):
            print(board[Coordinate(col, row)], end="")
        print()
