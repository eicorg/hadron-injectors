# Provenance

Snapshot made on 2026-12-17 on a BNL C-AD computer.

## Source files

From `/rap/lattices/ltb/` (dated 2004-09-08):

- `source/ltb.dat`: MAD8 lattice, line `HLTB` (Tank 9 to `IJFOIL`).
- `source/ltb.run`: MAD8 run file with the Tank 9 starting conditions.

The two plots in that directory (`betas.jpg`, `disp.jpg`) were not copied.
Hashes are in `SOURCE_MANIFEST.sha256`.

## Translation

`madx/hebt-ltb.madx` is generated, not hand-edited. `convert_ltb()` in
`../injection-chain/build.py` strips comments and continuations, maps MAD8
element and parameter statements to MAD-X, and drops `DH0`, which MAD-X does
not support. The beam is H⁻: mass 0.939294341 GeV, charge −1. The deck's
historical rigidity calibration is kept as in `ltb.dat`. The Twiss start
values (βx 2.1692 m, αx 0.61323, βy 2.2104 m, αy −0.97444) come from
`ltb.run`.

## Survey references

- LTB quadrupole centres: Booster TN203, Table 1 (https://technotes.bnl.gov/PDF?publicationId=28923#page=5)
- C5 injection geometry: Booster TN216, Appendix I and Table 2 (https://technotes.bnl.gov/PDF?publicationId=28977#page=5)
- Foil-plane H⁻ trajectory: C-A/AP/192, eq. 25 (https://technotes.bnl.gov/PDF?publicationId=31804#page=11)
