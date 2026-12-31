# Palette: map for the tests

Offsets are decimal, from the workspace (r12). Boxes are x0,y0,x1,y1 in work-area
OS units, y negative downwards.

## Window

Work area 0,-568 to 752,0; scrolls 0. First opened with the visible area at
264,240 to 1016,808, so screen x = 264 + work x and screen y = 808 + work y. If it
is already open, Select on the icon bar brings it forward where it is.

| Icon | Box | What |
|---|---|---|
| 0 | 72,-124,184,-80 | slab of colour 0 |
| 1 | 72,-176,184,-132 | slab of colour 1 |
| 2 | 72,-228,184,-184 | slab of colour 2 |
| 3 | 72,-280,184,-236 | slab of colour 3 |
| 4 | 72,-332,184,-288 | slab of colour 4 |
| 5 | 72,-384,184,-340 | slab of colour 5 |
| 6 | 72,-436,184,-392 | slab of colour 6 |
| 7 | 72,-488,184,-444 | slab of colour 7 |
| 8 | 256,-124,368,-80 | slab of colour 8 |
| 9 | 256,-176,368,-132 | slab of colour 9 |
| 10 | 256,-228,368,-184 | slab of colour 10 |
| 11 | 256,-280,368,-236 | slab of colour 11 |
| 12 | 256,-332,368,-288 | slab of colour 12 |
| 13 | 256,-384,368,-340 | slab of colour 13 |
| 14 | 256,-436,368,-392 | slab of colour 14 |
| 15 | 256,-488,368,-444 | slab of colour 15 |
| 16 | 24,-552,152,-504 | key "Border" (colour 16) |
| 17 | 168,-552,344,-504 | key "Pointer 1" (17) |
| 18 | 360,-552,536,-504 | key "Pointer 2" (18) |
| 19 | 552,-552,728,-504 | key "Pointer 3" (19) |
| 20 | 24,-124,68,-80 | number "0" |
| 21 | 24,-176,68,-132 | number "1" |
| 22 | 24,-228,68,-184 | number "2" |
| 23 | 24,-280,68,-236 | number "3" |
| 24 | 24,-332,68,-288 | number "4" |
| 25 | 24,-384,68,-340 | number "5" |
| 26 | 24,-436,68,-392 | number "6" |
| 27 | 24,-488,68,-444 | number "7" |
| 28 | 208,-124,252,-80 | number "8" |
| 29 | 208,-176,252,-132 | number "9" |
| 30 | 208,-228,252,-184 | number "10" |
| 31 | 208,-280,252,-236 | number "11" |
| 32 | 208,-332,252,-288 | number "12" |
| 33 | 208,-384,252,-340 | number "13" |
| 34 | 208,-436,252,-392 | number "14" |
| 35 | 208,-488,252,-444 | number "15" |
| 36 | 408,-488,504,-80 | red well |
| 37 | 520,-488,616,-80 | green well |
| 38 | 632,-488,728,-80 | blue well |
| 39 | 436,-484,476,-464 | red column (at level 0) |
| 40 | 548,-484,588,-464 | green column (at level 0) |
| 41 | 660,-484,700,-464 | blue column (at level 0) |
| 42 | 416,-484,496,-444 | red tag, with the level as text (at level 0) |
| 43 | 528,-484,608,-444 | green tag, with the level as text (at level 0) |
| 44 | 640,-484,720,-444 | blue tag, with the level as text (at level 0) |
| 45 | 24,-64,368,-16 | name panel |
| 46 | 408,-64,504,-16 | heading "Red" |
| 47 | 520,-64,616,-16 | heading "Green" |
| 48 | 632,-64,728,-16 | heading "Blue" |

Icons 0-44 have button type 3 (click). 45-48 have type 0. Select and Adjust act
alike in the window; Menu opens the menu.

## Selection

`Chosen`, word at 16: 0-15 the desktop colour, 16 the border, 17-19 pointer 1-3
(the index into `Palette`, at 32). It is 0 at start. Clicking icon n (0-19), or
number icon 20+n (n 0-15), chooses n.

- Icons 0-19 each have a validation string in workspace, at 1216 + 4n (`Edges`),
  which is also the address in the icon's validation pointer. It is `R2`, zero-
  terminated (word &3252), for the chosen icon and `R1` (word &3152) for the other
  nineteen. This is the test for a chosen icon.
- Icons 0-19 never have flag bit 21 (&200000) set. Slab n's flags are always
  &n700313D (n as one hex digit). A key's flags (16-19) are &E700313D, orange, when
  chosen, and &F700313D, light blue, when not.
- Number icon 20+n has bit 21 set (&80203039) when colour n is chosen, and clear
  (&80003039) otherwise. No other icon in the window ever has it set.
- `NameText` at 712 (icon 45) reads `Colour 0` to `Colour 15`, `Screen border`, or
  `Pointer colour 1` to `Pointer colour 3`.

Other state: `Gun` at 20 (0 not dragging, 1 red, 2 green, 3 blue), `Changed` at 24
(non-zero once a drag has altered the colour), `Shown` at 28 (three bytes: the red,
green and blue levels on display). Level texts, zero-terminated, are at 732 (red),
736 (green) and 740 (blue).

## Levels

Only y matters once a well has been pressed. Press icons 36, 39 or 42 for red, 37,
40 or 43 for green, 38, 41 or 44 for blue.

    level = (work y + 476) DIV 24, rounded down, limited to 0..15

| Level | Red | Green | Blue |
|---|---|---|---|
| 0 | 456,-464 | 568,-464 | 680,-464 |
| 8 | 456,-272 | 568,-272 | 680,-272 |
| 15 | 456,-104 | 568,-104 | 680,-104 |

These are the middles: level L has its middle at y = -464 + 24L. At level L the tag
is y -484+24L to -444+24L, and the column's top is -464+24L.

The press acts at once; null events then follow the pointer until Select and
Adjust are both up. Only on release, if colour 0 or 7 altered, are the greys spread
and set. Every release ends with Message_PaletteChange. Null events are masked out
(poll mask 1) unless `Gun` is non-zero.

## Menus

Built in workspace each time Menu is pressed.

`MainMenu` at 384, title "Palette":

| Item | Text | Leads to |
|---|---|---|
| 0 | Invert greys | |
| 1 | Standard set (line below) | |
| 2 | Screen mode | `ModeMenu` |
| 3 | Save colours | the save box's window handle |

`ModeMenu` at 508, title "Screen mode", the current mode ticked:

| Item | Text | Leads to |
|---|---|---|
| 0 | 12  640 x 256, 16 colours | |
| 1 | 15  640 x 256, 256 colours | |
| 2 | 35  768 x 288, 16 colours | |
| 3 | 36  768 x 288, 256 colours (line below) | |
| 4 | Other (ticked in any other mode) | `NumberMenu` |

`NumberMenu` at 656, title "Mode number": item 0 is writable, in `ModeText` at 708
(two digits and a terminator), first showing the current mode. So the selections
are 0 / 1 / 2,0 to 2,3 / 2,4,0. Clicking items 2, 3, or 2,4 themselves does nothing.
From the icon bar the menu opens at y 296; from the window, at the pointer. x is
the pointer's less 64.

## Dropped files

A palette file (type &FED) may land anywhere on the icon-bar icon or on the main
window, on any icon or between them. The program acts on Message_DataLoad and does
not look at the position.
