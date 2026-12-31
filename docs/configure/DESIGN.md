# Configure: the design

Configure is one low, wide window made like an instrument. A dark blue case holds
a cream panel; under the panel, two rows of five light blue keys each put one
group of settings on it. The key in use sinks and takes the panel's cream, so it
looks joined to what it shows.

## Choices

- **One window.** Nothing piles up on a small screen, and every setting is one
  click and a glance away. It is 1116 x 724 OS units, so it fits a 640 x 256 mode.
- **Rows that read as sentences.** "A held button starts a drag after 5 /10 sec",
  "or as soon as the mouse has moved 32 units". Ticks and labels are on the left,
  numbers and choices on the right, in the same places on every page.
- **Groups by what a person is thinking of.** Mouse and keyboard are together as
  *Input*. The font cache is with the fonts, not the memory. The error beep is with
  sound, the copying window with discs, the printer server with the printer.
- **Colour has one meaning each**, following the Calculator: cream is information,
  white is a value, pale grey is a key to press, light blue a section, orange the
  main action. A chosen option turns white and sinks, because it is then the value.
  Nothing is red, because nothing here clears anything.
- **`-` and `+` keys** like the Calculator's, rather than arrow sprites. They repeat
  while held. Numbers can also be typed, or stepped with the arrow keys.
- **A line under each title says when changes count**: at once, at the next start,
  or after Apply. Apply is grey and shaded until something is
  waiting for it, then turns orange. (Shaded text cannot be read on orange.)
- **Menus for voices and servers**, since the lists vary in length.

## Keys that stay in

The Wimp presses in an icon with an R5 border itself, and always lets it out again
when the mouse button is released. That suits `-`, `+`, Choose, Apply and OK. A
section or choice key has to stay in, so it is R1 (raised) or R2 (sunken), borders
the Wimp leaves alone. PROCstate changes the digit in the key's own validation
string, then changes its background with one Wimp_SetIconState, which redraws border
and colour together, once. The selected bit is not used, so nothing depends on when
the button is released. A test recognises a chosen key by validation `R2` (else `R1`)
and by its background: section keys 12 (else 15), choice keys 0 (else 1).
Tick boxes have no border and do use the selected bit.

## Speed and memory

Only the case and the ten keys exist at the start; a section's icons (45 at most)
are made when it is shown and removed when it is left. After a change the program
compares every value on the panel with the machine and touches only the icons that
differ, so linked settings always agree. All text is in one 3000-byte block, of
which the fullest page uses 1122. The rows are DATA; one procedure lays them out.

## Core

Addresses, encodings and the file format are unchanged. Loading a file that cannot
be opened now gives a plain message, and loading re-reads the settings that wait
for Apply. Applying is split, so each Apply key applies only its own page.

## Without a network

A SWI's name is known only while its module runs, even in the X form. So Configure
looks for NetFS, NetPrint and Econet when it starts, and calls their SWIs, *Configure
FS and *Configure PS only if the module is there. Otherwise the station number is
empty and the controls that cannot work are shaded.

## Originality

The brief and Core were the only sources. The author has a general memory that RISC OS 3's
own program opened with a window of pictures, each leading to a window of its own.
So this one has a single window, keys with words, one picture at a time as a
page heading, different groups, `-`/`+` keys in place of arrows, and choice keys in place
of radio buttons. Tick boxes, the save box and the icon menu are common to all
desktop programs, and the brief asks for the last two.

## Checking

These notes were written before the program had been run on the emulated machine. It has
since been run in the ROM: see [the results](RESULTS.md). [The test map](TEST-MAP.md) lists its controls.
