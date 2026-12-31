# Superseded wording in the provenance document

`LICENSING.md` was written as components were added, so by ArcLibre 0.10.0 some
of it described earlier builds. These statements were replaced on 31 December
2026. The current statement is
[LICENSING.md](../../LICENSING.md).

| Subject | What it said | What had changed |
|---|---|---|
| Source repositories | "Every RISC OS source repository cited in this document and in `manifests/` is on the 4corn mirror of RISC OS Open's GitLab, because the canonical RISC OS Open GitLab is currently offline." | The canonical GitLab came back, and every pin was verified against it |
| Component inventory | `components.json` covers "every maintained component" | It was never extended to the later components; 29 were missing |
| Wimp, FontManager, ROMFonts | "runtime implementations in the experimental desktop" | They are in both released ROMs |
| Econet, FilerAct, DragASprit | "Those headers do not imply inclusion of working runtime modules." | All three modules now ship |
| Pinboard | "included in the experimental ROM" | In both released ROMs |
| SpriteExtend | "The pointer correction adds SpriteExtend 0.99" | It is an ordinary part of the desktop |
| BufferManager | "was previously present only as a public interface header" | It ships in both ROMs |
| ShellCLI and ADFSFiler | "no OSLib implementation or network sharing module is included" | Econet and NetFS ship; ShareFS still doesn't |
| DOSFS | "imported as a disc-loaded module, not as part of the ROM" | It is also a module in the 4 MB ROM |
| Alarm | "distributed on its own floppy … rather than in the ROM" | It is in the 4 MB ROM, and on the 2 MB ROM's extras floppy |
| Squash | "Its C codecs were already present for host asset generation; this imports the matching SWI and assembler implementations, not a different codec cohort." | A note on how the import was done |
