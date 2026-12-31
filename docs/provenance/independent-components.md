# Components written to match RISC OS 3.11

Acorn never published the source of some RISC OS 3.11 components. ArcLibre has
new code in their place, and changes a few recovered components to behave as
3.11 did. This records, for each one, what the repository says it was based on.

Compiled on 31 December 2026 from the repository at ArcLibre 0.10.0. A source
is listed only if a file here names it. **Not established** means the
repository does not say. Nothing here says what was *not* consulted: that needs
a statement from the author, and the drafts are in
[LICENSING.md](../../LICENSING.md#components-written-to-match-risc-os-311).

## A RISC OS 3.11 ROM was run and observed

This bears on every entry below. The project owner's own 3.11 ROM was run in
the MacArch emulator and its behaviour compared with ArcLibre's. The recorded
uses are:

| What was observed | Used for | Recorded in |
|---|---|---|
| Page zero (memory from &0) after a cold boot, and `OS_Byte` results. "Local only, nothing from the 3.11 ROM is kept" | Kernel patch 0034: `INKEY(-256)` returns &A4; &28 stays clear | [desktop profile](../archimedes-desktop/RESULTS.md) |
| `Podule_ReadID`, the text of `*Podules`, `OS_SerialOp` | Checking Podule and Serial | [hardware](../hardware/RESULTS.md) |
| Which network modules start with and without Econet; !Configure's Net window | The network modules' behaviour; !Configure's Net section | [network](../network/RESULTS.md) |
| `OS_ReadSysInfo 2` on an emulated A5000 | Checking the A5000-family probe | [new I/O](../new-io/RESULTS.md) |
| The border colour, "direct observation on a 3.11 machine" (it doesn't say whether real or emulated) | Wimp patch 0004: three bytes | [desktop profile](../archimedes-desktop/RESULTS.md) |
| `*ROMModules`: titles, versions and status of 88 modules | The gap list | [system audit](../system-audit/RESULTS.md) |

Reading page zero is reading memory that the 3.11 ROM had set up. It is more
than watching the screen, though the record is of values, not of code. No
record was found of anyone disassembling the ROM or copying code or data out of
it. That is an absence of records, not evidence that it did not happen.

[hardware](../hardware/RESULTS.md) also gives the sizes in bytes of 3.11's
Podule, SerialDeviceDriver, SerialDeviceSupport, ParallelDeviceDriver, IRQUtils
and WindowUtils modules, and says the last two have "no code". **Not
established:** where those sizes, and that statement, came from.

## !Calc (`src/ArcCalc`)

| Aspect | Source named in the repository |
|---|---|
| Layout and behaviour | RISC OS 3 User Guide (3.10), Applications Guide ch. 6; the RISC OS 2 A3000 guide; "measured 3.11 screenshots" ([results](../calc/RESULTS.md)) |
| Icon | `!calc` in the pinned Apache-2.0 Wimp sprites |
| Info box | ArcLibre's own; Acorn's wording "is not documented anywhere" |
| Digits and overflow | ArcLibre's choice; 3.11's are recorded as unknown |

**Not established:** the source of the screenshots.

## !Configure (`src/ArcConfigure`)

| Aspect | Source named in the repository |
|---|---|
| Windows | RISC OS 3 User Guide (3.10), Applications Guide ch. 5; "measured 3.11 screenshots" of the Configuration, Mouse, Keyboard, Screen and Window manager windows ([results](../configure/RESULTS.md)) |
| Net window | The published 3.60 Configure's template, checked against the owner's 3.11 ROM ([network](../network/RESULTS.md)) |
| CMOS encodings | The published 3.60 Configure source and the ROM's own modules |
| Nine section icons | The published 3.60 Configure, Apache-2.0, unmodified images renamed `cfg_*` ([manifest](../../manifests/configure-inputs.json)) |
| Other icons | The pinned Wimp sprites |

The statement that !Configure uses "no Acorn code or templates" is right about
what is in the module, but too broad about its sources: the Net window's layout
follows Acorn's published 3.60 template, and the encodings follow its source.
Both are Apache-2.0.

**Not established:** the source of the screenshots.

## PaletteUtil (`src/ArcPalette`)

| Aspect | Source named in the repository |
|---|---|
| Window and behaviour | RISC OS 3 User Guide (3.10), pp. 115–118; Programmer's Reference Manual vol. 3; "measured 3.11 screenshots" ([results](../archimedes-desktop/RESULTS.md)) |
| Icon | `palette` in the pinned Wimp sprites |

**Not established:** the source of the screenshots.

## ARM3Support (`src/ARM3Support`)

| Aspect | Source named in the repository, and whether it checks out |
|---|---|
| Commands, SWIs and behaviour | RISC OS 3 Programmer's Reference Manual, ARM3 chapter |
| SWI chunk &280 | `src/PublicInterfaces/SWIs`, line 94: agrees |
| Default cacheable and updateable areas | The 3.60 kernel's `src/Kernel/s/NewReset`, lines 412 and 422: agrees |
| CMOS bit for `*Configure Cache` | `src/PublicInterfaces/CMOS`, byte &C3 bit 5: agrees |
| Message wording | The published `HWSupport/ARM` module's Messages, revision `9c748a12203c`: agrees for the help, syntax and status texts, apart from capitals (On/Off). **The error "ARM3 not fitted" is not in it**; that file's equivalent is "Processor not recognised" |
| Dormant without an ARM3 | The `*ROMModules` screenshots |

**Not established:** the source of "ARM3 not fitted". The histories of the 90
mirrored RISC OS repositories don't contain it.

## !System and !Scrap (`src/ArcLibre/system`)

New obey files and help, with icons drawn by `tools/system_apps.py`. That file
says they are "set up as Acorn's were (their !System 0.56 and !Scrap 0.58,
January 1992)": the first one seen is used, and double-clicking one selects it.

**Not established: how the behaviour of Acorn's versions was determined.** The
exact versions and date suggest that a copy was looked at, but the repository
does not say. The variable names (`System$Path`, `Wimp$Scrap`, `Wimp$ScrapDir`)
also appear in the published Draw, Paint and !Printers sources.

## Podule's 3.11 wording (`src/Podule`)

Podule is recovered 3.60 source. ArcLibre changed 21 lines of its text, in
`patches/hardware/0001-arm2-build.patch`, described as "RISC OS 3.11's podule
wording". The upstream text is that of revision `b33cb3fa3237`.

Most replace "expansion card" with "podule" and change nothing else:

| Tag | Pinned 3.60 text | ArcLibre |
|---|---|---|
| `NoPod` | No installed expansion card | No installed podule |
| `NotExt` | Expansion card identity is not extended | Podule identity is not extended |
| `SpeedNo` | Requested speed setting not available for this expansion card | … for this podule |
| `ECNoSpd` | This expansion card does not support speed setting | This podule … |
| `NotEASI` | This expansion card has no EASI space | This podule … |
| `BadAddr` | Address out of range for Network expansion card loader | … Network podule loader |
| `ECNoNet` | This expansion card may not use the Ethernet address | This podule … |
| `NoPods` | There are no Expansion cards or Extension ROMs | There are no Podules or Extension ROMs |
| `HPDLPD` | \*Podules gives information about expansion cards installed in the computer | … podules … |
| `HPDLPDL` | \*PoduleLoad copies a file into the RAM of a specified expansion card | … podule |
| `SPDLPDL` | Syntax: \*PoduleLoad <expansion card number> … | … <podule number> … |
| `HPDLPDS` | \*PoduleSave copies the ROM of a specified expansion card into a file | … podule … |
| `SPDLPDS` | Syntax: \*PoduleSave <expansion card number> … | … <podule number> … |
| `HelpTexts`, 5 lines | The same five help and syntax texts, for a build without messages | The same changes |

Three do more:

| Tag | Pinned 3.60 text | ArcLibre | Support in published source |
|---|---|---|---|
| `PodStd` | Expansion card&nbsp;&nbsp;%1: %0 | Podule %1: %0 | none found; one space fewer |
| `BadPod` | Bad expansion card identifier | Bad podule number | a comment in the pinned `s/Interface`, line 1411: "so return 'Bad podule number'" |
| `NotAcrn` | Expansion card is not Acorn conformant | Podule is not 'Acorn' | none found |

[hardware](../hardware/RESULTS.md) says the text of `*Podules` with empty slots
was compared by hand with the owner's 3.11 ROM. That covers "Podule 0: No
installed podule" (`PodStd`, `NoPod`), as a comparison and not necessarily the
source.

Four of the help and syntax texts (`HPDLPDL`, `SPDLPDL`, `HPDLPDS`, `SPDLPDS`,
and their `HelpTexts` lines) are **word for word in Acorn's published source**:
the pinned revision has unused `Help` and `Syntax` files that still say
"podule", removed upstream in 2012 (commit `0f2c5709b8b0`). `HPDLPD` is close:
the published file says "gives information about podules on the system". ArcLibre
did not import those two files, and nothing says they were the source, so this
shows that the wording is public and not where ArcLibre got it.

The histories of the mirrored RISC OS repositories were searched for "No
installed podule", "Podule is not 'Acorn'" and "no Podules or Extension", with
no match.

**Not established: the source of the other changed strings**, and in
particular of `NotAcrn`, which is not a simple substitution. Some of these
messages may not have existed in 3.11 (EASI space came with the Risc PC); for
those "3.11's wording" can only mean its vocabulary.

## DOSFS boot sector (`src/ArcLibre/s/DOSFSBoot`)

New code: a FAT parameter block and a short x86 routine that prints a message,
waits for a key and calls INT 19h.

| Aspect | Source named in the repository |
|---|---|
| Layout | DOSFS's own published `h/DOSshape`; the format is stated in the source header |
| What it replaces | An MS-DOS 3.3-labelled sector in DOSFS's published source, which `tools/import_dosfs.py` removes ([results](../dosfs/RESULTS.md)) |
| Checks | `tools/check_dosfs_boot.py` |

**Not established:** whether its author had read the x86 code it replaces. The
import tool identifies that block exactly, so the project had it.

The relocation code beside it is covered in
[Drlink relocation code](drlink-relocation.md).

## Recovered components changed to match 3.11

The code is ArcLibre's own changes to published source; the fact copied is
listed with the basis recorded for it.

| Change | Recorded basis |
|---|---|
| Wimp border colour (`desktop-source/0004`) | Observed on a 3.11 machine |
| No FSLock in FileCore (`restoration/0032`) | "RISC OS 3.11 had no FSLock"; source not established |
| Branches at the hardware vectors (`restoration/0033`) | What SWIV and the FPEmulator need; that 3.11 had them is stated without a source |
| `INKEY(-256)` is &A4, and &28 clear (`restoration/0034`) | Comparison with the owner's 3.11 ROM |
| Version text (`restoration/0035`) | ArcLibre's own wording; 3.11's number is kept for `RMEnsure` |
| A5000-family probe (`restoration/0037`) | Published 3.60 kernel code, enabled again |
| `WimpMode Auto` (`restoration/0038`) | "as 3.11", recorded as checked in MacArch |

## The screenshots

- **Measurement screenshots** (used for !Calc, !Configure and PaletteUtil):
  who took them, on what, and where they are now is **not established**. None
  is in the repository. All 23 committed PNG files were looked at: 16 are
  ArcLibre captures, three are the ArcLibre icon, and the other four, since
  removed, are below.
- **Four real 3.11 screens were in the repository** until 31 December 2026:
  `docs/system-audit/reports/riscos311-rommodules-1.png` to `-4.png`, supplied
  by the project owner as evidence of 3.11's module list. They show a
  `*ROMModules` listing, and the first also shows the 3.11 icon bar with its
  icons. They remain in the Git history and in the 0.10.0 source and evidence
  archives, but were in no ROM or disc. The list itself is in `manifests/riscos311-module-baseline.json`.
