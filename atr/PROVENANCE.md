# Provenance

## Source files

The two MAD-X decks were supplied to the EICViBE-ThinkingCap HSR injection
review. Their hashes match the ones recorded in that review:

- `HSR-Injection-Global-020726.madx`, with a design modification dated
  2025-11-06 in its header.
- `HSR-Injection-Downstream-100826.madx`, with design revision 022226 in its
  header.

## Derived survey tables

The `survey/` tables were made with MAD-X 5.08.01 on 2026-12-16 from these
decks, keeping geometry only. The script that extracted them was not kept.
Regenerating them from `source/` with a checked script is an open item.
Until then, treat their hashes in `SOURCE_MANIFEST.sha256` as the reference.

## Engineering cross-check

The HSR circulating reference face (rows 123–124 of
`Stick-Build_EIC_HSR_Warm-Injctn_DS_EL-11Aug2026.xlsx`, SHA-256
`a22570fc5c6fa8ca565fbabb0dd571bc40776d5a30e53e563898190f230dc9fa`) is used
as a check in `../injection-chain/chain.py`. The workbook itself is not in
this repository.
