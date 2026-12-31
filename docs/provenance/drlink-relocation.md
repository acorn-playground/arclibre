# Drlink relocation code

Drlink, the linker in GCCSDK 3.4.6, is a GPL host tool. For some output
formats it adds code of its own to the file it writes. This records whether
any of that code is in a released ArcLibre ROM or disc image. **None is.** The
evidence archive published with each release is different: it holds test
programs with Drlink's program header. See "The evidence archive" below.

Checked on 31 December 2026 against ArcLibre 0.10.0 and 0.9.1. Changes made
since are under "Rewritten since 0.10.0".

## Drlink's licence

The pinned source is `riscos-dot-info/gccsdk` revision
`f79cb59110e2d13566678d923dadba0f97a1321d`, held in
`third_party/gcc-apcs26/sources/gccsdk-3.4.6-apcs26.tar.gz`. Paths are under
`gcc/riscos-aof/drlink/`.

- `stdcode.c`, lines 7–10, the file with the code Drlink adds to its output:
  "This program is free software; you can redistribute it and/or modify it
  under the terms of the GNU General Public License as published by the Free
  Software Foundation; either version 2 of the License, or (at your option)
  any later version."
- `COPYING`, lines 1–2: "GNU GENERAL PUBLIC LICENSE, Version 2, June 1991".
- `Drlink_doc`, "Copyright" section at the end: "Around 2001 David Daniels
  issued the source code of Drlink under GPL."

**No exception for Drlink's output was found.** The directory was searched for
"exception", "licence/license", "copyright", "public domain" and "freeware".
So if its code were in a shipped file, the GPL would have to be considered.

## What is linked with Drlink

Drlink links the C components. Everything else is assembled by AsAsm and
extracted from its object file without a linker. Offsets are from the start of
the ROM image, or of the module for the disc.

| Component | 2 MB ROM offset | 4 MB ROM offset | Bytes | Drlink mode | Drlink code |
|---|---:|---:|---:|---|---|
| SharedCLibrary | &17BD2C | &20C93C | 185,056 | `-bin` | none |
| Filer_Action | &1A9010 | &239C20 | 32,256 | `-bin` | none |
| !Edit | &1B0E14 | &241A24 | 17,588 | `-bin` | none |
| !Draw | &1B52CC | &245EDC | 180,576 | `-bin` | none |
| !Paint | &1E1430 | &272040 | 98,456 | `-bin` | none |
| Squash | &1F94CC | &28A0DC | 7,204 | `-bin` | none |
| DOSFS (ROM form) | – | &28BD04 | 49,136 | `-bin` | none |
| DOSFS (disc form, on the extras disc and the separate DOSFS floppy) | – | – | 50,992 | `-rmf`, code replaced | none |

The printing and Alarm discs hold no Drlink-linked file: their modules are
assembler, and their programs are BASIC.

Test programs built by `tests/build_*_app.py` use `-aif`, whose header does
contain Drlink code. They are in no ROM or release disc.

## How it was checked

1. **By construction.** For every row above the build requires that each byte
   of the linked file comes from an area of an input object file, and stops on
   any other byte (`tools/verify_c_desktop.py`, `tools/build_dosfs.py` and
   `tools/build_arclibre_rom.py`, "unmapped linked bytes").
2. **By search.** The four code arrays in `stdcode.c` (1, 32, 17 and 46 words)
   were extracted by a script and each run of four consecutive words, apart
   from runs that are mostly zeros or repeats, was searched for in both ROMs and the extras disc of 0.10.0 and 0.9.1, the
   three component floppies and the three demonstration hard discs. The
   relocation routines gave no match in any image. The only match for any array
   was `MOV R0,#0` to `MOV R3,#0`, four instructions that clear four
   registers, at eight places in each ROM. No match is longer than those
   four words. The one-word array is too short to search for; point 1 covers it.

## The evidence archive

Each release also has an evidence archive (`arclibre-VERSION-evidence.tar.gz`),
which keeps the test programs and test discs. Every file in the 0.10.0 archive
that isn't a log, report, picture or nested archive (1,757 files) was searched
for any six distinctive consecutive words of the arrays in `stdcode.c`:

- **Drlink's AIF header is in it**: in the `client.aif` of the `ram-app`,
  `squash-app`, `stream-app`, `task-service-app` and `utility-app` tests, and in
  the `application.adf` test disc beside each. This is `aifcode`, the header and
  a short routine that clears memory.
- **Drlink's relocation routines are not in it**: neither `modcode` nor
  `relocode` matched.

`aifcode` is in the same GPL file, and no output exception was found, so the
question of its terms does arise for those five test programs. The project owner
decided on 31 December 2026 to leave them out of future evidence archives, with
the test discs that hold them (`tools/package_arclibre.py`).
The 0.9.1 archive was searched too, with the same result.

## The disc DOSFS

In releases up to 0.10.0 (see below for the version since), this is how it was
done. It is the one module that has to relocate itself, and the one Drlink would
give its own routine. The build uses `drlink -rmf` only to cross-check the
relocation table, then appends:

| Part | Offset in the module | Bytes | Origin |
|---|---:|---:|---|
| Relocation code and two address words | &C40C | 68 | `src/ArcLibre/s/DOSFSReloc`, Apache-2.0 |
| Table: 183 offsets and a terminator | &C450 | 736 | derived by the build |

The table comes from linking the module at &8000 and &1238000 and comparing the
two; each word that differs must differ by exactly the base difference.

Until December 2026 `LICENSING.md` said that Drlink's relocation sequence was
in the module. That was wrong for 0.9.1 and 0.10.0.

## Rewritten since 0.10.0

The replacement routine and its table format were rewritten on 31 December 2026,
because nothing showed how the first version was written (next section).

- **Who wrote it:** a new AI agent (Claude), working in an empty directory from
  a written contract. The contract gave the entry conditions, the registers to
  preserve and the need to run repeatedly and after a move. It did not describe
  Drlink's routine or the earlier ArcLibre one, and the agent was told not to
  look for either.
- **What the agent reported:** it saw no existing relocation routine and looked
  nothing up. It added that it cannot inspect its training data, and that coding
  gaps as bytes is a common technique.
- **What it was not:** the agent that wrote the contract and built the stub in
  had read Drlink's routine. It did not change the stub's instructions.

| Part | Bytes | Origin |
|---|---:|---|
| `src/ArcLibre/s/DOSFSReloc`: 19 instructions and three fields | 88 | the new agent |
| Table: 181 addresses, coded as word gaps in bytes | 208 | `tools/dosfs_reloc_table.py`, the new agent |

`tests/test_dosfs_reloc.py` runs the instructions in a small ARM2 interpreter,
and the build requires the assembled stub to be those instructions. The build
also stops if Drlink's routine is anywhere in the module. `tests/run_dosfs.py`
loads, reinitialises, moves and kills the module on the emulated machine.

## Not established for releases up to 0.10.0

**Whether the first `DOSFSReloc` was written without reference to Drlink's
routine.**

- `tools/build_dosfs.py` quoted the first 15 instruction words of Drlink's
  routine and named its source file, so that the build could recognise and
  replace it. Drlink's routine was therefore known when the build was written.
- Both files first appear in the first public commit, `3c519f6`. Nothing in
  the repository says how the replacement was written, or by whom.
- The two do the same job in the same broad way: find the difference between
  the linked and actual addresses, return if it is zero, then add it to each
  word listed in a table ending in −1, with two address words after the code.
  The instructions, register use and register preservation differ.

The quoted words have been replaced in the build by their SHA-256. They were
in the source archives of releases up to 0.10.0, but in no ROM or disc.
