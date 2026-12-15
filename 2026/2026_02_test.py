from pathlib import Path
from typing import List
from collections import defaultdict


class Puzzle:
    """
    --- Day 2: Fulminating Farmland ---
    You ride the train to its first stop: a large farm surrounded by fields. The
    Elves explain that you're not actually here for anything the farm grows;
    apparently, this farm also collects thunder from passing storms. This
    explains the surprisingly rumbly crates being loaded onto the train.

    In an attempt to distance yourself from the noise, you take a walk and
    explore some of the farm. After a few minutes, you come across some Elves
    tinkering with an interesting-looking robot.

    From a brief conversation, you learn that the robot's job is to follow a
    long series of colorful waypoints, automatically watering, fertilizing, and
    weeding as it travels. The Elves are trying to figure out how far the
    robot's current program will take it.

    The waypoints appear in a repeating pattern of six colors: red (r), orange
    (o), yellow (y), green (g), blue (b), and violet (v). The robot starts at a
    red waypoint. So, the first few waypoints look like this:

    roygbvroygbvroygbvroygbvroygbvroygbvroygbvroygbv...

    The robot has a program (your puzzle input) which tells it which color of
    waypoint to go to next. The robot always goes to the very next waypoint of
    the indicated color. So, if the robot were at a red waypoint, an instruction
    of o would cause it to travel a distance of 1 (to the waypoint directly in
    front of it), while an instruction of r would cause it to travel a distance
    of 6 before it found the next red waypoint.

    For example, using ^ to mark the robot's current position, suppose the robot
    had a program of obbvb:

    roygbvroygbvroygbvroygbvroygbvroygbvroygbvroygbv
    ^ initial robot position

    roygbvroygbvroygbvroygbvroygbvroygbvroygbvroygbv
    ^ robot travels distance 1 to next orange waypoint

    roygbvroygbvroygbvroygbvroygbvroygbvroygbvroygbv
        ^ robot travels distance 3 to next blue waypoint

    roygbvroygbvroygbvroygbvroygbvroygbvroygbvroygbv
            ^ robot travels distance 6 to next blue waypoint

    roygbvroygbvroygbvroygbvroygbvroygbvroygbvroygbv
            ^ robot travels distance 1 to next violet waypoint

    roygbvroygbvroygbvroygbvroygbvroygbvroygbvroygbv
                    ^ robot travels distance 5 to next blue waypoint

    After these instructions, the robot has traveled a total distance of 16.

    Here are a few more examples:

    A robot with program roygbv would travel a total distance of 11.
    A robot with program vbgyor would travel a total distance of 30.
    A robot with program vvvvvv would travel a total distance of 35.

    However, the robot's actual program is much longer. Starting at a red
    waypoint, what distance would the program cause the robot to travel?

    Your puzzle answer was 3660.

    The first half of this puzzle is complete! It provides one gold star: *

    --- Part Two ---

    Unfortunately, you've confirmed the Elves' suspicions: this program simply
    won't take the robot far enough.

    The Elves would just give the robot a longer program, but some of the keys
    on their keyboard are broken, so they can't type the letters they need. The
    only thing they can do is rearrange the colors in the existing program.

    However, they do know a trick for making the robot travel long distances.
    Whenever the robot is about to move, it should always get the instruction
    that would cause it to move the furthest. So, if the robot is at an orange
    waypoint, it would be best if the robot's next instruction were o (for
    distance 6); if there aren't any o instructions left, the next-best
    instruction would be r (for distance 5), and so on.

    So, your job is to rearrange the colors in the robot's program so that each
    color causes the robot to move as far as possible. For example, suppose the
    robot had an initial program of rybryb:

    The robot starts at a red waypoint.

    The first instruction in the rearranged program could be r (distance 6), y
    (distance 2), or b (distance 4), so the first instruction should be r.

    The next instruction could again be r (distance 6), y (distance 2), or b
    (distance 4), so the next instruction should be r.

    Next, there are no more r instructions left to use; the options are y
    (distance 2) or b (distance 4). So, the next instruction should be b.

    Now, the options are b (distance 6) or y (distance 4), so the next
    instruction should again be b.

    Finally, the only instructions left are all y, so the last two instructions
    will both be y (distance 4, then distance 6).

    So, the program rybryb could be rearranged into rrbbyy, giving a total
    distance of 32.

    Here are a few more examples:

    The program vrvbvg could be rearranged into rvvvbg, a total distance of 33.
    The program groovyyoyo could be rearranged for a total distance of 55.
    The program roygbvroygbvroygbv could be rearranged for a total distance of 103.

    Use the Elves' trick to rearrange the instructions in the program. Starting
    at a red waypoint, what distance would the rearranged program cause the
    robot to travel?

    Your puzzle answer was 6067.

    Both parts of this puzzle are complete! They provide two gold stars: **
    """


POSITIONS = {"r": 0, "o": 1, "y": 2, "g": 3, "b": 4, "v": 5}

with open(Path(__file__).parent / "2026_02_input.txt") as fp:
    RAW_INPUT = fp.read().strip()


def calc_distance(program: str) -> int:
    loops = 0
    position = 0
    for next in program:
        next_position = POSITIONS[next]
        if next_position <= position:
            loops += 1
            position = next_position
        else:
            position = next_position
    return loops * 6 + position


def test_distance():
    assert calc_distance("") == 0
    assert calc_distance("o") == 1
    assert calc_distance("r") == 6
    assert calc_distance("or") == 6
    # Examples from Part 1
    assert calc_distance("obbvb") == 16
    assert calc_distance("roygbv") == 11
    assert calc_distance("vbgyor") == 30
    assert calc_distance("vvvvvv") == 35
    # My input
    assert calc_distance(RAW_INPUT) == 3660


def calc_max_distance(program: str) -> int:
    position_counts = defaultdict(int)
    for next in program:
        position_counts[POSITIONS[next]] += 1
    new_program = (
        "r" * position_counts[0]
        + "v" * position_counts[5]
        + "b" * position_counts[4]
        + "g" * position_counts[3]
        + "y" * position_counts[2]
        + "o" * position_counts[1]
    )

    return calc_distance(new_program)


def test_max_distance():
    assert calc_max_distance("") == 0
    assert calc_max_distance("o") == 1
    assert calc_max_distance("r") == 6
    assert calc_max_distance("or") == 7
    assert calc_max_distance("rybryb") == 32
    assert calc_max_distance("vrvbvg") == 33
    assert calc_max_distance("groovyyoyo") == 55
    assert calc_max_distance("roygbvroygbvroygbv") == 103
    # My input
    assert calc_max_distance(RAW_INPUT) == 6067
