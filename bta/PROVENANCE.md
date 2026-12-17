# Provenance

Snapshot made on 2026-12-17 on a BNL C-AD computer.

## Source files

From `/operations/app_store/BtAModel/`:

- `source/BtA.madx` (dated 2008-10-08). Its `call` to
  `/operations/app_store/BtAModel/L20_A15.madx` is an absolute path. It was
  left unchanged in `source/`; `madx/bta.madx` drops it.
- `source/L20_A15.madx` (dated 2008-06-24).

The editor backup `BtA.madx~` was not copied. Hashes are in
`SOURCE_MANIFEST.sha256`.

## Survey reference

Installed quadrupole centres: Booster TN221, Table 1, in AGS grid inches
(`BTA_QUADS` in `../injection-chain/chain.py`).
