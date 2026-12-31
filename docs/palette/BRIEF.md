# Brief: an original palette editor for the RISC OS 3 desktop

Write one ARM assembler source, `ArcPalette` (Acorn ObjAsm syntax, as in the core
file), `DESIGN.md`, a page explaining your design choices, and `MAP.md` (see "For
the tests"). It will be published under Apache-2.0 as new work.

`Core.s` is code for you to build on: a relocatable module that runs as a desktop
task, with its user interface removed. Lines beginning `;;;` mark the gaps. It does
start-up, the icon-bar icon, the save box, saving and loading palette files,
setting modes, inverting, defaults, spreading greys and announcing changes. Keep
that behaviour, the workspace offsets in use, the names of the commands and
services, and the module and task names. Change the Help string's version to
`1.00 (ArcLibre, 31 Dec 2026)`.

## Originality

This must be your own design. Do not imitate, look up or recreate from memory
the corresponding program of any version of RISC OS, or any other product. Do
not look at any files outside this directory, and do not use the web. If you
notice that a choice is following a program you remember, choose differently and
say so in DESIGN.md. Decide for yourself the windows, their proportions, the
arrangement, grouping, wording, colours and controls. It should look good and be
pleasant to use on a 1991 computer with a 16-colour desktop, and sit well beside
the Calculator described at the end.

## What it must do

- Edit twenty colours with red, green and blue levels of 0 to 15 each: the sixteen
  desktop colours (words 0 to 15 of Palette), the screen border (16) and the three
  pointer colours (17 to 19). Palette words are &BBGGRR00, four bits a gun
  repeated in both halves of the byte.
- Show all sixteen desktop colours at once, and which of the twenty is being
  edited, its number or name, and its three levels, as numbers as well as in
  whatever way they are changed. The border and pointer colours cannot be shown as
  icon colours: say in words which they are.
- Levels are changed by the mouse, live: the whole screen follows while a button is
  held, and clearly to any of the sixteen values. A press outside the range of the
  control while dragging gives the nearest end. When the button is released: if
  colour 0 or 7 was changed, call SpreadGreys and SetPalette; then Broadcast.
- Also there: invert the greys (Invert), the standard palette (Defaults), save
  (the save box, as a submenu leading to its window handle), and a choice of screen
  modes 12, 15, 35 and 36, showing which is current, with a way to type another
  (TypedMode, from the buffer ModeText). These are on the icon's menu; decide its
  wording and order. Any of them may also be keys in the window.
- Select on the icon-bar icon (window -2) opens the window in front; Menu on it, and
  over the window, opens the menu. There is no Quit.
- One main window of fixed size, title `Palette`, with Back and Close and a title
  bar, opening wholly on screen in a 640 x 256 mode (1280 x 1024 OS units). It
  must stay open when the pointer leaves it, when the mode changes, and after an
  error.
- The window remains legible whatever the user does to the colours, as far as it
  can be: do not rely on one pair of colours for everything that matters.

## Technical limits

- ARM2 instructions only (no LDRH, MRS, BLX and so on), 26-bit mode: the flags are
  in the PC, and `MOVS pc,lr` or `LDM..^` are not used here. SWIs use the X forms,
  followed by a branch on V as in the core. A SWI returns values in the registers
  it documents and may corrupt none of the others.
- ADR reaches about 1020 bytes for aligned addresses (255 unaligned); ADRL more. An
  immediate is eight bits rotated by an even amount; use LDR from a literal DCD
  otherwise, within 4095 bytes. LDR/STR offsets are at most 4095. ALIGN after DCB
  strings. The code is read-only, in ROM: everything that changes lives in the 4096
  bytes at r12, of which the stack uses the end. No relocations: only
  position-independent references.
- RISC OS 3.1-compatible Wimp (task initialised with 300). Colours by Wimp number,
  system font only (16 x 32 OS units a character), no sprites but the core's.
  Wimp_ResizeIcon (SWI XWimp_ResizeIcon: r0 window, r1 icon, r2 to r5 box) is there;
  it does not redraw. Icon data must be indirected (flag &100) to use a validation
  string, and indirected text must be in r12's workspace if it changes.
- At most about 7,000 bytes assembled.
- You cannot assemble or run it here, unless you find a way in this directory.
  Check it by careful reading: every branch target exists, every label is defined
  once, register use across BL, block offsets, icon flags, stack balance. Draw the
  window with a script that reads the icon definitions from your source, look at
  the picture, and check that nothing overlaps or is wider than its icon.

## For the tests

In MAP.md list: the window's icons by number, with work-area boxes; the workspace
offset of the selection and its meaning; how each level's control turns x or y into
0 to 15 (which work-area point gives 0, 8 and 15 for red, green and blue); how
selection shows in icon flags or texts; the menu's items in order with the
workspace addresses of the menu blocks; and where a dropped file may land.

## The companion Calculator

ArcLibre's Calculator, an original design, sets the family look. It is a low,
wide window with a dark blue (8) case. Information is on cream (12) sunken panels
and values on white (0) ones (validation `R2`). Keys are raised (validation
`R5,3`): pale grey (1) for ordinary ones, light blue (15) for a second kind,
orange (14) for the main action, and red (11) with white text only for clearing.
Take from it what suits this program; it need not be a copy.

