from utils import read_input


def mapper(line: str) -> str:
    """
    Each line has label followed
    by a colon and space and then
    the value we care about.
    """
    return line.split(": ")[1]


def extend(seed: str, n: int) -> str:
    """
    From seed, picks a substring that starts
    at index n and is n+1 characters long.

    Returns the original seed with the substring
    is reversed and added to the end.
    """
    addition = seed[n : 2 * n + 1]
    return seed + addition[::-1]


def part_1() -> str:
    seed, start, length = read_input(8, mapper)
    start = int(start) - 1
    password_length = int(length)
    target_length = start + password_length

    n = 0
    while len(seed) < target_length:
        seed = extend(seed, n)
        n += 1

    password = seed[start : start + password_length]
    return password


def part_2() -> str:
    raise NotImplementedError()


if __name__ == "__main__":
    part_1_result = part_1()
    print(f"Part 1: {part_1_result}")
    assert part_1_result == "qvbdtwnjwqjdtwqv"

    part_2_result = part_2()
    print(f"Part 2: {part_2_result}")
