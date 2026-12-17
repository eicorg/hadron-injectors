# AGS-to-RHIC (AtR) and HSR warm injection line

The EIC HSR injection transfer line from the AGS extraction (H13) to the HSR
injection septum.

- `source/HSR-Injection-Global-020726.madx`: the full line, `GLOBAL` =
  `UWY25` + `UPSTREAM` + `NINECELL` + `DOWNSTREAM`, with its matching
  sections. Its launch survey starts at the AGS extraction (deck line 1723).
- `source/HSR-Injection-Downstream-100826.madx`: the standalone revised
  `DOWNSTREAM` section, revision 022226. Its header says the layout was
  verified on 2026-02-18.
- `survey/`: geometry-only MAD-X survey tables from the two decks. Each table
  is the deck's own SURVEY command (same launch frame), rerun with all
  columns written to TFS.
- `madx/make_surveys.py`: regenerates `survey/` from `source/`. It runs each
  deck unchanged up to that SURVEY command, dropping PLOT commands. Use
  `--check` to compare with the committed tables instead of replacing them.
  The script uses only the Python standard library.
- `madx/tests/run-baseline.sh`: runs `make_surveys.py --check`.
  - `survey-GlobalGLOBAL.tfs`: `GLOBAL` from the deck's launch survey,
    1033.856389 m.
  - `survey-GlobalDOWNSTREAM.tfs`: the `DOWNSTREAM` embedded in the Global
    deck, 106.769071 m.
  - `survey-DownstreamDOWNSTREAM.tfs`: the standalone `DOWNSTREAM`,
    106.7515584 m.

`../injection-chain/` uses `GLOBAL` up to `NINE_END`, followed by the
standalone `DOWNSTREAM`. That join is 12.7 mm / 0.08 mrad. The downstream end
reaches the HSR circulating septum face 44.9 mm / 0.85 mrad away.

The AtR optics in the Global deck use a gold-based AGS launch.
Proton extraction, AtR matching, the injection bump and spin tracking need
their own settings.

The HSR ring itself is maintained separately in jsberg-bnl/EIC-HSR.
