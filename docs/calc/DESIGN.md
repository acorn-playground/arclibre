# Calculator: design notes

## The idea

A calculator that works "in the order typed" surprises people: 2 + 3 x 4 = gives
20, not 14. This one shows why. Above the number is a paper slip on which every
step is written out as a complete small sum:

    2 + 3 = 5
    5 × 4 = 20

The bottom line is the live one. After a sign is pressed it reads `5 ×`, so the
waiting sign is always visible; when the step is worked out the line is
completed, and the next step pushes it up. Three lines are kept. The slip is
right-aligned with the number below, so results sit in one column.

## Shape and arrangement

    +--------------------------------------------+
    |                      12.5 + 7.25 = 19.75   |
    |                           19.75 × 4 = 79   |
    |                                     79 ÷   |
    | [C] [                                  3 ] |
    |                                            |
    | [5] [6] [7] [8] [9] [ ]   [+] [-]   [   ]  |
    | [0] [1] [2] [3] [4] [.]   [×] [÷]   [ = ]  |
    +--------------------------------------------+

- The window is low and wide (720 x 424 OS units), because whole sums need
  width. It fits a 640 x 256 mode with room for the icon bar.
- The digits are in two rows in counting order, not a telephone or keypad
  block. Each upper key is the one below it plus five. People who want a
  keypad have a real one, and it works.
- Below the number, a sum is made from left to right: digits, sign, equals.
  Wider gaps separate the three groups.
- The point and the equals sign are two rows tall. They close their groups and
  are easy to hit.
- `C` is beside the number it clears, well away from the digits, so a slip of
  the mouse does not lose a sum.

## Colours

Dark blue case (8), cream paper (12) with finished lines in grey (5) and the
live line in black (7), white number panel (0), pale grey digits (1), light blue
signs (15), orange equals (14), white on red for clear (11). All are standard
desktop colours. Legends and shape carry the meaning, not colour, so it still
works in grey or two-colour modes. Edges are the Wimp's own (`R2` for sunken
panels, `R5` for keys), so the Wimp draws and presses the keys, and there is no
redraw code.

## Behaviour

- Up to 8 digits. Further digits are ignored. A result is rounded to 8 digits;
  100000000 or more is an `Error`. A result nearer to zero than 0.00000005
  shows as, and becomes, 0.
- After + or - the result is rounded to the decimal places of the numbers shown,
  so 1000.1 - 1000 is exactly 0.1 in spite of binary arithmetic. After × or ÷
  the spare digits are kept, so 1 ÷ 3 × 3 is 1.
- A second sign replaces the first. `=` straight after a sign drops the sign.
- After `=`, a digit starts a new sum and a sign carries on from the result.
- `C` clears everything, slip included.
- An error shows `Error` and the slip shows the step that caused it.
- Any click in the window takes the input focus (with no visible caret).
- The window keeps its position when closed. If the screen mode has changed and
  it no longer fits, it is centred when next opened.
- A program error offers OK (carry on) and Cancel (quit).

## Originality

This was designed from the brief alone, with no other calculator or source
looked at. Choices made to avoid the familiar pattern of calculators in general:

- a wide, low window, not a tall one;
- two rows of five digits, not a 7-8-9 block with a column of signs beside it;
- complete sums on a slip, not a bare number;
- clear beside the display, not among the keys.

The 7-8-9 block was the first arrangement considered. It was dropped because
almost every calculator has it. What remains common is only what the brief
fixes: the legends, the number shown at the right of its panel, and the Wimp's
usual icon bar behaviour.

## Checking

These notes were written with the program, before it had been run. It has since been
run in the ROM: see [the results](RESULTS.md).

For the compactor: the two `ON ERROR` lines must stay on lines of their own,
since BASIC takes the rest of the line as the handler.
