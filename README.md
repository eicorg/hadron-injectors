# EIC accelerator lattices

This repository contains working lattice models for the hadron injector
chain: the AGS and Booster rings and the transfer lines between the
polarized-proton Linac and the HSR. The HSR itself is maintained in
[jsberg-bnl/EIC-HSR](https://github.com/jsberg-bnl/EIC-HSR).

- `ags-lattice/` contains the canonical AGS MAD-X snapshot, cleaned MAD-X tree, and BMAD translation.
- `booster/` contains the canonical Booster MAD-X snapshot, cleaned MAD-X tree, and BMAD translation.
- `linac/` contains the RFQ, MEBT and DTL as a geometry-only MAD-X line (provisional).
- `ltb/` contains the archived MAD8 HEBT and Linac-to-Booster line and its MAD-X translation.
- `bta/` contains the installed Booster-to-AGS model and a working MAD-X deck.
- `atr/` contains the AGS-to-RHIC / HSR warm injection decks and their survey tables.
- `injection-chain/` places every line, RFQ to HSR, in common RHIC floor coordinates as one EICViBE geometry model.

The `source/` and top-level legacy files are preserved snapshots. Generated
Tao/MAD-X output and digested caches are excluded from version control where
possible. Each lattice directory contains its own provenance and validation
notes.
