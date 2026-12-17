# Polarized-proton injector chain: RFQ to HSR

**RFQ → MEBT → 200 MeV DTL → HEBT → LTB → Booster stripping foil → Booster → BtA → AGS → AtR → HSR**

This directory assembles every line in this repository, plus the HSR from
[jsberg-bnl/EIC-HSR](https://github.com/jsberg-bnl/EIC-HSR), into one
floor-geometry model in common RHIC coordinates. The result is an
[EICViBE](https://github.com/yuehao/EICViBE) machine with 10 branches and
6950 elements.

It is a geometry study. Optics are carried only where a source deck supplies
them (the HLTB Twiss replay). Polarization, matching and the injection bump
are not modelled.

![Plan view](layout.svg)

## Files

| File | Contents |
|---|---|
| `build.py` | Entry point. Converts the LTB, builds the Linac spans, places every branch and writes the outputs below. |
| `chain.py` | Ring and BtA surveys, survey-point fits, H10→H13 chord, HSR placement, EICViBE assembly and checks. |
| `survey.py` | Frame and branch types (MAD-X orientation conventions). |
| `machine/` | The EICViBE machine (`eicvibe check machine`). |
| `survey.csv` | Exit frame of every element in RHIC floor coordinates (metres, radians). |
| `joins.json` | Position and heading gaps between independently placed branches, with the placement patch for each. |
| `hebt-ltb-survey.tfs`, `hebt-ltb-twiss.tfs` | Reference output of `../ltb/madx/hebt-ltb.madx`. |
| `tn216_check.py`, `tn216_check.log` | C5 injection check against Booster TN216. |
| `plan.py`, `layout.svg` | Plan view drawn from `survey.csv`. |

## How each branch is placed

Each branch is placed from its own survey evidence. Patches in the machine
absorb the differences between branches, so every branch keeps its surveyed
floor position.

| Branch | Source in this repo | Placement |
|---|---|---|
| `rfq_mebt_dtl` | `../linac/` | Extrapolated upstream along the Tank 9 exit tangent. **Provisional.** |
| `hebt`, `ltb` | `../ltb/` | Rigid horizontal fit of 13 quadrupole centres, Booster TN203, Table 1: max 1.04 mm. |
| `booster` | `../booster/madx` | Midpoints of the upstream and downstream magnetic-axis fiducials of 11 quadrupoles, Booster TN164, Table 1: max 1.56 mm. |
| `bta` | `../bta/` | 14 installed quadrupole centres, Booster TN221, Table 1: max 0.18 mm. QH4 and QV5 (26.6, 81.8 mm) are left out. |
| `ags` | `../ags-lattice/madx` | H13 straight centre on the RD/75 survey point SS-H13, with the extraction heading. |
| `ags_h10_to_h13` | none | One straight chord from the H10 septum centre to the AtR launch. **Provisional**, pending an extracted-ray model through the fringe fields. |
| `atr_hsr`, `hsr_warm_inj` | `../atr/` | The deck's own launch survey; `GLOBAL` to `NINE_END`, then the standalone `DOWNSTREAM`. |
| `hsr` | EIC-HSR `hi-8s-2c/p-inj` at `7d94bee` | Rotated about the RHIC centre. It matches the August workbook circulating face to 0.0002 mm and is reversed into beam order. |

The vertical plane of the LTB, Booster, BtA and AGS is provisionally set to
the H10 beam height, 1.711363 m (RHIC/AP/12, eq. 6). AGS grid inches convert
to RHIC coordinates as in AD/RHIC/RD/82, section 4 and Appendix B.

## Interfaces

| Interface | Position | Heading | Status |
|---|---|---|---|
| DTL → HEBT → LTB | 0 | 0 | Exact by construction. |
| LTB end → Booster IJFOIL | 203 mm | 2.60 mrad | The LTB and Booster placements agree. The gap is the equivalent C5 bend of the MAD8 LTB; see below. |
| Booster F3 → BtA | 184 mm | 31.97 mrad | The extraction reference trajectories still need reconciling. |
| BtA → AGS L20 | 80 mm | 6.14 mrad | |
| AGS H10 → H13 survey point | 1129 mm | 7.75 mrad | Chord placeholder. |
| H13 → AtR | 0 | 2.32 mrad | |
| AtR → HSR warm injection | 12.7 mm | 0.08 mrad | Global and standalone downstream decks. |
| Warm injection → HSR septum | 44.9 mm | 0.85 mrad | |

### C5 injection check

`tn216_check.py` compares the placed LTB and Booster with the injection-region
geometry of [Booster TN216, Appendix I and Table 2](https://technotes.bnl.gov/PDF?publicationId=28977#page=5),
which is given in AGS grid metres. It uses only quantities that do not depend
on the floor frame.

| Quantity | TN216 | This layout |
|---|---|---|
| Angle between LTB line HI and C5 output line FG | −120.18 mrad | −120.12 mrad |
| C5 tangent point, perpendicular to HI | −20.90 mm | −20.24 mm |
| C5 tangent point, along HI from the QV13 centre | 2450.83 mm | 2450.96 mm |
| C5 exit F, along / perpendicular to FG from the QV13 centre | 3643.73 / −314.57 mm | 3643.96 / −313.79 mm |

The independently fitted TN203 LTB and TN164 Booster frames agree to better
than 1 mm and 0.06 mrad. The 203 mm residual at the foil comes from the
archived MAD8 model, not from the survey. `HLTB` represents the H⁻ path
through C5 as one `DHC5` sector bend of 1.4656 m and −117.5 mrad, starting
1.989 m after the QV13 centre. TN216 puts the field entry point I 1.17659 m
after QV13 and the foil 0.2726 m after F; the ring model places `IJFOIL`
0.2835 m after F.

At the foil plane the converted LTB arrives 15.6 mm inside the C6
centreline at 2.60 mrad. The integrated H⁻ trajectory of
[C-A/AP/192, eq. 25](https://technotes.bnl.gov/PDF?publicationId=31804#page=11)
arrives at −29.3 mm and −2.88 mrad, with negative toward the ring centre.
Use C-A/AP/192, not the end of `HLTB`, for foil-plane positions.

## Open items

- OPPIS and LEBT: no installed element stations or survey tie to the RFQ.
- RFQ, MEBT and DTL interfaces: nominal lengths and PARMILA stations, not a
  mechanical survey.
- Common elevation of the LTB, Booster, BtA and AGS: provisional.
- Booster F3 → BtA: reconcile the extraction trajectory.
- AGS H10 → H13: replace the chord with an extracted-ray model.
- AtR survey tables: regenerate them from the decks with a kept script.
- Proton settings for AtR and the HSR injection bump.

## Build

Requirements: MAD-X 5.09.01, and Python with EICViBE at commit
`2a2bdd83151f08849b06b6553db9204ed0f6cfeb` and NumPy. You also need a clone
of jsberg-bnl/EIC-HSR that contains commit `7d94bee`. Every other input is
read from this repository.

```bash
python injection-chain/build.py /path/to/EIC-HSR --madx /path/to/madx
eicvibe check injection-chain/machine
python injection-chain/tn216_check.py > injection-chain/tn216_check.log
python injection-chain/plan.py
```

`build.py` also rewrites `../ltb/madx/hebt-ltb.madx`. The last two scripts
read only `survey.csv`. They need only the standard library, plus NumPy for
`tn216_check.py`.

The committed outputs were built from this repository with MAD-X 5.09.01.
They are identical to the EICViBE-ThinkingCap `proton-source-to-hsr` study.
