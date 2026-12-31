# Map of Configure, for the tests

Select on the `!configure` icon-bar icon opens the only main window, titled
`Configuration`. Along its bottom are ten **section keys** (icons 1 to 10):
`Input` `Screen` `Sound` `Windows` `Fonts` / `Start up` `Memory` `Discs`
`Printer` `Network`. Clicking one replaces everything on the panel above
(icons 11 upwards), so look icons up again after each. `Input` shows first.

## Identifying icons

| Control | Text | Validation | Button type | Where |
|---|---|---|---|---|
| Section key | its name | `R1`, or `R2` when chosen | 3 | below the panel |
| Label | the text in the table | none | 0 | left of its controls, same row (equal min y, max y) |
| Step down / up | `-` / `+` | `R5,3` | 2 (repeats) | either side of the value; Adjust steps the other way |
| Number | the value | `R2;A0-9` (setting 27: `R2;A0-9\-`) | 15 | x 756 to 892; type, then Return. Up/Down arrows also step |
| Value, not typed | the value | `R2` | 0 | settings 25 and 55, station number |
| Tick box | the label itself | `Soptoff,opton` | 3 | click anywhere on it |
| Choice key | the choice | `R1`, or `R2` when chosen | 3 | in a row, right of the label |
| Server name | number or name | `R2;A~ ` | 15 | type, then Return |
| `Choose` | `Choose` | `R5,3` | 3 | right of the name; opens a menu |
| `Apply` | `Apply` | `R5,3` | 3 | on `Fonts` and `Discs`, right of the heading |

The five icons of a number row are numbered in order: label, `-`, value, `+`,
range or unit (absent for settings 25 and 26).

## States in the icon flags

- **Chosen section or choice key**: read the validation string, exactly `R2` when
  chosen and `R1` when not. The background colour (flags bits 28 to 31) agrees:
  section key 12 chosen, 15 not; choice key 0 chosen, 1 not. Bit 21 is never set
  on these. Exactly one section key is chosen; one choice key at most in a row.
  (The panel, icon 0, is also `R2`, but has no text and button type 0.)
- **Ticked** (tick boxes only): selected, bit 21 (&200000).
- `-`, `+`, `Choose`, `Apply`, `OK` are `R5,3`: the Wimp sets their bit 21 while they
  are held down and clears it on release. It means nothing about a setting.
- **Disabled**: shaded, bit 22 (&400000). The monitor choices while 21 is on; Alarm
  without `Resources:$.Apps.!Alarm`; 58 while 57 is off; without NetFS, 56 to 58
  and both servers with their `Choose` keys; the printer server and its `Choose`
  also without NetPrint; `Apply` when nothing is waiting (its
  background, flags bits 28 to 31, is then 1; it is 14 when it can be pressed).
- 10 to 16 show K (type K too: a value is rounded down to whole pages, or to 4K
  for the font cache). 30 and 31 show `Off` for 0; type 0 for it.
- 28 to 31 and 52 to 54 change only on screen until `Apply`. Changing section
  before that, or loading a file, drops them.
- Setting 51 also turns 50 on, and 26 turns 23 off: Core's *Configure commands do so.

- The station number is empty when Econet is not running. The three modules are looked
  for once, when the program starts.

## Every setting

Numbers are Wimp icon numbers while that section shows; `= n` is the value chosen.

