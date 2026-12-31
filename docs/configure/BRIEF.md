# Brief: an original configuration editor for the RISC OS 3 desktop

Write one BBC BASIC V program, `Configure` (plain text, LF line ends, no line
numbers), `DESIGN.md`, a page explaining your design choices, and `MAP.md`
(see "For the tests"). It will be published under Apache-2.0 as new work.

`Core` is code for you to build on: how each setting is read, changed, saved and
loaded, and how servers are found. Keep its behaviour. You may tidy or fit it to
your program, but do not change CMOS addresses, encodings or the file format.

## Originality

This must be your own design. Do not imitate, look up or recreate from memory
the corresponding program of any version of RISC OS, or any other product. Do
not look at any files outside this directory, and do not use the web. If you
notice that a choice is following a program you remember, choose differently and
say so in DESIGN.md. Decide for yourself the windows, their proportions, the
arrangement, grouping, wording, colours and controls. It should look good and be
pleasant to use on a 1991 computer with a 16-colour desktop, and sit well beside
the Calculator described at the end.

## The settings

Numbers are those in `Core`. Use your own names, wording and grouping. Every
setting must be reachable. FNget/PROCput take and give the values listed.

- 1 mouse speed, 1 to 5. 2 delay before a held button counts as a drag (tenths of
  a second); 3 distance that makes a drag at once (OS units); 4 time within which
  two clicks are a double click (tenths of a second); 5 distance that cancels one.
- 6 keyboard auto-repeat on/off; 7 delay before it, 8 interval (both centiseconds);
  9 caps lock at start: 0 on, 1 off, 2 on with Shift giving lower case.
- 10 to 16 memory, FNtxt gives K: screen, system heap, relocatable module area,
  font cache now, font cache limit, system sprites, RAM disc.
