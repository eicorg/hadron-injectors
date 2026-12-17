# Polarized-proton Linac front end and DTL

Geometry-only description of the RFQ, MEBT and nine-tank 200 MeV drift-tube
Linac (DTL) on the polarized-proton (H⁻) path. The upstream source (OPPIS) and
LEBT are not modelled yet.

- `madx/linac.madx`: line `RFQ_MEBT_DTL`, element spans only (no RF, no
  focusing). Total 147.1439 m from the RFQ vane start to the Tank 9 exit.
- `madx/tests/run-baseline.sh`: surveys the line and checks the total span.
- `source/parmila/pol.in`: archived 2012 polarized PARMILA DTL input, kept as
  the reference for a future optics model. It is not read by any script here.

**Status: provisional.** The RFQ is its 1.6189 m vane span and the MEBT its
0.7 m nominal length. Tank lengths and exit stations are the historical PARMILA
column of AGS/AD/TN338, Table 1. `../injection-chain/build.py` places the line
by extrapolating the Tank 9 exit tangent upstream. None of the interfaces has
been checked against a mechanical survey. See `PROVENANCE.md`.
