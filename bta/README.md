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
81.8 mm off and are left out of the fit. The Booster F3 → BtA join is
184 mm / 32.0 mrad and still needs a reconciled extraction trajectory.