- 17 volume 0 to 7; 18 voice number 1 to 16 (55 is the same setting shown as the
  voice's name, chosen from the installed voices); 19 loudspeaker on/off; 20 beep
  loud/quiet (1 loud).
- 21 detect the monitor automatically; 22 monitor type, disabled while 21 is on:
  0 normal, 1 multiscan, 2 high-resolution mono, 3 VGA, 4 Super VGA, 5 LCD.
  23 choose the screen mode automatically; 26 the mode used otherwise;
  24 interlace; 25 screen blanking time, 0 to 7, FNtxt gives its text;
  27 vertical position, -4 to 3.
- 28 to 31 font sizes in points: largest drawn with anti-aliasing (28), largest
  kept in the cache as bitmaps (29), largest with sub-pixel positioning across (30)
  and down (31; 0 is off). Held until applied.
- 32 copy files with a window showing progress. 33 to 36 show windows' contents
  while: moving, resizing, scrolling sideways, scrolling up and down. 37 beep on
  errors. 38, 39 let windows go off the screen: bottom and right; top and left.
  40 open submenus without a click.
- 41 to 48 start these with the desktop: Alarm, Calc, Chars, Configure, Draw,
  Edit, Help, Paint. Alarm must be disabled if `Resources:$.Apps.!Alarm` does not
  exist (it is normally on a disc). Sprites `sm!alarm` and so on are in the pool.
- 49 printer connection: 0 none, 1 parallel, 2 serial, 4 network (3 is not
  offered). 50 leave out one character code when printing; 51 which code.
- 52 floppy drives 0 to 4; 53 ST506 hard discs 0 to 2; 54 IDE hard discs 0 to 2.
  Held until applied.
- Network: this station's number (shown only); the file server and printer server,
  each typed as a number or name, or chosen from those found; 56 use the Arthur
  library; 57 load programs by broadcast; 58 coloured hourglass while doing so,
  disabled while 57 is off. All network controls are disabled when the NetFS
  module is not running (`SYS "XOS_Module",18,"NetFS" TO ;f%`, V set).

Settings take effect as they are changed, except 28 to 31 and 52 to 54, which wait
for a key that applies them. A number can be changed in steps, up and down (Adjust
steps the other way), and where it is a plain number also typed, taking effect on
Return. Whatever is displayed always agrees with the machine after a change.

## How it fits the desktop

- Task name `Configure`. Icon on the right of the icon bar using the sprite
  `!configure`, already in the Wimp sprite pool. Starting it opens no window;
  Select on the icon opens the main window, in front.
- Icon menu, titled `Configure`, with `Info` (leading to an information window),
  `Save` (leading to a standard save box) and `Quit`. The information window says
  name `Configure`, purpose `Configuration editor`, author `ArcLibre
  contributors`, version `2.00 (31 Dec 2026)`.
- The save box: a draggable `file_ff2` sprite, a writable name (first `Configure`)
  and OK; Return is OK. Dragging uses Message_DataSave/DataSaveAck/DataLoad. OK
  with a name containing no `.` gives an error telling the user to drag the icon.
- Files of type &FF2 dropped on the icon or on any of its windows
  (Message_DataLoad), or double-clicked (Message_DataOpen), are loaded and
  acknowledged with Message_DataLoadAck. A file name at the end of the command
  line (OS_GetEnv, after `!RunImage`) is loaded at the start.
- The main window's title is `Configuration`. Windows have Back and Close and a
  title bar, are fixed in size, and open wholly on screen in a 640 x 256 mode
  (1280 x 1024 OS units). It is for you to decide whether there is one window that
  changes, several, or something else. It must be quick on an 8 MHz ARM2: redraw
  only what changes, and avoid creating hundreds of icons at the start if they can
  wait.
- Handles Wimp_Poll reasons properly, Message_Quit included. Unused keys go to
  Wimp_ProcessKey. An error is reported with Wimp_ReportError and does not end the
  program, once it has started.
- You may use these sprites, already in the Wimp pool or in the program's own
  file: cfg_discs, cfg_floppies, cfg_mouse, cfg_keyboard, cfg_memory, cfg_sound,
  cfg_screen, cfg_fonts, cfg_windows, cfg_n_net, cfg_n_fs, cfg_n_spool, network,
  !printers, romapps, harddisc, floppydisc, optoff/opton, radiooff/radioon,
  left/right/up/down (small arrows; pressed forms pleft and so on). The cfg_ ones
  are about 68 x 52 OS units. Do not add others.

## Technical limits

- RISC OS 3.1-compatible Wimp (Wimp_Initialise 200 or 300), ARM2, BASIC V 1.14.
  Standard 16 desktop colours by number; system font only (8 x 8, 16 x 32 OS units
  a character); no templates or files. WimpSlot 96K, for program, variables and all.
- At most 23,000 bytes of text, comments included. Smaller is better.
- Start with at least 15 consecutive `REM` lines: `REM SPDX-License-Identifier:
  Apache-2.0`, `REM Copyright 2026 ArcLibre contributors.`, the usual short
  Apache-2.0 notice, and a few lines saying what the program is.
- A compactor renames variables and joins lines, so no EVAL, computed
  GOTO/GOSUB/RESTORE, line numbers or inline assembler. DATA is read in order.
- BASIC strings are at most 255 characters and program lines 238 or so. CASE and
  multi-line IF keywords must be placed as BASIC V requires (OF, THEN at line end;
  WHEN, OTHERWISE, ENDCASE, ELSE, ENDIF at line start).
- You cannot run it here. Check it by careful reading: block offsets, icon flags,
  SWI registers, buffer lengths, READ order. Draw every page or window with a
  script that reads positions from your program, look at the pictures, and check
  that nothing overlaps, touches an edge or is wider than its icon. A deleted icon
  leaves a gap in the numbering that Wimp_CreateIcon fills again, lowest first.

## For the tests

An automatic test drives the program by finding icons by their text or validation
string and clicking them. In MAP.md list, for every setting: how to get to it from
the main window (the texts to click), the text beside it, and which icon to click
to step it up and down, choose each value or type it. Say what identifies each
(text, validation string, or position relative to the label), what shows its
value, and how a chosen or disabled state is shown in the icon flags.

## The companion Calculator

ArcLibre's Calculator, an original design, sets the family look. It is a low,
wide window with a dark blue (8) case. Information is on cream (12) sunken panels
and values on white (0) ones (validation `R2`). Keys are raised (validation
`R5,3`): pale grey (1) for ordinary ones, light blue (15) for a second kind,
orange (14) for the main action, and red (11) with white text only for clearing.
Take from it what suits this program; it need not be a copy.

