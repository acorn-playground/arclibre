# Components written to match RISC OS 3.11

Acorn never published the source of some RISC OS 3.11 components. ArcLibre has
new code in their place, and changes a few recovered components to behave as
3.11 did. This records, for each one, what the repository says it was based on.

Compiled on 31 December 2026 from the repository at ArcLibre 0.10.0; what has
been replaced since is marked. A source
is listed only if a file here names it. **Not established** means the
repository does not say. What was *not* consulted needs a
statement from the project owner; those made are in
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
and WindowUtils modules, and says the last two have a title, a help string and
"no code". The project's private development repository has the same text from
its first appearance, in commit `6430f4d` (28 October 2026), with no source.
**Not established:** how those sizes, and that statement, were obtained.

The project owner's recollection, on 31 December 2026, is that the ROM was not
used in development, that any comparison was run by a separate agent, and that
the sizes came from another agent working in a "clean room". No record of a
separate agent, or of what passed between it and the agents writing ArcLibre,
was found. The agent logs from October 2026 no longer exist. The development
repository's commits from the comparisons also contain the code changes made
because of them (`2b04994`, `6430f4d`).

## !Calc (`src/ArcCalc`)

| Aspect | Source named in the repository |
|---|---|
| Version 2.00 (31 December 2026) | An original design by a separate AI agent, given only [a brief](../calc/BRIEF.md) of functions and technical limits; it reported reading no other file. The brief was written by an AI session that had seen version 1.00 |
| Version 1.00 (up to 0.10.0): layout and behaviour | RISC OS 3 User Guide (3.10), Applications Guide ch. 6; the RISC OS 2 A3000 guide; "measured 3.11 screenshots" ([results](../calc/RESULTS.md)) |
| Icon | `!calc` in the pinned Apache-2.0 Wimp sprites |
| Info box | ArcLibre's own; Acorn's wording "is not documented anywhere" |
| Digits and overflow | ArcLibre's choice |

**Not established:** which web sites the screenshots came from.

## !Configure (`src/ArcConfigure`)

| Aspect | Source named in the repository |
|---|---|
| Version 2.00 (31 December 2026): window | An original design by a separate AI agent, given only [a brief](../configure/BRIEF.md) and ArcLibre's settings code without its windows; it reported reading nothing else. The brief was written by an AI session that had seen version 1.00 |
| Version 1.00 (up to 0.10.0): windows | RISC OS 3 User Guide (3.10), Applications Guide ch. 5; "measured 3.11 screenshots" of the Configuration, Mouse, Keyboard, Screen and Window manager windows ([results](../configure/RESULTS.md)) |
| Version 1.00: Net window | The published 3.60 Configure's template, checked against the owner's 3.11 ROM ([network](../network/RESULTS.md)) |
| CMOS encodings, both versions | The published 3.60 Configure source and the ROM's own modules |
| Nine section icons | The published 3.60 Configure, Apache-2.0, unmodified images renamed `cfg_*` ([manifest](../../manifests/configure-inputs.json)) |
| Other icons | The pinned Wimp sprites |

The statement that !Configure 1.00 used "no Acorn code or templates" is right about
what was in the module, but too broad about its sources: the Net window's layout
followed Acorn's published 3.60 template, and the encodings, still in use, follow its source.
Both are Apache-2.0.

**Not established:** which web sites the screenshots came from.

## PaletteUtil (`src/ArcPalette`)

| Aspect | Source named in the repository |
|---|---|
| Version 1.00 (31 December 2026): window and menu | An original design by a separate AI agent, given only [a brief](../palette/BRIEF.md) and ArcLibre's code without its window; it reported reading nothing else, and a vague general memory of the RISC OS palette program, which its [design notes](../palette/DESIGN.md) say how it avoided. The brief was written by an AI session that had seen version 0.10 |
| Version 0.10 (up to 0.10.0): window and behaviour | RISC OS 3 User Guide (3.10), pp. 115–118; Programmer's Reference Manual vol. 3; "measured 3.11 screenshots" ([results](../archimedes-desktop/RESULTS.md)) |
| Icon | `palette` in the pinned Wimp sprites |

**Not established:** which web sites the screenshots came from.

## ARM3Support (`src/ARM3Support`)

| Aspect | Source named in the repository, and whether it checks out |
|---|---|
| Commands, SWIs and behaviour | RISC OS 3 Programmer's Reference Manual, ARM3 chapter |
| SWI chunk &280 | `src/PublicInterfaces/SWIs`, line 94: agrees |
| Default cacheable and updateable areas | The 3.60 kernel's `src/Kernel/s/NewReset`, lines 412 and 422: agrees |
| CMOS bit for `*Configure Cache` | `src/PublicInterfaces/CMOS`, byte &C3 bit 5: agrees |
| Message wording | The published `HWSupport/ARM` module's Messages, revision `9c748a12203c`: agrees for the help, syntax and status texts, apart from capitals (On/Off). **The error "ARM3 not fitted" is not in it**; that file's equivalent is "Processor not recognised" |
| Dormant without an ARM3 | The `*ROMModules` screenshots |

