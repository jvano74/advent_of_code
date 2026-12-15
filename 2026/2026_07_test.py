import re
from collections import Counter, defaultdict, deque
from fractions import Fraction
from pathlib import Path
from typing import Dict, List, Set, Tuple


class Puzzle:
    """
    --- Day 7: Lava Flows ---

    The Elves bring the train to a stop at the base of a large volcano. An
    entire barrel of quantum uncertainty has been buried here under the ash and
    volcanic rock for security reasons.

    For additional security reasons (and definitely not just because the Elf
    responsible for bringing the shovel forgot to bring the shovel), the Elves
    didn't bring the shovel.

    Fortunately, there is an emergency backup shovel nearby, which can be found
    by following the very convenient emergency backup shovel location
    instructions (your puzzle input) that one of the Elves keeps taped to the
    inside of his hat at all times.

    The location instructions describe a set of 2D locations, each named by a
    unique sequence of capital letters. The locations are described in the
    following ways:

    - X is at 123,456 means that location X is at coordinates 123,456.
    - Y is -2,+8 from X means that location Y's coordinates can be found by
      starting at location X and then going -2,+8 from there. (So, if X were at
      123,456, then Y would be at 121,464.)
    - Z is between X and Y means that location Z is exactly halfway between
      locations X and Y. (So, if X were at 123,456 and Y were at 121,464, then Z
      would be at 122,460.)

    For example:

    A is at 10606,13707 B is +17,-161 from A C is -91,+60 from D E is at
    10379,13888 G is +0,-0 from H SHOVEL is between F and C F is at 9960,13817 D
    is between E and B

    You can find the SHOVEL by following the instructions as necessary:

    - SHOVEL is between F and C. F is at 9960,13817, but C is unknown.
    - C is -91,+60 from D, but the location of D is unknown.
    - D is between E (at 10379,13888) and B (unknown).
    - B is +17,-161 from A (which is at 10606,13707). So, B must be at
      10623,13546.
    - Now that B and E are known, D must be exactly halfway between them at
      10501,13717.
    - That means C must be at 10410,13777 (-91,+60 from D).
    - Since SHOVEL is exactly halfway between F (9960,13817) and C, SHOVEL must
      be at 10185,13797.

    So, in this example, the SHOVEL is at 10185,13797.

    As he hands you the document from the inside of his hat, the Elf warns you
    to be careful; there are a lot of extra unrelated instructions in there for
    non-shovel things. What are the coordinates of the SHOVEL?

    Your puzzle answer was 11830,11144.

    The first half of this puzzle is complete! It provides one gold star: *

    --- Part Two --- 
    The Elves excitedly locate the shovel under a pile of excellent metamorphic
    rocks! Unfortunately, there's another problem.

    As an even further layer of security, the Elves also don't actually know
    where the barrel of quantum uncertainty was buried.

    Fortunately, the Elf who gave you the instructions remembers one important
    detail: they buried it under a giant X.

    Check your location instructions again. What are the coordinates of the X?

    Your puzzle answer was 12567,15474.

    Both parts of this puzzle are complete! They provide two gold stars: **
    """


with open(Path(__file__).parent / "2026_07_input.txt") as fp:
    RAW_INPUT = fp.read().strip()

SAMPLE = [
    "A is at 10606,13707",
    "B is +17,-161 from A",
    "C is -91,+60 from D",
    "E is at 10379,13888",
    "G is +0,-0 from H",
    "SHOVEL is between F and C",
    "F is at 9960,13817",
    "D is between E and B",
]

AT_RE = re.compile(r"^(\w+) is at (-?\d+),(-?\d+)$")
FROM_RE = re.compile(r"^(\w+) is ([+-]\d+),([+-]\d+) from (\w+)$")
BETWEEN_RE = re.compile(r"^(\w+) is between (\w+) and (\w+)$")


def parse_instructions(lines: List[str]) -> List[Tuple]:
    rules = []
    for line in lines:
        line = line.strip()
        if not line:
            continue
        if match := AT_RE.match(line):
            name, x, y = match.group(1), int(match.group(2)), int(match.group(3))
            rules.append(("at", name, (Fraction(x), Fraction(y))))
        elif match := FROM_RE.match(line):
            name = match.group(1)
            offset = (Fraction(int(match.group(2))), Fraction(int(match.group(3))))
            rules.append(("from", name, match.group(4), offset))
        elif match := BETWEEN_RE.match(line):
            name, first, second = match.group(1), match.group(2), match.group(3)
            rules.append(("between", name, first, second))
        else:
            raise ValueError(f"unrecognized instruction: {line!r}")
    return rules


