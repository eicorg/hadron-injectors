# Polarized-proton injector chain: RFQ to HSR

**RFQ → MEBT → 200 MeV DTL → HEBT → LTB → Booster stripping foil → Booster → BtA → AGS → AtR → HSR**

This directory assembles every line in this repository, plus the HSR from
[jsberg-bnl/EIC-HSR](https://github.com/jsberg-bnl/EIC-HSR), into one
floor-geometry model in common RHIC coordinates. The result is an
[EICViBE](https://github.com/yuehao/EICViBE) machine with 10 branches and
6915 elements.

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
| `bta` | `../bta/` | 14 installed quadrupole centres, Booster TN221, Table 1: max 0.18 mm. QH4 and QV5 (26.6, 81.8 mm) are left out. Starts at the F6 septum entrance; `DR001` at its station spacing (see below). |
| `ags` | `../ags-lattice/madx` | H13 straight centre on the RD/75 survey point SS-H13, with the extraction heading. |
| `ags_h10_to_h13` | none | One straight chord from the H10 septum centre to the AtR launch. **Provisional**, pending an extracted-ray model through the fringe fields. |
| `atr_hsr`, `hsr_warm_inj` | `../atr/` | The Global deck (120826) with its own launch surveys: `GLOBAL` to `NINE_END`, then `DOWNSTREAM`. |
| `hsr` | EIC-HSR `hi-8s-2c/p-inj` at `7d94bee` | Rotated about the RHIC centre. It matches the August workbook circulating face to 0.0002 mm and is reversed into beam order. |

The vertical plane of the LTB, Booster, BtA and AGS is provisionally set to
the H10 beam height, 1.711363 m (RHIC/AP/12, eq. 6). AGS grid inches convert
to RHIC coordinates as in AD/RHIC/RD/82, section 4 and Appendix B.

## Interfaces

| Interface | Position | Heading | Status |
|---|---|---|---|
| DTL → HEBT → LTB | 0 | 0 | Exact by construction. |
| LTB end → Booster IJFOIL | 203 mm | 2.60 mrad | The LTB and Booster placements agree. The gap is the equivalent C5 bend of the MAD8 LTB; see below. |
| Booster F6 septum → BtA | 106.5 mm | 0.035 mrad | 62.5 mm outward, 86.3 mm along. The outward part is the extracted-beam offset; see below. |
| BtA → AGS L20 | 80 mm | 6.14 mrad | |
| AGS H10 → H13 survey point | 1129 mm | 7.75 mrad | Chord placeholder. |
| H13 → AtR | 0 | 2.32 mrad | |
| AtR → HSR warm injection | 12.7 mm | 0.08 mrad | `GLOBAL` and `DOWNSTREAM` launches of the Global deck. |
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

### Booster extraction hand-off

The join is made at the upstream face of the F6 septum, which C-A/AP/183
names as the hand-off point between the Booster and BtA models
([C-A/AP/183, p. 5](https://technotes.bnl.gov/PDF?publicationId=31887#page=5)).
The ring is fitted to TN164 and BtA independently to TN221.

At that face BtA sits **62.5 mm outside the ring design orbit at
−0.035 mrad**. That is where the extracted beam should be:

- The four-bump puts the orbit about 17 mm outside at the septum
  (C-A/AP/183, Table 5, x = 0.017 m; Booster TN231 gives 16.6 mm and
  −1.0 mrad).
- The F3 kick adds "about 45 mm for a 5 mrad kick", against 50 mm in the
  Booster Design Manual (C-A/AP/183, pp. 6–7).

The sum is 62–67 mm. The remaining 86.3 mm along the beam includes 57 mm
from the two models placing the septum face differently: 0.2361 m after
QHF6 in the BtA deck (`DRQF6`), 0.2932 m in the ring model (`SPTMF6`).
About 29 mm is unexplained.

The earlier join at F3 (`LEK1`) was 184 mm / 31.97 mrad. Two things in the
installed BtA deck cause it, and neither is survey geometry:

1. **The F3 kicker.** The deck starts in the Booster at F3. It models the
   four kicker modules as rbends of 8 mrad each (`X1DHF3`–`X4DHF3`), so a
   survey follows a 32 mrad bend. The operating kick is about 5 mrad
   (C-A/AP/183). A kick acts on the focused trajectory, which a survey does
   not model. With the module angles at zero, the F3–F6 section of the deck
   matches the ring's bends and lengths. The heading gap goes from 31.965
   to −0.035 mrad.
2. **`DR001`.** It is defined as `S_MW006 - S_PUE001+0.6-0.4331`, with the
   comment "see Nick Tsoupas". That adds 0.1669 m that the TN221 stations
   do not support: the deck's QHF6-to-QV1 spacing is 187.5 mm longer than
   TN164 QHF6 to TN221 QV1. The edit may have been made for an optics
   reason. For the survey it moves the septum face 167 mm along the
   extraction line, and the outward offset from 62.5 to 40.7 mm.

The build therefore starts BtA at the F6 septum entrance, leaving F3–F6 to
the ring model, and uses `DR001 = S_MW006 - S_PUE001` for geometry.
`../bta/madx/bta.madx` and the source deck are unchanged. The TN221 fit is
unaffected: 0.18 mm either way.

| BtA geometry | F3 module angle | Join at | Along | Outward | Heading |
|---|---|---|---|---|---|
| Deck as installed | 8 mrad | `LEK1` | −166.6 mm | 78.4 mm | 31.965 mrad |
| Deck as installed | 8 or 0 mrad | F6 septum | −251.8 mm | 40.7 mm | −0.035 mrad |
| `DR001` at station value (this build) | n/a | F6 septum | −86.3 mm | 62.5 mm | −0.035 mrad |

## Open items

- OPPIS and LEBT: no installed element stations or survey tie to the RFQ.
- RFQ, MEBT and DTL interfaces: nominal lengths and PARMILA stations, not a
  mechanical survey.
- Common elevation of the LTB, Booster, BtA and AGS: provisional.
- Booster → BtA: confirm the F6 septum face station (57 mm model difference) and the origin of the `DR001` +0.1669 m.
- AGS H10 → H13: replace the chord with an extracted-ray model.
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
Apart from BtA, which now starts at the F6 septum, they are identical to the
EICViBE-ThinkingCap `proton-source-to-hsr` study to within 1e-12 m.
