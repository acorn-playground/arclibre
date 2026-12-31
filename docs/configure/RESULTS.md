# ArcLibre !Configure

RISC OS 3.11's `!Configure` was never published, so `src/ArcConfigure` is new
Apache-2.0 ArcLibre code. Version 2.00 (31 December 2026) has an original design:
one window, with a panel that shows one of ten groups of settings.

![The Input settings](configure.png)

It was designed and written by a separate AI agent, which was given only
[a brief](BRIEF.md) and ArcLibre's own code with its windows and controls
removed, and reported reading nothing else. The brief was written by an AI session
that had seen the earlier version. When the program was first run, that session
sent the agent reports of faults, with facts about how the published Wimp behaves.
[Its design notes](DESIGN.md) give the reasons for each choice.

What came from version 1.00, in releases up to 0.10.0, is the code that reads,
changes, saves and loads the settings and finds servers. Its CMOS encodings are
those of Acorn's published 3.60 Configure (Apache-2.0) and the ROM's own modules.
Version 1.00's windows, which followed the RISC OS 3 User Guide and screenshots of
3.11, are gone.

## Artwork

- **Section pictures:** the 3.60 Configure's own Apache-2.0 sprites
  (`Resources/Sprites,ff9`, pinned at `2fb77e8dc4c0` in
  `manifests/configure-inputs.json`). They are renamed `cfg_*` so that
  `*IconSprites` cannot replace sprites already in the Wimp pool.
- **Others** come from the pinned Wimp set.

## The application

- Double-clicking puts its icon on the icon bar and opens no window.
- The icon menu has Info, Save and Quit. Save writes a file of type &FF2, with
  address and value pairs for the 32 CMOS RAM bytes (masked to the bits) that
  Configure edits. A file dropped on the icon or window, or double-clicked, is
  written back under the same masks.
- Changes act at once, except the numbers of drives and the font sizes, which wait
  for Apply.
- The network controls are shaded when the network modules are not running.

## Settings

Each control reads the kernel's or module's own CMOS field. It writes through
the module's `*Configure` keyword where one exists, and otherwise writes the
field directly with the encoding of the 3.60 Configure source for this
kernel. Most sections also apply the change to the running machine.

| Kind | Setting | Written as | Applied live |
|---|---|---|---|
| Hard disc drives | ST506 and IDE counts (on Apply) | `HardDiscs`, `IDEDiscs` | — |
| Floppy disc drives | Drive count (on Apply) | `Floppies` | — |
| Printer | Port: None, Parallel, Serial, Net; Ignore character | `Print`, `Ignore`, `NoIgnore` | — |
| Mouse | Five speeds | MouseStep | OS_Word 21 |
| Mouse | Drag and double-click delays and distances | Wimp keywords | Wimp |
| Keyboard | Auto-repeat on/off, delay, repeat | `Delay`, `Repeat` | OS_Byte 11/12 |
| Keyboard | Caps lock On, Off, Shift | Caps field | OS_Byte 202 |
| Memory allocation | Seven sizes in K; typed values apply on Return | `ScreenSize` … `RamFsSize` | Effective after reset |
| Sound | Volume, voice name (menu of installed voices), voice number, loudspeaker | Sound byte | Sound_Volume, Sound_AttachVoice, Sound_Speaker |
| Sound | Quiet or loud beep | Beep bit | OS_Byte 212 |
| Screen | Monitor type (Auto shades the choices) | `MonitorType` | — |
| Screen | Automatic mode | `WimpMode Auto` | — |
| Screen | Interlace | TV bits | — |
| Screen | Blank delay, Off to 30 Min. | Blank-time bits | `*BlankTime` |
| Screen | Default mode | `WimpMode` | — |
| Screen | Vertical adjust | TV bits | OS_Byte 144 and `Wimp_SetMode` |
| Fonts | FontMax2–5 (on Apply) | `FontMax2`–`FontMax5` | FontManager applies it at once |
| Window manager | Interactive file copying | FilerAction bit | — |
| Window manager | WimpFlags bits 0–7 (Beep is bit 4 inverted) | WimpFlags | — |
| Application auto-start | The Desktop module's ROM-application boot bits (`DeskbootCMOS`) for !Alarm … !Paint. !Alarm is shaded when it is not in `Resources:` (ArcLibre ships it on disc) | Boot bits | — |
| Net | File and printer server (number or name); Use Arthurlib; Broadcast Loader Enable and Colour hourglass | NetFS and NetPrint CMOS; &11 bit 1; &C3 bits 6 and 7 | `FS`, `PS` |

## Build

`bas/Configure` is BBC BASIC text. It is built like `!Calc` by
`tools/build_calc.py configure`:

- tokenised twice with the ROM's own BASIC 1.14, identically;
- the licence lines are numbered 0;
- squished from 21,960 to 17,291 bytes;
- packaged with `!Run`, `!Help` and the 9-sprite file by the new `!Configure`
  wrapper module, `s/ArcConfigure`, 24,320 bytes in all.

It is registered as `Resources:$.Apps.!Configure`, which is where the Desktop
module's `Config` auto-start entry runs it.

## Gate

The gate is `tests/run_basic_utilities.py`, in DesktopLaunchProbe. It launches
Configure from the Filer and checks the icon-bar icon, the window furniture and the
ten section keys; saves through the real Save box; makes real clicks and types in
every section, checking the CMOS bytes; checks that drives and font sizes are
written only by Apply, and that shaded controls do nothing; double-clicks the saved
file in the Filer and checks that every recorded byte is restored; and quits.

The saved file is checked as type &FF2, 64 bytes. A separate ConfigureNet trial on
an Econet station checks the network settings, which saved files do not record.

## Not modelled

- Broadcast loading itself: its two CMOS bits are stored, but there is no
  BroadcastLoader module.
- Server menus with real servers: no file or printer server is emulated.
- IDE spindown and SCSI: there is no hardware or SCSIFS for them here.
- Interactive help.
- A network module started while Configure is running is noticed only when
  Configure is next started.
