from itertools import product
from queue import Queue
from typing import Tuple, List
import re

from utils import read_input


def mapper(line: str) -> List[str]:
    """
    Input is a collection of buttons,
    separated by spaces.

    eg. [9] [*9] [/2] [1->9] [oct] [bksp]
    """
    return line.split(" ")


def press_button(time: int, button: str) -> int:
    """
    There are six types of buttons:
    - [A] appends A to the current time
          (if time is 0, replace it instead)
    - [*A] multiplies time by A
    - [/A] divides time by A, rounding down to closest integer
    - [A->B] replaces all occurences of A with B in time
    - [oct] converts time to octal
    - [bksp] deletes last number in time
    """
    match button:
        case button if "*" in button:
            multiplier = int(re.findall(r"\d", button)[0])
            new_time = time * multiplier
            if new_time >= 10000:
                return time
            return new_time
        case button if "/" in button:
            divider = int(re.findall(r"\d", button)[0])
            return time // divider
        case button if "->" in button:
            a, b = re.findall(r"\d", button)
            return int(str(time).replace(a, b))
        case button if "oct" in button:
            new_time = int(oct(time).replace("0o", ""))
            if new_time >= 10000:
                return time
            return new_time
        case button if "bksp" in button:
            new_time = str(time)[:-1]
            if new_time == "":
                return 0
            else:
                return int(new_time)
        case _:
            append = re.findall(r"\d", button)[0]
            new_time = int(f"{time}{append}")
            if new_time >= 10000:
                return time
            return new_time


def part_1() -> int:
    """
    Starting with 0 and pressing all combinations of buttons
    up to three presses, calculate the sum of all times the
    microwave ends up in.
    """
    buttons = read_input(5, mapper)[0]
    sums = set()
    for presses in range(1, 4):
        for group in product(buttons, repeat=presses):
            time = 0
            for button in group:
                time = press_button(time, button)
            sums.add(time)

    return sum(sums)


def find_all_numbers(buttons: List[str]) -> set[int]:
    """
    Given a list of buttons, return a set of all
    times the microwave can end up in, given unlimited
    amount of presses.
    """
    q: Queue[Tuple[int, str]] = Queue()
    times: set[int] = set({0})
    solved: set[Tuple[int, str]] = set()

    # Add all initial possible button presses
    # starting with a time of 0
    for button in buttons:
        q.put((0, button))

    while not q.empty():
        time_and_button = q.get()
        time, button = time_and_button

        # If a starting time and button to press
        # has already been solved, we don't have
        # to press it again
        if time_and_button in solved:
            continue

        # Press the button and it to solved
        # and its result to times we've seen
        new_time = press_button(time, button)
        solved.add((time, button))
        times.add(new_time)

        # Add all next unsolved button presses
        # to our queue
        for button in buttons:
            time_and_button = (new_time, button)
            if time_and_button in solved:
                continue
            q.put(time_and_button)

    return times


def part_2() -> int:
    """
    You can now press the buttons unlimited times but
    the time display only shows four digits. If a time would
    go to five digits, the operation does not do anything.

    Returns the sum of all possible times the microwave
    display can end up in.
    """
    buttons = read_input(5, mapper)[0]
    return sum(find_all_numbers(buttons))


if __name__ == "__main__":
    part_1_result = part_1()
    print(f"Part 1: {part_1_result}")
    assert part_1_result == 27045

    part_2_result = part_2()
    print(f"Part 2: {part_2_result}")
    assert part_2_result == 40365486
