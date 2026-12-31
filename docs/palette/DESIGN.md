# Palette: design

## The idea

A paint rack and three wells. On the left stand all sixteen desktop colours, as
wide slabs with their numbers beside them. On the right are three upright wells,
red, green and blue. Each holds a column of its colour, topped by an orange tag
that slides up and down and carries the level as a number. A cream panel at the
top left says in words what is being edited.

    [   Colour 14   ]     Red   Green   Blue
     0 ====   8 ====     | 15 | |    | |    |
     1 ====   9 ====     | || | | 11 | |    |
       ...      ...      | || | | || | |    |
     7 ====  15 ====     | || | | || | |  0 |
    [Border] [Pointer 1] [Pointer 2] [Pointer 3]

## Choices

- **Rack.** Colours 0 to 7 are one descending ladder, white to black in the
  standard set, and 8 to 15 stand beside it. Changing 0 or 7 regrades that
  ladder, and the arrangement shows why. Slabs are 112 x 44 units, large enough
  to judge a colour. A number selects its slab too.
- **Border and pointer.** These cannot be shown as icon colours, so they are not
  given false swatches. They are four worded keys along the bottom, in the light
  blue the Calculator uses for its second kind of key.
- **Wells.** More of a colour is higher. The number rides on the part being
  dragged, so the eye need not leave the pointer. A level is 24 units (six pixel
  rows in mode 12). Any part of a well can be pressed: the tag goes there and
  follows until the button is released, and beyond either end it stays at 0 or 15.
  Either Select or Adjust may be used.
- **Selection** shows in three ways: the panel's words, the slab or key pressed
  in, and the number reversed (or the key turned orange). A pressed slab keeps
  its own colour.
- **Pressing in is done with borders, not the selected bit.** The Wimp treats an R5
  or R6 icon as a momentary button, and clears its selected bit when the mouse
  button comes up, whatever the program has set. A choice has to last, so each slab
  and key has its own validation string in workspace, switched between R1 (raised)
  and R2 (sunken), and is redrawn once by Wimp_SetIconState when it is chosen or
  left. Nothing depends on timing, and choosing the same colour again redraws
  nothing. The numbers have no border, so they use the selected bit.
- **Whole-palette actions are only in the menu**, away from the wells, so a slip
  of the mouse cannot replace a palette. Its order is colours first (Invert greys,
  Standard set), a line, then Screen mode and Save colours. Adjust on either of
  the first two keeps the menu up. Mode entries give size and colours in words.
  Another mode is typed under Other, which starts with the current number and is
  ticked when none of the four is in use.
- **A click that changes nothing** on colour 0 or 7 does not respread the greys,
  since that would discard greys set by hand.
- **256-colour modes** show nearest matches, so changing the palette does not
  change what is already drawn. The rack is redrawn during a drag, and the whole
  screen on release.

## Staying legible

Each kind of information has its own pair of colours:

| Information | Text | Ground |
|---|---|---|
| What is being edited | dark blue 8 | cream 12 |
| Levels | black 7 | orange 14 |
| Slab numbers, well headings | white 0 | dark blue 8 |
| Border and pointer keys | black 7 | light blue 15 |

Making one pair equal leaves the others. If the numbers on the tags go, the
heights still give the levels; if a slab number goes, its place and the panel
still identify it. With 0 equal to 7 all the greys become one colour and the menu
(black on white) cannot be read, but the panel, tags and keys can, so the colour
can be put back in the window. No scheme survives every colour being made equal.

## Relation to the Calculator

Shared: the dark blue case, the cream sunken information panel, raised keys, light
blue for the second kind of key, orange for the main action (here, the tags).
Different: levels are on orange, not white, for the legibility reason above. Red
appears only as the red well's column, never as a key.

## Originality

The design was made from the brief and the core file alone, without consulting any
other program, document or picture. The author has only a vague general memory of
the RISC OS palette program: a compact block of numbered colours with sliders. It
was not relied on, and these choices were made to go another way: tall upright
wells rather than slider bars, the value carried on the moving part, a two-column
rack with numbers outside the colours, worded keys for the border and pointer, and
the words of the panel and menus. What must coincide is what the brief requires:
sixteen colours, three levels, and the listed menu functions.

## Checking

These notes were written before the program had been run on the emulated machine. It has
since been run in the ROM: see [the results](RESULTS.md). [The test map](TEST-MAP.md) lists its controls.