def find_marker(lines: List[str], marker: str = "SHOVEL") -> Tuple[int, int]:
    # Each rule means: target = offset + sum(coefficient * source).
    rules = []
    dependencies: Dict[str, Set[int]] = defaultdict(set)
    known: Dict[str, Tuple[Fraction, Fraction]] = {}

    def add_rule(
        target: str,
        sources: Dict[str, Fraction],
        offset: Tuple[Fraction, Fraction] = (Fraction(0), Fraction(0)),
    ) -> None:
        index = len(rules)
        rules.append((target, sources, offset))
        for name in [target, *sources]:
            dependencies[name].add(index)

    for rule in parse_instructions(lines):
        kind = rule[0]
        if kind == "at":
            _, name, coordinates = rule
            add_rule(name, {}, coordinates)
        elif kind == "from":
            _, name, base, offset = rule
            # X is delta from Y: X = Y + delta, and Y = X - delta.
            add_rule(name, {base: Fraction(1)}, offset)
            add_rule(base, {name: Fraction(1)}, (-offset[0], -offset[1]))
        else:
            _, name, first, second = rule
            # A is between B and C: A is their midpoint, and B/C reflect
            # through A: B = 2A - C and C = 2A - B.
            add_rule(name, {first: Fraction(1, 2), second: Fraction(1, 2)})
            add_rule(first, {name: Fraction(2), second: Fraction(-1)})
            add_rule(second, {name: Fraction(2), first: Fraction(-1)})

    queue = deque(range(len(rules)))

    def learn(name: str, coordinates: Tuple[Fraction, Fraction]) -> None:
        if name not in known:
            known[name] = coordinates
            queue.extend(dependencies[name])

    while queue:
        target, sources, offset = rules[queue.popleft()]
        if target in known or not all(source in known for source in sources):
            continue
        x, y = offset
        for source, coefficient in sources.items():
            sx, sy = known[source]
            x += coefficient * sx
            y += coefficient * sy
        learn(target, (x, y))

    marker_x, marker_y = known[marker]
    return int(marker_x), int(marker_y)


def find_marker_linear(lines: List[str], marker: str = "SHOVEL") -> Tuple[int, int]:
    rules = parse_instructions(lines)
    indices: Dict[str, int] = {}

    def index(name: str) -> int:
        return indices.setdefault(name, len(indices))

    rows = []
    for rule in rules:
        kind = rule[0]
        if kind == "at":
            _, name, coordinates = rule
            coefficients = {index(name): Fraction(1)}
            rhs = coordinates
        elif kind == "from":
            _, name, base, offset = rule
            coefficients = {index(name): Fraction(1), index(base): Fraction(-1)}
            rhs = offset
        else:
            _, name, first, second = rule
            coefficients = {
                index(name): Fraction(2),
                index(first): Fraction(-1),
                index(second): Fraction(-1),
            }
            rhs = (Fraction(0), Fraction(0))
        rows.append([coefficients, rhs])

    # Gauss-Jordan elimination. A pivot row is reduced against every other row,
    # so after elimination each pivot has a fixed value or depends only on free
    # variables. The marker is uniquely determined when its row has no free ones.
    pivots: Dict[int, Tuple[Dict[int, Fraction], Tuple[Fraction, Fraction]]] = {}
    while True:
        counts = Counter()
        best = None
        for position, (coefficients, rhs) in enumerate(rows):
            free = [variable for variable in coefficients if variable not in pivots]
            if not free:
                if rhs != (0, 0):
                    raise ValueError("the coordinates are inconsistent")
                continue
            counts.update(free)
            if best is None or len(free) < len(best[1]):
                best = (position, free)
        if best is None:
            break

        position, free = best
        variable = min(free, key=lambda value: counts[value])
        coefficients, rhs = rows.pop(position)
        factor = coefficients[variable]
        coefficients = {v: c / factor for v, c in coefficients.items()}
        rhs = (rhs[0] / factor, rhs[1] / factor)

        def eliminate(target_coefficients, target_rhs):
            if variable not in target_coefficients:
                return target_coefficients, target_rhs
            multiplier = target_coefficients[variable]
            for v, c in coefficients.items():
                value = target_coefficients.get(v, Fraction(0)) - multiplier * c
                if value:
                    target_coefficients[v] = value
                else:
                    target_coefficients.pop(v, None)
            target_rhs = (
                target_rhs[0] - multiplier * rhs[0],
                target_rhs[1] - multiplier * rhs[1],
            )
            return target_coefficients, target_rhs

        for row in rows:
            row[0], row[1] = eliminate(row[0], row[1])
        for pivot_variable, pivot in list(pivots.items()):
            pivot_coefficients, pivot_rhs = eliminate(pivot[0], pivot[1])
            pivots[pivot_variable] = (pivot_coefficients, pivot_rhs)
        pivots[variable] = (coefficients, rhs)

    marker_variable = indices.get(marker)
    if marker_variable is None or marker_variable not in pivots:
        raise ValueError(f"{marker!r} does not appear in the instructions")

    coefficients, (x, y) = pivots[marker_variable]
    free = {v: c for v, c in coefficients.items() if v != marker_variable}
    if free:
        raise ValueError(f"{marker!r} is not uniquely determined")
    if x.denominator != 1 or y.denominator != 1:
        raise ValueError(f"{marker!r} is not at integer coordinates")
    return int(x), int(y)


def test_find_marker():
    assert find_marker(SAMPLE) == (10185, 13797)
    # My input
    assert find_marker(RAW_INPUT.splitlines()) == (11830, 11144)


def test_find_x():
    # My input
    assert find_marker_linear(RAW_INPUT.splitlines(), marker="X") == (12567, 15474)
