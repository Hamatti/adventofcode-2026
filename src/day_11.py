from typing import List

from utils import read_input


def mapper(line: str) -> List[str]:
    """
    Inputs are equations like
    acc = acc + 48 if acc < 460.

    For future pattern matching use case,
    split them by whitespace.
    """
    return line.split()


def run_program(program: List[List[str]], acc: int):
    """
    Executes given program with a starting value of acc.

    Returns value of acc at the end of the program.
    """
    for instruction in program:
        match instruction[2:]:
            case ("acc", "+", value, "if", "acc", "<", comparator):
                if acc < int(comparator):
                    acc += int(value)
            case (value, "+", "acc", "if", "acc", "<", comparator):
                if acc < int(comparator):
                    acc += int(value)
            case ("acc", "-", value, "if", "acc", "<", comparator):
                if acc < int(comparator):
                    acc -= int(value)
            case (value, "-", "acc", "if", "acc", "<", comparator):
                if acc < int(comparator):
                    acc = int(value) - acc

            case ("acc", "+", value, "if", "acc", ">", comparator):
                if acc > int(comparator):
                    acc += int(value)
            case ("acc", "-", value, "if", "acc", ">", comparator):
                if acc > int(comparator):
                    acc -= int(value)
            case (value, "+", "acc", "if", "acc", ">", comparator):
                if acc > int(comparator):
                    acc += int(value)
            case (value, "-", "acc", "if", "acc", ">", comparator):
                if acc > int(comparator):
                    acc = int(value) - acc

            case (constant, "-", "acc"):
                acc = int(constant) - acc
            case ("acc", "-", constant):
                acc -= int(constant)
            case ("acc", "+", constant) | (constant, "+", "acc"):
                acc += int(constant)
            case _:
                raise NotImplementedError(instruction)
    return acc


def part_1() -> int:
    """
    Returns location id for item 2026 by
    executing the input program.
    """
    program = read_input(11, mapper)
    location_id = run_program(program, acc=2026)

    return location_id


def part_2() -> int:
    raise NotImplementedError()


if __name__ == "__main__":
    part_1_result = part_1()
    print(f"Part 1: {part_1_result}")
    assert part_1_result == 20000939

    part_2_result = part_2()
    print(f"Part 2: {part_2_result}")
