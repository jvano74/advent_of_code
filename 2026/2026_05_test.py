import re
from pathlib import Path
from typing import List, Optional


class Puzzle:
    """
    --- Day 5: Rhythmic Factory ---

    You exit the mountain pass and turn the corner to arrive at some kind of
    large manufacturing facility. Although the facility produces a vast
    assortment of useful components, what you're here for today is multiple
    large tanks of magic smoke.

    The Elves don't need any help loading the magic smoke onto the train, so you
    spend a few minutes exploring the interesting machines in the facility. In
    one room, a group of Elves is struggling to operate what appears to be a
    normal microwave.

    As you approach, you discover that the Elves are just trying to figure out
    how to input the appropriate cook time for their lunch. Once you're close
    enough to read the button labels, you immediately realize the problem: this
    isn't actually a normal microwave at all. It's a fancy microwave.

    Fancy microwaves are similar to normal microwaves. They have a screen which
    can display digits, and they have buttons that let you input the cook time.
    However, one important difference is that fancy microwaves have unusual
    buttons (for optimized product experience ergonomics, apparently).

    The screen initially displays the value 0. The available buttons (your
    puzzle input) might be any of the following, where A and B are placeholders
    for numbers:

    - [A]: When pressed, appends A to the displayed value. (If the displayed value
    was 0, it is replaced with A instead.) So, if the screen currently shows 0,
    pushing [3] once would change the value to 3, and pushing it a second time
    would change the value to 33.

    - [*A]: When pressed, multiplies the displayed value by A. If the screen
    currently shows 0, pushing [*11] once would leave the value as 0; if the
    screen currently shows 123, pushing [*11] would change the value to 1353.

    - [/A]: When pressed, divides the displayed value by A, rounded down. If the
    screen currently shows 118, pushing [/7] would change the value to 16;
    pushing [/7] again would change the value to 2.

    - [A->B]: When pressed, replaces all instances of A in the displayed value
    with B. If the screen currently shows 101, pushing [1->8] would change the
    value to 808. If the screen currently shows 0, pushing [0->8] would change
    the value to 8.

    - [oct]: When pressed, replaces the displayed value with the digits of its
    octal representation. If the screen currently shows 123, pushing [oct] would
    change the value to 173; pushing [oct] a second time would change the value
    to 255.

    - [bksp]: When pressed, removes the rightmost digit of the displayed value.
    (If the displayed value only had one digit, the value becomes 0 instead.) If
    the screen currently shows 26, pushing [bksp] would change the value to 2;
    pushing [bksp] a second time would change the value to 0, and pushing [bksp]
    again would leave the value as 0.

    Rather than call you every time they want to cook something in the
    microwave, the Elves would like to know every number that they can reach
    with at most three button presses (starting from the screen displaying 0).

    For example, suppose the fancy microwave had these buttons:

    [9] [*9] [/2] [1->9] [oct] [bksp]

    Starting from 0, you could obtain the following numbers with at most three
    button presses (where each number is followed by an example method to obtain
    it):

    0: (no buttons pushed)
    1: [9][oct][bksp]
    2: [9][/2][/2]
    4: [9][/2]
    5: [9][oct][/2]
    8: [9][*9][bksp]
    9: [9]
    11: [9][oct]
    13: [9][oct][oct]
    36: [9][/2][*9]
    40: [9][*9][/2]
    49: [9][9][/2]
    81: [9][*9]
    89: [9][*9][1->9]
    99: [9][9]
    119: [9][oct][9]
    121: [9][*9][oct]
    143: [9][9][oct]
    729: [9][*9][*9]
    819: [9][*9][9]
    891: [9][9][*9]
    999: [9][9][9]

    The sum of all of these numbers (counting each distinct number only once) is 4268.

    Considering just the buttons on the Elves' fancy microwave, what is the sum
    of every number reachable in at most three button presses?

    Your puzzle answer was 24948.

    The first half of this puzzle is complete! It provides one gold star: *

    --- Part Two ---
    Sometimes, when their code is compiling, the Elves have time for more than
    three button presses. They'd like to know every number they can make using
    the buttons on the fancy microwave.

    Of course, even fancy microwaves have limits, regardless of what the fancy
    salespeople want you to believe. In this case, the fancy microwave's screen
    can only display at most four digits. As a safety feature, if a button would
    cause the value displayed by the screen to exceed four digits, that button
    instead does nothing.

    So, if the displayed value were 4096, pushing [*2] would change the value to
    8192. However, pushing [*2] while the screen shows 8192 would have no
    effect, leaving the displayed value as 8192.

    Consider the above example again. Starting from 0, you could obtain many
    different numbers with any number of button presses. The sum of every
    distinct number you could obtain is 35332647.

    What is the sum of every number reachable in any number of button presses?

    Your puzzle answer was 37933554.

    Both parts of this puzzle are complete! They provide two gold stars: *
    """


with open(Path(__file__).parent / "2026_05_input.txt") as fp:
    RAW_INPUT = fp.read().strip()

MY_INPUT = re.findall(r"\[([^\]]+)\]", RAW_INPUT)


def apply_button(value: int, button: str) -> int:
    if button == "oct":
        return int(format(value, "o"))
    if button == "bksp":
        text = str(value)
        return int(text[:-1]) if len(text) > 1 else 0
    if button.startswith("*"):
        return value * int(button[1:])
    if button.startswith("/"):
        return value // int(button[1:])
    if "->" in button:
        digits, replacement = button.split("->")
        return int(str(value).replace(digits, replacement))
    # digit-append button, e.g. "9"
    return int(button) if value == 0 else int(str(value) + button)


def test_apply_button():
    assert apply_button(0, "3") == 3
    assert apply_button(3, "3") == 33
    assert apply_button(0, "*11") == 0
    assert apply_button(123, "*11") == 1353
    assert apply_button(118, "/7") == 16
    assert apply_button(apply_button(118, "/7"), "/7") == 2
    assert apply_button(101, "1->8") == 808
    assert apply_button(0, "0->8") == 8
    assert apply_button(123, "oct") == 173
    assert apply_button(173, "oct") == 255
    assert apply_button(26, "bksp") == 2
    assert apply_button(2, "bksp") == 0
    assert apply_button(0, "bksp") == 0


def reachable_sum(
    buttons: List[str], presses: Optional[int] = 3, max_digits: Optional[int] = None
) -> int:
    if presses is None and max_digits is None:
        raise ValueError("presses=None requires max_digits to bound the search")
    seen = {0}
    frontier = {0}
    depth = 0
    while frontier and (presses is None or depth < presses):
        next_frontier = set()
        for value in frontier:
            for button in buttons:
                new_value = apply_button(value, button)
                if max_digits is not None and len(str(new_value)) > max_digits:
                    continue  # button does nothing (Part 2 four-digit safety feature)
                if new_value not in seen:
                    seen.add(new_value)
                    next_frontier.add(new_value)
        frontier = next_frontier
        depth += 1
    return sum(seen)


def test_reachable_sum():
    assert reachable_sum(["9", "*9", "/2", "1->9", "oct", "bksp"]) == 4268
    # My input
    assert reachable_sum(MY_INPUT) == 24948


def test_reachable_sum_part_two():
    buttons = ["9", "*9", "/2", "1->9", "oct", "bksp"]
    assert reachable_sum(buttons, presses=None, max_digits=4) == 35332647
    # My input
    assert reachable_sum(MY_INPUT, presses=None, max_digits=4) == 37933554
