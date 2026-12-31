# Brief: an original desk calculator for the RISC OS 3 desktop

Write one BBC BASIC V program, `Calc` (plain text, LF line ends, no line
numbers), and `DESIGN.md`, a page explaining your design choices. It will be
published under Apache-2.0 as new work.

## Originality

This must be your own design. Do not imitate, look up or recreate from memory
the calculator supplied with any version of RISC OS, or any other product's
calculator. Do not look at any files outside this directory, and do not use
the web. If you notice that a choice is following a calculator you remember,
choose differently and say so in DESIGN.md. Decide for yourself the window's
shape and proportions, the arrangement and grouping of the keys, the colours,
and how the display looks and behaves. It should look good and be pleasant to
use on a 1991 computer with a 16-colour desktop.

## What it must do

- Four functions: add, subtract, multiply, divide, with decimals and `=`.
  Operations run as they are entered (2 + 3 x 4 = gives 20).
- A clear key. Entering a number after `=` starts a new sum.
- Dividing by zero, or a result too big to show, shows the word `Error`;
  everything but clear is then ignored until clear is used.
- All of it works by mouse (Select) and by keyboard: digits, `.`, `+`, `-`,
  `*`, `/`, `=` or Return, and Delete for clear, on the main keys and the
  numeric keypad. Keys it does not use are passed on with Wimp_ProcessKey.
- No memory, percentage, square root or other functions.
- You may add to the display anything that helps with these four functions.

## How it fits the desktop

- Task name and window title: `Calculator`.
- An icon on the right of the icon bar using the sprite `!calc`, which is
  already in the Wimp sprite pool. Do not draw or replace it. Select on it
  opens the window, brings it to the front and gives it the input focus.
- Menu on the icon: `Info` (leading to a small information window) and `Quit`.
  The information window says the name `Calculator`, purpose `Desk calculator`,
  author `ArcLibre contributors`, version `2.00 (31 Dec 2026)`.
- One main window of fixed size, with Back and Close icons and a title bar.
  Closing it leaves the task running. It should open wholly on screen in a
  640 x 256 mode (1280 x 1024 OS units) and suit square-pixel modes too.
- Handles Wimp_Poll reasons properly: redraw (if you draw anything yourself),
  open, close, mouse click, key, menu selection, Message_Quit. Errors are
  reported with Wimp_ReportError and do not lose the task needlessly.
- Every key is an icon holding its own legend as text. The digits are `0` to
  `9`; use `.` `+` `-` `=`, CHR$215 for multiply, CHR$247 for divide, and `C`
  for clear. The number shown is an indirected text icon, which holds only the
  number or `Error`. (An automatic test finds icons by these texts.)

## Technical limits

- RISC OS 3.1-compatible Wimp (Wimp_Initialise 200 or 300), ARM2, BASIC V
  1.14. Standard 16 desktop colours by Wimp colour number; the system font
  only; no template, sprite or other files; the program builds its windows in
  memory. WimpSlot is 48K.
- Keep it compact: aim for under 7 KB of text, comments included.
- Start with at least 15 consecutive `REM` lines: `REM SPDX-License-Identifier:
  Apache-2.0`, `REM Copyright 2026 ArcLibre contributors.`, the usual short
  Apache-2.0 notice, and a few lines saying what the program is.
- A compactor renames variables and joins lines, so do not use EVAL, computed
  GOTO/GOSUB/RESTORE, or line numbers. Do not use inline assembler.
- You cannot run it here. Check your work by reading it carefully: block
  offsets, icon flags, SWI register use and string buffer lengths especially.
  Drawing a picture of the layout with a script of your own is a good check.
