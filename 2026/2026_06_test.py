import math
from collections import defaultdict, deque
from pathlib import Path
from typing import Dict, List, Set, Tuple


class Puzzle:
    """
    --- Day 6: Obscured Airfield ---

    Visibility from the storms is so bad that you don't even notice the towering
    control tower until you're almost right next to it. Although there haven't
    been any planes in or out recently, an entire delivery of pixie dust is
    still here from one of the last planes that made it in. Since it's not a
    very safe substance to handle, the Elves shoo you away while they transfer
    it to the train.

    Because no planes are flying, the airfield staff are taking this opportunity
    to install a completely new airfield lighting system. The lighting system is
    a large, square grid of lights; each light is connected to the orthogonally
    (not diagonally) adjacent lights by wires.

    There's just one problem: the lighting system is currently all tangled up,
    and the Elves are having trouble untangling it. Fortunately, it comes with
    an instruction manual (your puzzle input) which describes which lights are
    connected to which other lights.

    For example, suppose you had the following instruction manual:

    7-8
    6-9,8
    1-4,6
    5-7,6,2
    9-2,4
    3-1
    8-3

    Each line of text contains the ID of a light, a dash, and then a
    comma-separated list of other light IDs that the first light is connected
    to. So, the line 7-8 means "light 7 is connected to light 8", while the line
    5-7,6,2 means "light 5 is connected to light 7, light 6, and light 2" (but
    says nothing about whether lights 7, 6, or 2 are connected with each other).
    Connections aren't directional; 1-2 means the same thing as 2-1.

    Visually, the above example unfolds into the following shape:

    4--9--2
    |  |  |
    1--6--5
    |  |  |
    3--8--7

    To begin, the Elves would like to know the ID of the light which is exactly
    in the middle of the grid. In the above example, the ID of the light in the
    middle of the grid is 6.

    Analyze the wire connections described in the instruction manual. What is
    the ID of the light which is exactly in the middle of the grid?

    Your puzzle answer was 887.

    The first half of this puzzle is complete! It provides one gold star: *

    --- Part Two ---
    Based on your analysis, the Elves start to untangle the giant grid of lights
    and wires. Directly connected lights are all the same distance apart, and
    the wires neatly form squares with lights at the corners. However, they
    quickly realize a new problem: they don't know the correct orientation for
    the grid!

    Fortunately, the lighting system also comes with a method that can be used
    to set up the grid in exactly the correct orientation by putting the lights
    with IDs 1, 2, and 3 at specific coordinates:

    The light with ID 1 goes at coordinates 47,30.
    The light with ID 2 goes at coordinates 29,59.
    The light with ID 3 goes at coordinates 56,35.

    After flipping and rotating the grid appropriately to line up those lights
    at the necessary positions, the lighting system is correctly oriented.

    In the above example, if you were to instead place the light with ID 1 at
    11,20, place the light with ID 2 at 10,22, and place the light with ID 3 at
    12,20, then the light with ID 7 would end up at coordinates 12,22. (This
    example uses much smaller coordinates for light IDs 1, 2, and 3 because it
    unfolds into a much smaller shape than your actual input. Your actual input
    should use the three coordinates in the list above.)

    Once the lighting system is correctly positioned, what are the coordinates
    of the light with ID 2026?

    Your puzzle answer was 30,53.

    Both parts of this puzzle are complete! They provide two gold stars: **
    """


with open(Path(__file__).parent / "2026_06_input.txt") as fp:
    RAW_INPUT = fp.read().strip()


def build_graph(lines: List[str]) -> Dict[int, Set[int]]:
    graph = defaultdict(set)
    for line in lines:
        if not line.strip():
            continue
        head, rest = line.split("-", 1)
        for neighbor in rest.split(","):
            a, b = int(head), int(neighbor)
            graph[a].add(b)
            graph[b].add(a)  # connections are undirected
    return graph


def bfs_distances(graph: Dict[int, Set[int]], start: int) -> Dict[int, int]:
    distances = {start: 0}
    queue = deque([start])
    while queue:
        node = queue.popleft()
        for neighbor in graph[node]:
            if neighbor not in distances:
                distances[neighbor] = distances[node] + 1
                queue.append(neighbor)
    return distances


def center_light(lines: List[str]) -> int:
    graph = build_graph(lines)
    k = math.isqrt(len(graph))
    corners = [node for node, neighbors in graph.items() if len(neighbors) == 2]
    start = corners[0]
    dist_start = bfs_distances(graph, start)
    adjacent = next(c for c in corners if dist_start[c] == k - 1)
    dist_adjacent = bfs_distances(graph, adjacent)
    return next(
        node
        for node in graph
        if dist_start[node] == k - 1 and dist_adjacent[node] == k - 1
    )


def test_center_light():
    assert (
        center_light(["7-8", "6-9,8", "1-4,6", "5-7,6,2", "9-2,4", "3-1", "8-3"]) == 6
    )
    # My input
    assert center_light(RAW_INPUT.splitlines()) == 887


def grid_coordinates(graph: Dict[int, Set[int]]) -> Dict[int, Tuple[int, int]]:
    k = math.isqrt(len(graph))
    corners = [node for node, neighbors in graph.items() if len(neighbors) == 2]
    start = corners[0]
    dist_start = bfs_distances(graph, start)
    adjacent = next(c for c in corners if dist_start[c] == k - 1)
    dist_adjacent = bfs_distances(graph, adjacent)
    coordinates = {}
    for node in graph:
        row = (dist_start[node] + dist_adjacent[node] - (k - 1)) // 2
        coordinates[node] = (row, dist_start[node] - row)
    return coordinates


def light_coordinates(
    lines: List[str], light_id: int, anchors: Dict[int, Tuple[int, int]]
) -> Tuple[int, int]:
    coordinates = grid_coordinates(build_graph(lines))

    def orient(row: int, col: int, swap: bool, sx: int, sy: int) -> Tuple[int, int]:
        a, b = (col, row) if swap else (row, col)
        return (sx * a, sy * b)

    first = next(iter(anchors))
    fr, fc = coordinates[first]
    for swap in (False, True):
        for sx in (1, -1):
            for sy in (1, -1):
                base = orient(fr, fc, swap, sx, sy)
                shift = (anchors[first][0] - base[0], anchors[first][1] - base[1])
                oriented = {
                    node: (
                        orient(r, c, swap, sx, sy)[0] + shift[0],
                        orient(r, c, swap, sx, sy)[1] + shift[1],
                    )
                    for node, (r, c) in coordinates.items()
                }
                if all(oriented[a] == anchors[a] for a in anchors):
                    return oriented[light_id]
    raise ValueError("anchors do not match any orientation of the grid")


def test_light_coordinates():
    sample = ["7-8", "6-9,8", "1-4,6", "5-7,6,2", "9-2,4", "3-1", "8-3"]
    assert light_coordinates(sample, 7, {1: (11, 20), 2: (10, 22), 3: (12, 20)}) == (
        12,
        22,
    )
    # My input
    anchors = {1: (47, 30), 2: (29, 59), 3: (56, 35)}
    assert light_coordinates(RAW_INPUT.splitlines(), 2026, anchors) == (30, 53)
