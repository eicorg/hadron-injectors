# Provenance

## Source files

The two MAD-X decks were supplied to the EICViBE-ThinkingCap HSR injection
review. Their hashes match the ones recorded in that review:

- `HSR-Injection-Global-120826.madx` (SHA-256
  `b46fb9d906de39b5f9a3b8891bf855c38e54d6b1590c83b2da3d6fb815bade4a`). Petra
  Adams revised it on 2026-12-08, and the header records the date. It came from
  the EICViBE-ThinkingCap HSR injection review (commit 549c7dd), and replaces
  `HSR-Injection-Global-020726.madx` (SHA-256 `6ddaa5dc…78bc`, design
  modification 2025-11-06). That deck is in this repository's history up to
  commit d5e7c12. Up to `NINE_END` (927.0873185 m) the two decks survey
  identically, to 1e-12 m.
  Petra Adams sent the deck to Vahid Ranjbar by email as the updated
  downstream part of the HSR injection line, with correctors and BPMs still
  to be added.
- `HSR-Injection-Downstream-100826.madx`, with design revision 022226 in its
  header.

## Derived survey tables

`survey-DownstreamDOWNSTREAM.tfs` was written by MAD-X 5.08.01 on 2026-12-16.
The two Global tables were regenerated from the 120826 deck by MAD-X 5.09.01
on 2026-12-17. Each one is the SURVEY the deck itself defines:

| Table | Deck | Sequence and launch |
|---|---|---|
| `survey-GlobalGLOBAL.tfs` | Global | `GLOBAL` from the AGS extraction: THETA0=2.099848558, PHI0=0.00015, PSI0=−0.000078, X0=31208.166445, Y0=1.712859, Z0=30281.536417 m |
| `survey-GlobalDOWNSTREAM.tfs` | Global | `DOWNSTREAM` as embedded in the Global deck: THETA0=0.880733506, X0=31829.18112, Y0=0, Z0=30638.0066 m |
| `survey-DownstreamDOWNSTREAM.tfs` | Downstream | standalone `DOWNSTREAM`, same launch |

`madx/make_surveys.py` regenerates them (670, 54 and 51 rows). With the
020726 deck, MAD-X 5.09.01 reproduced the earlier 5.08.01 tables to within
1 µm, the last printed digit.

## Engineering cross-check

The HSR circulating reference face (rows 123–124 of
`Stick-Build_EIC_HSR_Warm-Injctn_DS_EL-11Aug2026.xlsx`, SHA-256
`a22570fc5c6fa8ca565fbabb0dd571bc40776d5a30e53e563898190f230dc9fa`) is used
as a check in `../injection-chain/chain.py`. The workbook itself is not in
this repository.
