# SPDX-License-Identifier: Apache-2.0
"""Original 34 by 34 icons for !System and !Scrap.

Each function returns one Wimp palette digit in hex, or '.' for transparent.
Horizontal edges are two rows deep and start on an even row, so that dropping
the odd rows (for the 34 by 17 version) never loses one.
"""

SIZE = 34
CLEAR, BLACK, WHITE = ".", "7", "0"

# (colour, first row) for each box on the two shelves, left to right.
UPPER = (("8", 6), ("9", 4), ("b", 8), ("f", 6))
LOWER = (("a", 20), ("e", 24), ("8", 22), ("9", 20))


def _box(x, y, boxes, floor):
    """A row of boxes, 5 wide with a black right edge, standing on floor."""
    slot, across = divmod(x - 5, 6)
    colour, top = boxes[slot]
    if y < top:
        return "3"                                  # back of the shelves
    if across == 5 or y < top + 2:
        return BLACK
    if top + 4 <= y < top + 6 and 1 <= across <= 3:
        return WHITE                                # label
    return colour


def system_icon(x, y):
    """Shelves of coloured boxes: one shared store for many modules."""
    if x < 1 or x > 32:
        return CLEAR
    if x in (1, 32) or y < 2 or y > 31:
        return BLACK
    if x < 4 or x > 29 or y < 4 or y > 29 or y in (16, 17):
        return "e"                                  # wooden frame
    if x in (4, 29) or y in (18, 19):
        return BLACK
    return _box(x, y, UPPER, 16) if y < 16 else _box(x, y, LOWER, 30)


def _arrow(x, y, centre, points_down):
    """Is (x, y) in an arrow in rows 2 to 17? Heads are 11 wide."""
    if not 2 <= y <= 17:
        return False
    from_tip = 17 - y if points_down else y - 2
    half = from_tip * 5 // 7 if from_tip <= 7 else 2
    return abs(x - centre) <= half


def _outlined(shape, x, y):
    """1 for the shape, 2 for its black outline, 0 for neither."""
    if shape(x, y):
        return 1
    near = ((-1, 0), (1, 0), (0, -1), (0, 1), (0, -2), (0, 2))
    return 2 if any(shape(x + dx, y + dy) for dx, dy in near) else 0


def scrap_icon(x, y):
    """An open tray with one arrow going in and one coming out."""
    if y >= 20:                                     # front of the tray
        inset = (y - 20) // 6
        left, right = 1 + inset, 32 - inset
        if x < left or x > right:
            return CLEAR
        if x in (left, right) or y < 22 or y > 31:
            return BLACK
        return "c" if y < 24 else "1" if y < 28 else "2"
    for centre, down, colour in ((9, True, "a"), (24, False, "b")):
        part = _outlined(lambda px, py: _arrow(px, py, centre, down), x, y)
        if part:
            return colour if part == 1 else BLACK
    if y >= 14 and 3 <= x <= 30:                    # inside of the tray
        return BLACK if x in (3, 30) or y < 16 else "4"
    return CLEAR


if __name__ == "__main__":
    for icon in (system_icon, scrap_icon):
        for step in (1, 2):
            print(icon.__name__, "all rows" if step == 1 else "even rows")
            for row in range(0, SIZE, step):
                print("".join(icon(col, row) for col in range(SIZE)))
            print()