Releases up to 0.10.0 have the error text "ARM3 not fitted", whose source is
**not established**. On 31 December 2026 it was replaced with new wording, "This
computer has no ARM3 processor".

## !System and !Scrap (`src/ArcLibre/system`)

**Rewritten on 31 December 2026**, after 0.10.0, by a new AI agent (Claude)
working in an empty directory:

- **What it was given:** a written contract with the variables' names and
  meanings, the two directory names, and the rule that the first copy seen wins
  and a double-click selects a copy. The agent that wrote the contract had read
  ArcLibre's earlier files, but not Acorn's.
- **What it consulted:** the RISC OS 3 Programmer's Reference Manual at
  riscos.com (Obey files, system variables, the Filer, the Wimp).
- **What it reported:** it saw no existing !System or !Scrap file or icon. It
  cannot inspect its training data.
- **What is distinctive:** the help text, comments and icons are free choices.
  The working lines of the Obey files are not: any version that sets these
  variables correctly will have nearly the same ones.

The rest of this section describes releases up to 0.10.0.

New obey files and help, with icons drawn by `tools/system_apps.py`. That file
said they were "set up as Acorn's were (their !System 0.56 and !Scrap 0.58,
January 1992)": the first one seen is used, and double-clicking one selects it.

**Acorn's files were very probably read.** Researched on 31 December 2026; the
project owner does not remember. The evidence:

- Acorn's Level 4 File Server discs (Issue 2 and Release 3) hold both
  applications, and their files contain the exact version texts "!System,
  version 0.56 (7-Jan-1992)" and "!Scrap/!System, version 0.58 (20-Jan-1992)".
- Copies of those discs were saved in the MacArch project on 24 October 2026,
  six days before ArcLibre's !System and !Scrap were committed. MacArch's
  Level 4 support was written from "the disc's own files".
- MacArch gained the same two applications on the same day as ArcLibre
  (`78ff42e`, 30 October 2026). Its source gives the same versions and date,
  and says that the files, help text and icons "are new, not copied from
  Acorn's discs".

No log shows the files being opened. ArcLibre's files have not been compared
with Acorn's.

The variable names (`System$Path`, `Wimp$Scrap`, `Wimp$ScrapDir`)
also appear in the published Draw, Paint and !Printers sources.

## Podule's wording (`src/Podule`)

**Replaced on 31 December 2026.** Every changed text is now Acorn's published
3.60 text with "podule" in place of "expansion card", and nothing else changed.
The rest of this section describes releases up to 0.10.0. The three texts that
did more than that are now:

| Tag | Up to 0.10.0 | Now |
|---|---|---|
| `PodStd` | Podule %1: %0 | Podule&nbsp;&nbsp;%1: %0 |
| `BadPod` | Bad podule number | Bad podule identifier |
| `NotAcrn` | Podule is not 'Acorn' | Podule is not Acorn conformant |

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
those "3.11's wording" can only mean its vocabulary. All the changes came in one
development commit, `6430f4d`, which says only "3.11's podule wording". The
project owner does not know the source. `NotAcrn` is an error about a fitted
card, and the recorded comparison had no card fitted, so that comparison does
not explain it.

## DOSFS boot sector (`src/ArcLibre/s/DOSFSBoot`)

New code: a FAT parameter block and a short x86 routine that prints a message,
waits for a key and calls INT 19h.

| Aspect | Source named in the repository |
|---|---|
| Layout | DOSFS's own published `h/DOSshape`; the format is stated in the source header |
| What it replaces | An MS-DOS 3.3-labelled sector in DOSFS's published source, which `tools/import_dosfs.py` removes ([results](../dosfs/RESULTS.md)) |
| Checks | `tools/check_dosfs_boot.py` |

The project owner confirmed on 31 December 2026 that the x86 code it replaces
was not used in writing it. The import tool identifies that block exactly, so
the project did have it.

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

- **Measurement screenshots** (used for !Calc 1.00, !Configure 1.00 and PaletteUtil 0.10):
  the project owner took them from the Internet. Which sites, and where the
  images are now, is **not established**. None is in the repository. All 23 committed PNG files were looked at: 16 are
  ArcLibre captures, three are the ArcLibre icon, and the other four, since
  removed, are below.
- **Four real 3.11 screens were in the repository** until 31 December 2026:
  `docs/system-audit/reports/riscos311-rommodules-1.png` to `-4.png`, supplied
  by the project owner as evidence of 3.11's module list. They show a
  `*ROMModules` listing, and the first also shows the 3.11 icon bar with its
  icons. They remain in the Git history and in the 0.10.0 source and evidence
  archives, but were in no ROM or disc. The list itself is in `manifests/riscos311-module-baseline.json`.
