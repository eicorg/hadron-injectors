"""Build the polarized-proton injector chain, RFQ to HSR, as one EICViBE geometry machine."""

import argparse
import hashlib
import math
import re
from pathlib import Path
import subprocess
import sys
import tempfile

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import chain as downstream

from survey import Branch, Element, Frame
from eicvibe.store import load_lattice, update_names, write_machine

# Booster TN 203, Table 1. AGS-grid north and east in inches.
LTB_QUADS = {
    "QH1": (14417.9046, -502.3375), "QV2": (14390.5502, -459.0797),
    "QH3": (14363.1959, -415.8219), "QV4": (14335.8415, -372.5642),
    "QH5": (14308.4872, -329.3064), "QH6": (14287.6778, -160.0923),
    "QH7": (14349.1096, -101.8738), "QH8": (14629.8139, -27.0414),
    "QV9": (14680.8796, -30.4742), "QH10": (14771.2267, -36.5477),
    "QV11": (14822.2925, -39.9805), "QH12": (14912.6386, -46.0539),
    "QV13": (14995.1304, -51.5993),
}
# Booster TN 164, Table 1, AGS grid in inches. Midpoints of the US/DS
# magnetic-axis fiducials with the same installed half-cell designation.
BOOSTER_FACES = {
    "QVC3": ((14727.3779, 125.7117), (14742.2055, 116.8966)),
    "QHC4": ((14869.8534, 41.0097), (14884.2512, 32.4502)),
    "QVC5": ((15018.7677, -29.7374), (15034.9008, -35.8437)),
    "QHC6": ((15178.1841, -73.6860), (15194.6411, -76.8049)),
    "QVD3": ((15979.4576, 3.3798), (15994.5054, 11.8134)),
    "QVF3": ((16191.3426, 2172.0455), (16176.5150, 2180.8605)),
    "QHF4": ((16048.8670, 2256.7475), (16034.4692, 2265.3070)),
    "QVF5": ((15899.9528, 2327.4946), (15883.8197, 2333.6009)),
    "QHF6": ((15740.5363, 2371.4431), (15724.0793, 2374.5621)),
    "QVF7": ((15578.1746, 2402.2143), (15561.2263, 2405.4265)),
    "QHF8": ((15413.5484, 2417.8129), (15396.7998, 2418.0268)),
}
# AGS/AD/TN 338, Table 1. PARMILA cavity length and cumulative exit s in metres.
DTL_TANKS = [
    (7.446, 7.667), (19.018, 27.285), (16.527, 44.562), (16.684, 62.246),
    (15.586, 78.832), (15.547, 95.379), (15.831, 112.210), (15.879, 129.089),
    (15.736, 144.825),
]
RFQ_VANE_LENGTH = 1.6189
MEBT_LENGTH = 0.7


def convert_ltb(source):
    """Translate the statements used in the archived MAD8 HLTB source."""
    source = "\n".join(line.partition("!")[0].strip() for line in source.splitlines())
    source = re.sub(r"&\s*\n\s*", " ", source)
    kinds = {
        "QUAD": "quadrupole", "SBEND": "sbend", "DRIFT": "drift",
        "HKICK": "hkicker", "VKICK": "vkicker", "MONITOR": "monitor", "MARKER": "marker",
    }
    declarations = []
    for line in source.splitlines():
        if not line or re.match(r"^(TITLE|DUMP|RETURN)\b", line, re.I):
            continue
        if re.search(r":\s*LINE\s*=", line, re.I):
            declarations.append(line)
            continue
        if match := re.fullmatch(r"PARAMETER,\s*(\w+)\s*=\s*(.+)", line, re.I):
            name, value = match.groups()
            declarations.append(f"{name} := {value}")
            continue
        if match := re.fullmatch(r"([\w.]+)\s*[:,]?\s*(PARAMETER|CONSTANT)\s*=\s*(.+)", line, re.I):
            name, kind, value = match.groups()
            operator = "=" if kind.upper() == "CONSTANT" else ":="
            declarations.append(f"{name} {operator} {value}")
            continue
        match = re.fullmatch(r"(\w+)\s*,\s*(\w+)\s*(,.*)?", line)
        if not match:
            raise ValueError(f"Unrecognized MAD8 statement: {line}")
        first, second, attributes = match.groups()
        kind, name = (first, second) if first.upper() in kinds else (second, first)
        # MAD8 source sets DH0=0. MAD-X has no DH0 attribute.
        attributes = re.sub(r",\s*dh0\s*=\s*Fzzzz\s*$", "", attributes or "", flags=re.I)
        declarations.append(f"{name}: {kinds[kind.upper()]}{attributes}")
    return ";\n".join(declarations) + ";\n"


