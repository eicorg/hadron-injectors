# AGS-to-RHIC (AtR) and HSR warm injection line

The EIC HSR injection transfer line from the AGS extraction (H13) to the HSR
injection septum.

- `source/HSR-Injection-Global-120826.madx`: the full line, `GLOBAL` =
  `UWY25` + `UPSTREAM` + `NINECELL` + `DOWNSTREAM`, with its matching
  sections, as revised by Petra Adams on 2026-12-08. Only the downstream
  section changed: a three-magnet septum, 1.0 m quadrupoles, 12 quadrupoles.
  The deck declares `DOWNSTREAM` twice. MAD-X uses the second declaration
  (deck line 1581, ending at `S3_DST`), and that is the revised line. The
  first declaration still names the old devices. Downstream BPMs and
  correctors have not been placed yet. The launch survey starts at the AGS
  extraction (deck line 1776).
- `source/HSR-Injection-Downstream-100826.madx`: the standalone revised
  `DOWNSTREAM` section from October, revision 022226. Its header says the
  layout was verified on 2026-02-18. The Global deck's `DOWNSTREAM` has the
  same geometry: all 24 magnets agree to 1e-8 m. The Global deck renames
  its elements with a `_DST` suffix and adds two empty 1 m quadrupole slots
  (`Q1_DST_DRFT`, `Q2_DST_DRFT`). This deck is kept as a cross-check.
- `survey/`: geometry-only MAD-X survey tables from the two decks. Each table
  is the deck's own SURVEY command (same launch frame), rerun with all
  columns written to TFS.
- `madx/make_surveys.py`: regenerates `survey/` from `source/`. It runs each
  deck unchanged up to that SURVEY command, dropping PLOT commands. Use
  `--check` to compare with the committed tables instead of replacing them.
  The script uses only the Python standard library.
- `madx/tests/run-baseline.sh`: runs `make_surveys.py --check`.
  - `survey-GlobalGLOBAL.tfs`: `GLOBAL` from the deck's launch survey,
    1033.838877 m. `DOWNSTREAM_START` is at 927.0873185 m.
  - `survey-GlobalDOWNSTREAM.tfs`: the `DOWNSTREAM` embedded in the Global
    deck, 106.7515584 m.
  - `survey-DownstreamDOWNSTREAM.tfs`: the standalone `DOWNSTREAM`,
    106.7515584 m.

`../injection-chain/` uses `GLOBAL` up to `NINE_END`, followed by the
Global deck's `DOWNSTREAM` at its own launch (`survey-GlobalDOWNSTREAM.tfs`).
That join is 12.7 mm / 0.08 mrad. The two launches differ mainly in height:
`GLOBAL` arrives at `DOWNSTREAM_START` 11.9 mm high, while the standalone
launch is at Y0=0. When the whole of `GLOBAL` is surveyed, its end lies
21.4 mm from the `DOWNSTREAM` end (4.8, 20.7 and −2.7 mm in X, Y and Z). The downstream end
reaches the HSR circulating septum face 44.9 mm / 0.85 mrad away.

The AtR optics in the Global deck use a gold-based AGS launch.
Proton extraction, AtR matching, the injection bump and spin tracking need
their own settings.

The HSR ring itself is maintained separately in jsberg-bnl/EIC-HSR.
