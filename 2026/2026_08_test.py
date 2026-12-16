import re
from array import array
from bisect import bisect_right
from pathlib import Path
from typing import Sequence, Tuple


class Puzzle:
    """
    --- Day 8: Word Pass ---

    This mountain pass is the only entrance to a large underground neutrino
    collector, and so the Elves made sure to put a dedicated train station here
    for easy neutrino transportation.

    To access the facility, you need to know a special word which acts as the
    password for the pass. The pass password word used to be too easy to guess,
    so now the Elves instead generate it anticryptographically from a seed and
    some parameters (your puzzle input). Once generated, you can pass the pass
    password word challenge by passing the pass password word to the pass
    facility warden.

    The seed is a small string of letters that act as the starting point for the
    string extension algorithm. The algorithm lets you generate a much longer
    string of letters from the seed. The parameters tell you which letters in
    the much longer string are the actual password.

    The algorithm extends the seed into a much longer string over a series of
    steps. Each step takes the string from the previous step as input and
    produces a new, longer string. (On step 1, there is no previous step, and so
    its input is the seed.)

    On each step N (starting with N=1), find the N letters that start from the
    Nth letter in the string, and copy those letters in the reverse order to the
    end of the string. So, step 1 would use just the first letter of the string,
    step 2 would use the 2 letters starting with the 2nd letter in the string,
    step 3 would use the 3 letters starting with the 3rd letter in the string,
    and so on.

    For example, suppose you had the following situation:

    Seed: abcde
    Password start: 60
    Password length: 8

    First, use the algorithm to extend the seed until it is long enough to
    contain the password. In this diagram, ^ points at the letters that are
    about to be copied, and v points at where those letters ended up (in reverse
    order) after that step completed:

    Step 1:
    abcde
    ^    v
    abcdea

    Step 2:
    abcdea
     ^^   vv
    abcdeacb

    Step 3:
    abcdeacb
      ^^^   vvv
    abcdeacbedc

    Step 4:
    abcdeacbedc
       ^^^^    vvvv
    abcdeacbedccaed

    Step 5:
    abcdeacbedccaed
        ^^^^^      vvvvv
    abcdeacbedccaedebcae

    Step 6:
    abcdeacbedccaedebcae
         ^^^^^^         vvvvvv
    abcdeacbedccaedebcaecdebca

    Step 7:
    abcdeacbedccaedebcaecdebca
          ^^^^^^^             vvvvvvv
    abcdeacbedccaedebcaecdebcaaccdebc

    Step 8:
    abcdeacbedccaedebcaecdebcaaccdebc
           ^^^^^^^^                  vvvvvvvv
    abcdeacbedccaedebcaecdebcaaccdebcdeaccdeb

    Step 9:
    abcdeacbedccaedebcaecdebcaaccdebcdeaccdeb
            ^^^^^^^^^                        vvvvvvvvv
    abcdeacbedccaedebcaecdebcaaccdebcdeaccdebbedeaccde

    Step 10:
    abcdeacbedccaedebcaecdebcaaccdebcdeaccdebbedeaccde
             ^^^^^^^^^^                               vvvvvvvvvv
    abcdeacbedccaedebcaecdebcaaccdebcdeaccdebbedeaccdeacbedeaccd

    Step 11:
    abcdeacbedccaedebcaecdebcaaccdebcdeaccdebbedeaccdeacbedeaccd
              ^^^^^^^^^^^                                       vvvvvvvvvvv
    abcdeacbedccaedebcaecdebcaaccdebcdeaccdebbedeaccdeacbedeaccdceacbedeacc

    Once the string is long enough to contain the password, it can be read from
    the string based on the "Password start" and "Password length" parameters:

    Password starting at 60th letter, 8 letters long:
    abcdeacbedccaedebcaecdebcaaccdebcdeaccdebbedeaccdeacbedeaccdceacbedeacc
                                                               ^^^^^^^^

    So, in this example, the password is dceacbed.

    Using the seed, password start, and password length given to you by the
    Elves, what is the password?

    Your puzzle answer was hgtdcwscvstdcvhg.

    The first half of this puzzle is complete! It provides one gold star: *

    --- Part Two ---
    The pass facility warden says the pass password word does not pass. The
    Elves look worried for a moment, but then realize they forgot to tell you
    about a recent change to the security protocol:

    You need to add 100000000000000 to the "Password start" value.

    So, using the same example as before:

    Seed: abcde
    Password start: 60
    Password length: 8

    The actual password start value you would need to use in this example is
    100000000000060. After running the string extension algorithm a bit longer,
    you can find the correct password in the extended string by looking at the 8
    letters starting with the 100000000000060th letter: edebcaac.

    Add 100000000000000 to your password start. What is the new password?

    Your puzzle answer was tsvcwshgcdcwshgt.

    Both parts of this puzzle are complete! They provide two gold stars: **
    """


with open(Path(__file__).parent / "2026_08_input.txt") as fp:
    RAW_INPUT = fp.read().strip()


SAMPLE = """
    Seed: abcde
    Password start: 60
    Password length: 8
"""


def parse_input(raw_input: str) -> Tuple[str, int, int]:
    seed = re.search(r"\s*Seed: (\w+)", raw_input).group(1)
    start = int(re.search(r"\s*Password start: (\d+)", raw_input).group(1))
    length = int(re.search(r"\s*Password length: (\d+)", raw_input).group(1))
    return seed, start, length


def test_parse_input():
    assert parse_input(RAW_INPUT) == ("hwsvcdtg", 1510, 16)


def build_step_ends(seed_length: int, max_position: int) -> Sequence[int]:
    # ends[N] is the string length after N steps:
    # seed_length + N*(N+1)/2.
    ends = array("Q", [seed_length])
    step = 1
    while ends[-1] <= max_position:
        ends.append(ends[-1] + step)
        step += 1
    return ends


def character_at(seed: str, position: int, step_ends: Sequence[int]) -> str:
    """Return the character at 0-based position in the fully extended string."""
    base_length = step_ends[0]
    if position < base_length:
        return seed[position]

    # Find the first step whose extended string ends after this position.
    step = bisect_right(step_ends, position)
    previous_length = step_ends[step - 1]
    offset = position - previous_length

    # Step N appends the reverse of S[N-1 : 2N-1].
    # Appended offset k comes from original index 2N-2-k.
    original = 2 * step - 2 - offset
    return character_at(seed, original, step_ends)


def calculate_password(seed: str, start: int, length: int) -> str:
    end = start + length - 1
    step_ends = build_step_ends(len(seed), end - 1)
    return "".join(
        character_at(seed, position, step_ends) for position in range(start - 1, end)
    )


def test_calculate_password():
    # SAMPLE
    assert calculate_password(*parse_input(SAMPLE)) == "dceacbed"
    # My input
    assert calculate_password(*parse_input(RAW_INPUT)) == "hgtdcwscvstdcvhg"


def test_calculate_password_part_two():
    # SAMPLE
    seed, start, length = parse_input(SAMPLE)
    start += 100_000_000_000_000
    assert calculate_password(seed, start, length) == "edebcaac"

    # My input
    seed, start, length = parse_input(RAW_INPUT)
    start += 100_000_000_000_000
    assert calculate_password(seed, start, length) == "tsvcwshgcdcwshgt"