def hebt_ltb(args, work, height):
    deck = "! Converted from the archived MAD8 HLTB source.\n" + convert_ltb(args.ltb.read_text())
    # H− reference mass in GeV/c². Keep historical rigidity calibration in ltb.dat.
    deck += """
hmass = 0.939294341;
beam, mass=hmass, charge=-1, energy=hmass+ekin/1000;
use, period=HLTB;
""" + downstream.SURVEY + """
survey, file="hebt-ltb-survey.tfs";
select, flag=twiss, clear;
select, flag=twiss, column=name,keyword,s,betx,alfx,bety,alfy,dx,dpx,dy,dpy;
twiss, file="hebt-ltb-twiss.tfs", betx=2.1692, alfx=0.61323,
       bety=2.2104, alfy=-0.97444, dx=0, dpx=0;
stop;
"""
    (work / "hebt-ltb.madx").write_text(deck)
    (downstream.REPO / "ltb/madx/hebt-ltb.madx").write_text(deck)
    optics = work / "hebt-ltb-twiss.tfs"
    downstream.madx(args.madx, work, deck, optics)
    hltb = downstream.read_survey(work / "hebt-ltb-survey.tfs", "hebt_ltb")
    downstream.fit_quads(hltb, LTB_QUADS, height)
    start = downstream.cut_at_exit(hltb, "TANK9") - 1
    boundary = hltb.elements.index(downstream.by_name(hltb, "DH1T"))
    end = downstream.cut_at_exit(hltb, "IJFOIL")
    hebt = Branch("hebt", hltb.begin, hltb.s0, hltb.elements[start:boundary])
    ltb = Branch("ltb", hltb.begin, hltb.s0, hltb.elements[boundary:end])
    downstream.trim(hebt)
    downstream.trim(ltb)
    return hebt, ltb


def linac(hebt):
    # The RFQ represents the vane span. The MEBT has a published nominal length.
    # Extrapolate both on the DTL axis pending a mechanical survey of the interfaces.
    prefix = RFQ_VANE_LENGTH + MEBT_LENGTH
    total = prefix + DTL_TANKS[-1][1]
    end = hebt.begin
    begin = Frame(end.r - total * end.w[:, 2], end.w)
    line = Branch("rfq_mebt_dtl", begin, 0)
    entrance = begin
    s = 0.0

    def add(name, kind, next_s):
        nonlocal entrance, s
        if next_s <= s:
            raise ValueError(f"{name} starts before the previous element ends")
        exit_face = Frame(end.r + (next_s - total) * end.w[:, 2], end.w)
        line.elements.append(Element(name, kind, next_s, next_s - s, 0, exit_face, entrance))
        entrance, s = exit_face, next_s

    add("RFQ_VANE_SPAN", "cavity", RFQ_VANE_LENGTH)
    add("MEBT_NOMINAL_SPAN", "drift", prefix)
    for tank, (length, exit_s) in enumerate(DTL_TANKS, 1):
        entrance_s = prefix + exit_s - length
        if not math.isclose(entrance_s, s, rel_tol=0, abs_tol=1e-10):
            add(f"DTL_DRIFT_BEFORE_TANK{tank}", "drift", entrance_s)
        add(f"DTL_TANK{tank}", "cavity", prefix + exit_s)
    return line


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("hsr", type=Path, help="Git checkout of jsberg-bnl/EIC-HSR")
    parser.add_argument("--madx", default="madx")
    parser.add_argument("--bta", type=Path, default=downstream.REPO / "bta/source/BtA.madx")
    parser.add_argument("--ltb", type=Path, default=downstream.REPO / "ltb/source/ltb.dat")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(prefix="proton-hsr-build-") as tmp:
        work = Path(tmp)
        centers = {name: np.mean(faces, axis=0) for name, faces in BOOSTER_FACES.items()}
        rings_and_transfers = downstream.layout(args, work, hsr_mode="p-inj", booster_quads=centers)
        booster = rings_and_transfers[0]
        foil = downstream.by_name(booster, "IJFOIL")
        hebt, ltb = hebt_ltb(args, work, foil.exit.r[1])
        root = linac(hebt)
        branches = [root, hebt, ltb, *rings_and_transfers]
        connections = (
            (root.name, "end", "hebt", "start"),
            ("hebt", "end", "ltb", "start"),
            ("ltb", "end", "booster", "IJFOIL"),
            *downstream.CONNECTIONS,
        )
        lattice, names, joins = downstream.builds(
            branches, root=root.name, connections=connections, name="proton_injector_to_hsr"
        )
        worst = downstream.check(lattice, branches, names)
        destination = HERE / "machine"
        write_machine(destination, lattice, source={
            "type": "geometry study", "script": "build.py",
            "ltb_sha256": hashlib.sha256(args.ltb.read_bytes()).hexdigest(),
            "bta_sha256": hashlib.sha256(args.bta.read_bytes()).hexdigest(),
            "injectors_git": subprocess.run(
                ["git", "-C", str(downstream.REPO), "rev-parse", "HEAD"],
                capture_output=True, text=True).stdout.strip() or "unknown",
            "hsr_git": downstream.HSR_PIN, "hsr_path": "hi-8s-2c/p-inj",
        })
        update_names(destination)
        reloaded = load_lattice(destination)
        downstream.check(reloaded, branches, names)
        if len(reloaded.forks) != len(joins):
            raise ValueError("Written machine did not reproduce all joins")
        for file in ("hebt-ltb-survey.tfs", "hebt-ltb-twiss.tfs"):
            (HERE / file).write_bytes((work / file).read_bytes())
    downstream.write_reports(HERE, branches, joins)
    print("Floor comparison (mm, µrad):", {k: (r*1000, a*1e6) for k, (r, a) in worst.items()})
    for j in joins:
        print(f"{j['from']}:{j['from_place']} -> {j['to']}:{j['to_place']} "
              f"{j['position_gap_m']*1000:.3f} mm, {j['heading_gap_rad']*1000:.3f} mrad")


if __name__ == "__main__":
    main()
