# HEBT and Linac-to-Booster (LTB) line

The 200 MeV H⁻ transport from the Linac Tank 9 exit through the high-energy
beam transport (HEBT) and the LTB, ending at the Booster stripping foil
(`IJFOIL`) after the C5 dipole.

- `source/ltb.dat`, `source/ltb.run`: the archived MAD8 lattice (`HLTB =
  (HEBT, LTB)`) and its run file, which holds the Tank 9 Twiss conditions.
- `madx/hebt-ltb.madx`: MAD-X translation written by
  `../injection-chain/build.py` (function `convert_ltb`). It surveys `HLTB`
  and replays the archived Twiss. `HLTB` is 55.858960 m to `IJFOIL`
  (HEBT 18.209 m, LTB 37.650 m).
- `madx/tests/run-baseline.sh`: runs the deck and compares its survey and
  Twiss data with the reference tables in `../injection-chain/`.

The optics is a historical tune, not a current machine state. All 13 LTB
quadrupole centres fit Booster TN203, Table 1 to within 1.04 mm (horizontal
rigid fit; see `../injection-chain/`).

**Known limitation.** `HLTB` represents the H⁻ path through C5 as one
equivalent `DHC5` sector bend (1.4656 m, −117.5 mrad). It begins 1.989 m
after QV13, whereas Booster TN216 puts the field entry 1.17659 m after QV13.
The end of `HLTB` therefore misses the ring foil by 203 mm / 2.60 mrad. Use
C-A/AP/192 eq. 25 for foil-plane positions. See
`../injection-chain/README.md`, "C5 injection check".