| Section key | Setting | Text beside it | Icons (number in the window) |
|---|---|---|---|
| Input | 1 | Mouse speed | `-` 16, type in 17, `+` 18 |
| Input | 2 | A held button starts a drag after | `-` 21, type in 22, `+` 23 |
| Input | 3 | or as soon as the mouse has moved | `-` 26, type in 27, `+` 28 |
| Input | 4 | A double click is two clicks within | `-` 31, type in 32, `+` 33 |
| Input | 5 | with the mouse moving less than | `-` 36, type in 37, `+` 38 |
| Input | 6 | Repeat a key while it is held down | tick 40 |
| Input | 7 | The first repeat comes after | `-` 42, type in 43, `+` 44 |
| Input | 8 | and the others follow every | `-` 47, type in 48, `+` 49 |
| Input | 9 | Caps Lock at the start | `On` 52 = 0, `Off` 53 = 1, `On, Shift for lower case` 54 = 2 |
| Screen | 21 | Detect the monitor type automatically | tick 15 |
| Screen | 22 | Monitor | `Normal` 17 = 0, `Multiscan` 18 = 1, `Hi-res mono` 19 = 2, `VGA` 20 = 3, `Super VGA` 21 = 4, `LCD` 22 = 5 |
| Screen | 23 | Choose the screen mode automatically | tick 23 |
| Screen | 26 | Otherwise use screen mode | `-` 25, type in 26, `+` 27 |
| Screen | 24 | Interlace the picture | tick 28 |
| Screen | 25 | Blank an idle screen after | `-` 30, value 31, `+` 32 |
| Screen | 27 | Shift the picture up or down by | `-` 34, type in 35, `+` 36 |
| Sound | 17 | Volume | `-` 16, type in 17, `+` 18 |
| Sound | 18 | Voice number | `-` 21, type in 22, `+` 23 |
| Sound | 55 | Voice name | value 26, `Choose` 27 |
| Sound | 19 | Use the loudspeaker inside the computer | tick 28 |
| Sound | 20 | Beep | `Quiet` 30 = 0, `Loud` 31 = 1 |
| Sound | 37 | Beep when an error is reported | tick 32 |
| Windows | 33 | Moved | tick 16 |
| Windows | 34 | Resized | tick 17 |
| Windows | 35 | Scrolled sideways | tick 18 |
| Windows | 36 | Scrolled up or down | tick 19 |
| Windows | 38 | Bottom and right | tick 21 |
| Windows | 39 | Top and left | tick 22 |
| Windows | 40 | Open submenus without a click | tick 23 |
| Fonts | apply | Largest size at which characters are | `Apply` 26 |
| Fonts | 13 | Font cache now | `-` 16, type in 17, `+` 18 |
| Fonts | 14 | Font cache may grow to | `-` 21, type in 22, `+` 23 |
| Fonts | 28 | Drawn with smooth edges | `-` 28, type in 29, `+` 30 |
| Fonts | 29 | Kept in the cache as bitmaps | `-` 33, type in 34, `+` 35 |
| Fonts | 30 | Placed to part of a pixel across | `-` 38, type in 39, `+` 40 |
| Fonts | 31 | Placed to part of a pixel down | `-` 43, type in 44, `+` 45 |
| Start up | 41 | Alarm | tick 17 |
| Start up | 42 | Calc | tick 19 |
| Start up | 43 | Chars | tick 21 |
| Start up | 44 | Configure | tick 23 |
| Start up | 45 | Draw | tick 25 |
| Start up | 46 | Edit | tick 27 |
| Start up | 47 | Help | tick 29 |
| Start up | 48 | Paint | tick 31 |
| Memory | 10 | For the screen | `-` 16, type in 17, `+` 18 |
| Memory | 11 | For the system heap | `-` 21, type in 22, `+` 23 |
| Memory | 12 | For relocatable modules | `-` 26, type in 27, `+` 28 |
| Memory | 15 | For system sprites | `-` 31, type in 32, `+` 33 |
| Memory | 16 | For the RAM disc | `-` 36, type in 37, `+` 38 |
| Discs | apply | Drives fitted to this computer | `Apply` 17 |
| Discs | 32 | Show progress in a window when copying files | tick 15 |
| Discs | 52 | Floppy disc drives | `-` 19, type in 20, `+` 21 |
| Discs | 53 | ST506 hard discs | `-` 24, type in 25, `+` 26 |
| Discs | 54 | IDE hard discs | `-` 29, type in 30, `+` 31 |
| Printer | 49 | Printer connection | `None` 16 = 0, `Parallel` 17 = 1, `Serial` 18 = 2, `By network` 19 = 4 |
| Printer | printer server | Printer server | type in 21, `Choose` 22 |
| Printer | 50 | Leave out one character when printing | tick 23 |
| Printer | 51 | Code of the character left out | `-` 25, type in 26, `+` 27 |
| Network | - | This station's number | value 16 (shown only) |
| Network | file server | File server | type in 18, `Choose` 19 |
| Network | 56 | Use the Arthur library | tick 20 |
| Network | 57 | Load programs by broadcast | tick 21 |
| Network | 58 | Colour the hourglass during a broadcast | tick 22 |

## Menus and other windows

- `Choose` on `Sound` opens menu `Voices`: the names of installed voices, the current
  one ticked. On `Network` and `Printer` it opens `Servers`, or one shaded item
  `None found`; the printer list can take 5 seconds.
- Menu on the icon, or on any window, opens `Configure`: `Info`, `Save`, `Quit`.
  The first two send Message_MenuWarning and open their windows as submenus.
- Save window `Save as`: icon 0 the file (validation `R2;Sfile_ff2`, button type 6),
  1 the name (`R2;A~ `), 2 `OK`. Info window `About Configure`: values are icons
  1, 3, 5, 7.
