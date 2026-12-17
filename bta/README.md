# Booster-to-AGS (BtA) transfer line

- `source/BtA.madx`, `source/L20_A15.madx`: the installed BtA model from the
  C-AD operations model area (2008).
- `madx/bta.madx`: working deck for current MAD-X. It defines `BTA_L20`, from
  the Booster F3 extraction through the AGS L20 septum (78.89160423 m). The
  edits are listed at the top of the file. `../injection-chain/chain.py`
  makes the same edits to the source before it surveys the line.
- `madx/tests/run-baseline.sh`: surveys `BTA_L20` and checks its length.

The `L20_A15.madx` continuation and the `NBA15MAD` section are kept in
`source/` but are not used.

In the chain layout, 14 of the 16 installed quadrupole centres from Booster
TN221, Table 1 fit the line to within 0.18 mm. QH4 and QV5 are 26.6 mm and
81.8 mm off and are left out of the fit.

Two features of this deck are not survey geometry. The chain build handles
them as described in `../injection-chain/README.md`, "Booster extraction
hand-off":

- The deck begins in the Booster at F3. It models the four F3 kicker
  modules as 8 mrad rbends (32 mrad in total; the operating kick is about
  5 mrad). The chain starts BtA at the F6 septum entrance instead.
- `DR001 = S_MW006 - S_PUE001+0.6-0.4331` adds 0.1669 m that the TN221
  stations do not support. The chain uses `S_MW006 - S_PUE001` for
  geometry.

With both, BtA meets the ring 62.5 mm outside the design orbit at the
septum, which matches the documented bump plus kick (62–67 mm).
