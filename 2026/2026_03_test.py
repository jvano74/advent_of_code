from pathlib import Path
from typing import List
from itertools import combinations


class Puzzle:
    """
    --- Day 3: Foggy Forest ---

    The train comes to a stop in a large, misty forest. The Elves are here for
    petrichor, and they need the highest quality petrichor possible. The best
    petrichor comes from natural forests, but the Elves are having trouble
    remembering whether this part of the forest is natural or artificial.

    The local afforestation protocols call for trees in artificial forests to be
    somewhat evenly spaced, causing them to sometimes appear in predictable
    arrangements. Even if the forest has been left unattended for a while, these
    predictable arrangements can sometimes still be detected.

    That's where you come in. The Elves hand you a map of all of the trees in
    the area (your puzzle input).

    The map is a grid where each position either contains a tree (#) or just
    ground (.). Your job is to count the number of times that four trees occur
    exactly at the four corners of a grid-aligned square.

    For example, each of these small maps contains one square:

    #...#
    .....
    .....
    .....
    #...#

    .#..#
    .....
    .....
    .#..#
    .....

    .....
    .....
    .##.. .##.. .....

    #.### .##.# ##.## .#.#. .##.#

    These maps each contain two squares:

    #..# .##. .##. #..#

    #...#
    .....
    ..#.#
    .....
    #.#.#

    #...#..
    .......
    ..#...#
    .......
    #...#..
    .......
    ..#...#

    .##.. .##.# ..... #.##. ..##.

    This map contains 5 squares (four small and one large):

    #.#.#
    .....
    #.#.#
    .....
    #.#.#

    This map contains 30 squares:

    #####
    #####
    #####
    #####
    #####

    Analyze your map of all the trees in the area. How many squares does the map
    contain?

    Your puzzle answer was 277.

    The first half of this puzzle is complete! It provides one gold star: *

    --- Part Two ---

    As you're finishing your analysis, one of the Elves points out that the
    local afforestation protocols don't actually require that the trees be
    planted in a grid-aligned way. The resulting squares might be rotated!

    Your job is once again to count squares, but now, you'll need to include
    squares at any rotation. For example, these maps each contain one square:

    #...#
    .....
    .....
    .....
    #...#

    .#...
    ....#
    .....
    #....
    ...#.

    ..#..
    .....
    #...#
    .....
    ..#..

    ....#..
    .......
    #......
    .......
    ......#
    .......
    ..#....

    These maps each contain 6 squares (four small squares, a medium square, and
    a large square):

    #..#..#
    .......
    .......
    #..#..#
    .......
    .......
    #..#..#

    ..#....
    ....#..
    .#....#
    ...#...
    #....#.
    ..#....
    ....#..

    This map contains 5 squares:

    #.###
    .##.#
    ##.##
    .#.#.
    .##.#

    This map contains 196 squares:

    #######
    #######
    #######
    #######
    #######
    #######
    #######

    Analyze your map again. Allowing for rotated squares, how many squares does
    the map contain?

    Your puzzle answer was 1103.

    Both parts of this puzzle are complete! They provide two gold stars: **
    """


with open(Path(__file__).parent / "2026_03_input.txt") as fp:
    RAW_INPUT = fp.read().strip()


def count_squares(grid: List[str]) -> int:
    rows = [{col for col, cell in enumerate(row) if cell == "#"} for row in grid]
    squares = 0
    for top in range(len(rows)):
        for bottom in range(top + 1, len(rows)):
            side = bottom - top
            shared = rows[top] & rows[bottom]
            squares += sum(1 for col in shared if col + side in shared)
    return squares


def test_count_squares():
    # Each of these maps contains one square
    assert count_squares(["#...#", ".....", ".....", ".....", "#...#"]) == 1
    assert count_squares([".#..#", ".....", ".....", ".#..#", "....."]) == 1
    assert count_squares([".....", ".....", ".##..", ".##..", "....."]) == 1
    assert count_squares(["#.###", ".##.#", "##.##", ".#.#.", ".##.#"]) == 1
    # Each of these maps contains two squares
    assert count_squares(["#..#", ".##.", ".##.", "#..#"]) == 2
    assert count_squares(["#...#", ".....", "..#.#", ".....", "#.#.#"]) == 2
    assert (
        count_squares(
            [
                "#...#..",
                ".......",
                "..#...#",
                ".......",
                "#...#..",
                ".......",
                "..#...#",
            ]
        )
        == 2
    )
    assert count_squares([".##..", ".##.#", ".....", "#.##.", "..##."]) == 2
    # This map contains 5 squares (four small and one large)
    assert count_squares(["#.#.#", ".....", "#.#.#", ".....", "#.#.#"]) == 5
    # This map contains 30 squares
    assert count_squares(["#####"] * 5) == 30
    # My input
    assert count_squares(RAW_INPUT.splitlines()) == 277


def count_rotated_squares(grid: List[str]) -> int:
    trees = {
        (row, col)
        for row, line in enumerate(grid)
        for col, cell in enumerate(line)
        if cell == "#"
    }
    squares = 0
    for (r1, c1), (r2, c2) in combinations(trees, 2):
        dr, dc = r2 - r1, c2 - c1
        # Rotate side vector (dr, dc) by 90 degrees, both ways: (-dc, dr) / (dc, -dr)
        if (r1 - dc, c1 + dr) in trees and (r2 - dc, c2 + dr) in trees:
            squares += 1
        if (r1 + dc, c1 - dr) in trees and (r2 + dc, c2 - dr) in trees:
            squares += 1
    # Each square is found once per side, so it was counted 4 times
    return squares // 4


def test_count_rotated_squares():
    # Each of these maps contains one square (first is the axis-aligned carryover)
    assert count_rotated_squares(["#...#", ".....", ".....", ".....", "#...#"]) == 1
    assert count_rotated_squares([".#...", "....#", ".....", "#....", "...#."]) == 1
    assert count_rotated_squares(["..#..", ".....", "#...#", ".....", "..#.."]) == 1
    assert (
        count_rotated_squares(
            [
                "....#..",
                ".......",
                "#......",
                ".......",
                "......#",
                ".......",
                "..#....",
            ]
        )
        == 1
    )
    # Each of these maps contains 6 squares
    assert (
        count_rotated_squares(
            [
                "#..#..#",
                ".......",
                ".......",
                "#..#..#",
                ".......",
                ".......",
                "#..#..#",
            ]
        )
        == 6
    )
    assert (
        count_rotated_squares(
            [
                "..#....",
                "....#..",
                ".#....#",
                "...#...",
                "#....#.",
                "..#....",
                "....#..",
            ]
        )
        == 6
    )
    # This map contains 5 squares (axis-aligned count was 1)
    assert count_rotated_squares(["#.###", ".##.#", "##.##", ".#.#.", ".##.#"]) == 5
    # This map contains 196 squares
    assert count_rotated_squares(["#######"] * 7) == 196
    # My input
    assert count_rotated_squares(RAW_INPUT.splitlines()) == 1103
