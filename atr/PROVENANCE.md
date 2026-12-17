# Provenance

## Source files

The two MAD-X decks were supplied to the EICViBE-ThinkingCap HSR injection
review. Their hashes match the ones recorded in that review:

- `HSR-Injection-Global-020726.madx`, with a design modification dated
  2025-11-06 in its header.
- `HSR-Injection-Downstream-100826.madx`, with design revision 022226 in its
  header.

## Derived survey tables

The `survey/` tables were written by MAD-X 5.08.01 on 2026-12-16 from these
decks. Each one is the SURVEY the deck itself defines:

| Table | Deck | Sequence and launch |
|---|---|---|
| `survey-GlobalGLOBAL.tfs` | Global | `GLOBAL` from the AGS extraction: THETA0=2.099848558, PHI0=0.00015, PSI0=−0.000078, X0=31208.166445, Y0=1.712859, Z0=30281.536417 m |
| `survey-GlobalDOWNSTREAM.tfs` | Global | `DOWNSTREAM` as embedded in the Global deck: THETA0=0.880733506, X0=31829.18112, Y0=0, Z0=30638.0066 m |
| `survey-DownstreamDOWNSTREAM.tfs` | Downstream | standalone `DOWNSTREAM`, same launch |

`madx/make_surveys.py` regenerates them. With MAD-X 5.09.01 (2026-12-17) it
reproduced all three tables (694, 78 and 51 rows) with identical element
names and order, and positions within 1 µm, the last printed digit. The
committed tables were kept so that the outputs of `../injection-chain/` stay
unchanged.

## Engineering cross-check

The HSR circulating reference face (rows 123–124 of
`Stick-Build_EIC_HSR_Warm-Injctn_DS_EL-11Aug2026.xlsx`, SHA-256
`a22570fc5c6fa8ca565fbabb0dd571bc40776d5a30e53e563898190f230dc9fa`) is used
as a check in `../injection-chain/chain.py`. The workbook itself is not in
this repository.
