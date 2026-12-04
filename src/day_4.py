from utils import read_input
from typing import List
from itertools import cycle, batched

WILDCARD = "?"


def mapper(line: str) -> str:
    """
    Inputs are strings, eg. g??yvb?b.

    No processing needed.
    """
    return line


def is_wildcard_equal(substring: str, target: str) -> bool:
    """
    Two strings are wildcard equal if each character
    matches the corresponding one and wildcards match
    any character.
    """
    for ch1, ch2 in zip(substring, target):
        if ch1 == WILDCARD or ch2 == WILDCARD:
            continue
        if ch1 != ch2:
            return False
    return True


def is_substring_equal(substring: str, target: str) -> bool:
    """
    Checks if substring, repeated as needed,
    is equal to target. If repeating substring
    is longer than target, extra characters are
    ignored.

    >>> is_substring_equal('abba', 'abbaabbaab')
    True
    """
    for ch1, ch2 in zip(cycle(substring), target):
        if ch1 != ch2:
            return False
    return True


def barcode_cost(barcode: str) -> int:
    """
    Calculate the cheapest cost of a barcode
    by finding what's the shortest substring that
    can be repeated to match the rest.
    """
    for segment in range(1, len(barcode)):
        if is_substring_equal(barcode[:segment], barcode):
            return len(barcode[:segment])
    return len(barcode)


def generate_potential_barcodes(barcode: str) -> List[str]:
    """
    Given a barcode that can contain wildcards ("?"),
    generate all possible barcodes where ?s are replaced
    with values from the characters already in barcode.
    """
    # If there are no question marks,
    # there's only one option
    if WILDCARD not in barcode:
        return [barcode]

    # If all are question marks,
    # we can replace them all with a
    # single letter.
    #
    # I have arbitrarily chosen "o" as
    # my favourite.
    if all(ch == WILDCARD for ch in barcode):
        return ["o" * len(barcode)]

    # If there are only question marks
    # and an unique letter, return a
    # barcode full of that letter
    unique_instructions = set(barcode)
    unique_instructions.remove(WILDCARD)

    if len(unique_instructions) == 1:
        char = unique_instructions.pop()
        return [char * len(barcode)]

    potential_barcodes = []
    to_process = set([barcode])
    while to_process:
        processing = to_process.pop()
        if WILDCARD not in processing:
            potential_barcodes.append(processing)
            continue
        for ch in unique_instructions:
            to_process.add(processing.replace(WILDCARD, ch, 1))

    return potential_barcodes


def part_1() -> int:
    """
    We're given a list of barcodes that are missing some
    stripes (represented as wildcards ("?")).

    The cost to print a barcode is the length of an instruction
    that is repeated to get the correct barcode.

    Calculate the total cost to reprint all barcodes.
    """
    barcodes = read_input(4, mapper)
    cost = 0
    for barcode in barcodes:
        potential_barcodes = generate_potential_barcodes(barcode)
        cost += min(barcode_cost(barcode) for barcode in potential_barcodes)
    return cost


def combine(one: str, other: str) -> str:
    """
    Combine two wildcard equal strings
    so that all wildcards are replaced by
    the corresponding letter in the other
    string.
    """

    assert is_wildcard_equal(one, other)

    output = ""
    for a, b in zip(one, other):
        if a == WILDCARD:
            output += b
        elif b == WILDCARD:
            output += a
        else:
            output += a
    return output


def all_segments_match(segments: List[str]) -> bool:
    """
    Given a list of segments that can include wildcards,
    check that they all match with each other.
    """
    pattern = segments[0]
    for segment in segments:
        if not is_wildcard_equal(segment, pattern):
            return False

        pattern = combine(segment, pattern)
    return True


def part_2() -> int:
    """
    Instead of getting a list of different barcodes,
    it's only one that is combined by joining all the lines
    in input together.

    Calculate its reprint cost.
    """
    data = read_input(4, mapper)
    barcode = "".join(data)
    for segment_size in range(1, len(barcode)):
        segments = ["".join(batch) for batch in batched(barcode, segment_size)]
        if all_segments_match(segments):
            return segment_size

    return len(barcode)


if __name__ == "__main__":
    part_1_result = part_1()
    print(f"Part 1: {part_1_result}")
    assert part_1_result == 7918

    part_2_result = part_2()
    print(f"Part 2: {part_2_result}")
    assert part_2_result == 1738
