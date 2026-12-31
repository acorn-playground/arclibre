# ArcLibre PaletteUtil

RISC OS 3.11's PaletteUtil was never published, so `src/ArcPalette` is new
Apache-2.0 ArcLibre code. Version 1.00 (31 December 2026) has an original design.

![Editing colour 1](palette.png)

It was designed and written by a separate AI agent, which was given only
[a brief](BRIEF.md) and ArcLibre's own code with its window, controls and
menu removed (its save box stayed), and reported reading nothing else. The brief was written by an AI session
that had seen the earlier version. When the program was first run, that session
sent the agent reports of faults, with facts about how the published Wimp behaves.
[Its design notes](DESIGN.md) give the reasons for each choice.

What came from version 0.10, in releases up to 0.10.0, is the code behind the
window: starting up, the icon-bar icon, the save box, palette files, screen modes,
inverting, the standard palette and spreading the greys. Version 0.10's window and
menu, which followed the RISC OS 3 User Guide and screenshots of 3.11, are gone.

- The rack shows all sixteen colours. Border and Pointer 1 to 3 are keys.
- Three upright wells set red, green and blue from 0 to 15. The whole screen follows
  while a button is held; Message_PaletteChange is sent on release. A change to
  colour 0 or 7 spreads greys 1-6 between them on release.
- The menu has Invert greys, Standard set, Screen mode (12, 15, 35, 36 or a typed
  number) and Save colours. There is no Quit.
- Palette files are type &FED in the PRM's VDU 19 form. One dropped on the icon or
  window is loaded through `*WimpPalette`.

The module is 6,632 bytes of ARM2 code, built by `tools/build_palette.py`. Its
workspace is 4 KB of RMA. It needs the Wimp's `Wimp_ResizeIcon`.

`tests/run_palette.py` works it with the real mouse and keyboard on three cold
boots: choosing colours, each well's ends and middle, dragging past the end, the
border and pointer registers, greys, inverting, saving, loading a dropped file,
closing and reopening, every offered mode, a typed mode and a refused one.
