# ArcLibre !Calc

Acorn's RISC OS 3.11 `!Calc` was never published, so `src/ArcCalc` is new
Apache-2.0 ArcLibre code. Version 2.00 (31 December 2026) is an original design
that does not follow Acorn's layout, colours or display.

![The calculator after 7 × 6 and 2 + 3 × 4](calculator.png)

It was designed and written by a separate AI agent, which was given only
[a brief](BRIEF.md) of functions and technical limits, and reported reading no
other file. The brief was written by an AI session that had seen version 1.00.
[Its design notes](DESIGN.md) give the reasons for each choice. The icon is the
`!calc` sprite of the pinned Apache-2.0 Wimp sprites.

Version 1.00, in releases up to 0.10.0, followed the RISC OS 3 and RISC OS 2 user
guides and screenshots of 3.11.

- Window "Calculator", 720 × 424 OS units, Back and Close only, fixed size.
- A paper slip of three lines shows each step as a whole sum. The number is
  below it, with `C` beside it.
- Digits in two rows of five, then `.`, the four signs and `=`.
- Four functions, worked out in the order typed, with up to 8 digits. Division
  by zero, or a result of 100,000,000 or more, shows `Error` until C.
- Keyboard and keypad digits and signs, Return/Enter for `=`, Delete for C.
- Icon-bar icon on the right; its menu has Info and Quit.

`bas/Calc` is BBC BASIC text. `tools/build_calc.py` tokenises it with the ROM's
own BASIC 1.14 (`TEXTLOAD`, `SAVE` at the real F12 prompt, twice, identical),
numbers the leading licence REM lines 0, compacts it with the ArcLibre squish
tool (6,823 → 5,100 bytes, licence kept) and builds the ResourceFS block of
the `!Calc` wrapper module (`s/ArcCalc`, 5,632 bytes in all). It is registered
as `Resources:$.Apps.!Calc`.

The gate (in `tests/run_basic_utilities.py`) launches it from the Filer, checks
the window furniture and that each key exists once, 12+3=15 by clicking, 7×6=42
by keyboard, chained 2+3×4=20, 1÷3×3=1, 1.5+.25-2=-0.25, the slip's text,
overflow, 9÷0 → Error ignoring digits until C, Delete, and Quit.
