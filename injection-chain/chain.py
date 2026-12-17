"""Shared pieces of the injector-chain geometry build: ring surveys, survey fits,
EICViBE assembly and checks. build.py is the entry point."""

import argparse
import csv
import io
import json
import math
from pathlib import Path
import re
import shlex
import shutil
import subprocess
import sys
import tarfile
from collections import Counter

import numpy as np

from eicvibe.domain.lattice import LatticeBuilder, SequentialIds
from eicvibe.geometry import floor_geometry

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
sys.path.insert(0, str(HERE))
from survey import Branch, Element, Frame, pals_angles, rot_y, rot_z, w_from_madx

ATR_SURVEYS = REPO / "atr/survey"
HSR_PIN = "7d94beefa97e8cf936448e4a37c0b782d89a37d4"
RHIC_CENTER = np.array([32284.517011, 0.0, 30230.237553])
CONNECTIONS = (
    # C-A/AP/183: the upstream end of the F6 septum is the Booster/BtA hand-off point.
    ("booster", "SPTMF6", "bta", "start"),
    ("bta", "end", "ags", "BTA_L20_PROJECTED"),
    ("ags", "H10USF_SURVEY", "ags_h10_to_h13", "start"),
    ("ags_h10_to_h13", "end", "atr_hsr", "start"),
    ("atr_hsr", "end", "hsr_warm_inj", "start"),
    ("hsr_warm_inj", "end", "hsr", "SEPTUM_IND"),
)
SURVEY = '''
set, format="10d","24.16e","-40s";
select,flag=survey,clear;
select,flag=survey,column=name,keyword,s,l,angle,x,y,z,theta,phi,psi;
'''
# AGS-grid north and east in inches. Booster TN 121, Table VI.
BOOSTER_QUADS = {
    "QVF3": (16041.668, 2261.027), "QHF4": (15891.886, 2355.005),
    "QVF5": (15732.308, 2373.003), "QHF6": (15569.701, 2403.820),
    "QVF7": (15426.900, 2417.920), "QHF8": (15240.699, 2403.235),
    "QVC3": (14877.052, 36.730), "QVD3": (16131.355, 88.511),
    "QVE3": (16713.663, 1200.659),
}
# Installed BtA centers, Booster TN 221, Table 1.
BTA_QUADS = {
    "QV1": (15518.641, 2436.8441), "QH2A": (15449.1082, 2458.386),
    "QH2B": (15422.6358, 2466.0487), "QV3": (15371.794, 2480.7655),
    "QH4": (15299.9406, 2501.5644), "QV5": (15152.6977, 2523.4486),
    "QH6": (14978.6209, 2503.5128), "QV7": (14906.5205, 2483.5868),
    "QH8": (14564.9922, 2389.2008), "QV9": (14429.8063, 2350.2192),
    "QH10": (14317.2874, 2317.0444), "QV11": (14067.3826, 2243.363),
    "QH12": (13893.6531, 2192.141), "QV13": (13690.9478, 2132.3759),
    "QH14": (13608.4544, 2108.0537), "QV15": (13458.813, 2078.3562),
}

KINDS = {
    "drift": "Drift", "bend": "Bend", "quadrupole": "Quadrupole", "sextupole": "Sextupole",
    "octupole": "Octupole", "solenoid": "Solenoid", "kicker": "Kicker", "monitor": "Instrument",
    "marker": "Marker", "cavity": "RFCavity", "cell": "RFCavity", "trwave": "RFCavity",
}


def bend_motion(length, angle, tilt):
    rho = length / angle
    tz = rot_z(tilt)
    disp = tz @ np.array([rho * (math.cos(angle) - 1.0), 0.0, rho * math.sin(angle)])
    return disp, tz @ rot_y(-angle) @ rot_z(-tilt)


def mapped_kind(e):
    k = KINDS.get(e.kind.lower()) or ("Drift" if e.length else "Marker")
    if k == "Bend":
        k = "Drift" if e.length else "Marker"
    if e.length == 0.0 and k in ("Drift", "RFCavity", "Solenoid"):
        k = "Marker"
    return k


def read_survey(path, name):
    rows = []
    with path.open() as source:
        for line in source:
            if line.startswith("*"):
                keys = line.split()[1:]
            elif line.lstrip().startswith('"'):
                row = dict(zip(keys, shlex.split(line)))
                rows.append(row)
    def frame(row):
        position = np.array([float(row[k]) for k in ("X", "Y", "Z")])
        angles = [float(row[k]) for k in ("THETA", "PHI", "PSI")]
        return Frame(position, w_from_madx(*angles))

    branch = Branch(name, frame(rows[0]), float(rows[0]["S"]))
    entrance = branch.begin
    for row in rows[1:]:
        end = frame(row)
        kind = row["KEYWORD"].lower()
        if kind in ("rbend", "sbend"):
            kind = "bend"
        elif kind.endswith("monitor"):
            kind = "monitor"
        elif kind in ("hkicker", "vkicker", "tkicker"):
            kind = "kicker"
        branch.elements.append(Element(row["NAME"], kind, float(row["S"]),
                                       float(row["L"]), float(row["ANGLE"]), end, entrance))
        entrance = end
    return branch


def archive(repo, commit, dest, *paths):
    data = subprocess.check_output(["git", "-C", str(repo), "archive", commit, *paths])
    with tarfile.open(fileobj=io.BytesIO(data)) as files:
        files.extractall(dest, filter="data")


def madx(binary, directory, deck, expected):
    proc = subprocess.run([binary], cwd=directory, input=deck, text=True,
                          stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    if (proc.returncode or "finished normally" not in proc.stdout
            or "++++++ error" in proc.stdout.lower() or not expected.is_file()):
        raise RuntimeError(proc.stdout[-4200:])


def native_surveys(args, work, hsr_mode="au-inj"):
    # The Booster and AGS ring decks come from this repository's working tree.
    for dirname in ("booster/madx", "ags-lattice/madx"):
        shutil.copytree(REPO / dirname, work / dirname)
    hsr = work / "hsr"
    hsr.mkdir()
    archive(args.hsr, HSR_PIN, hsr)
    for dirname, name, line in (("booster/madx", "booster", "booster"),
                                 ("ags-lattice/madx", "ags", "ring")):
        cwd = work / dirname
        path = cwd / f"{name}.tfs"
        madx(args.madx, cwd, f'call,file="{name}.madx"; use,period={line};'
             + SURVEY + f'survey,file="{path.name}"; stop;', path)
    source = args.bta.read_text().split("NBA15MAD:", 1)[0]
    source = re.sub(r'^call[^\n]*L20_A15.madx[^\n]*\n', '', source, flags=re.M | re.I)
    source = re.sub(r'\bkicker\s*=', 'kick=', source, flags=re.I)
    source = re.sub(r'(?ms)^\s*(M1old|M2|M3): MATRIX, L=([\d.]+),.*?^\s*TM=0;',
                    r'\n\1: matrix, l=\2;\n', source)
    source = source.replace("mass=E0; charge=1 energy = EK+E0;",
                            "mass=E0/1000, charge=1, energy=(EK+E0)/1000;")
    source = source.replace("QV7,           ;", "QV7,")
    # Survey geometry only: DR001 at its station spacing. The installed deck adds
    # +0.6-0.4331 m ("see Nick Tsoupas") with no survey basis; with it the F6 septum
    # face lands 167 mm off along the extraction line. See ../bta/README.md.
    station = "S_MW006 - S_PUE001+0.6-0.4331"
    if source.count(station) != 1:
        raise ValueError("BtA DR001 definition changed; review the survey edit")
    source = source.replace(station, "S_MW006 - S_PUE001")
    bta_path = work / "bta.tfs"
    madx(args.madx, work, source + """
BTA_L20: LINE=(NEW_BTA,M1,L20SPTM1,DHL20T,L20SPTM2);
use, period=BTA_L20;
""" + SURVEY + 'survey,file="bta.tfs"; stop;', bta_path)
    hsr_path = hsr / "hsr-survey.tfs"
    hsr_directory = f"hi-8s-2c/{hsr_mode}"
    source = (hsr / hsr_directory / "hsr.madx").read_text().split("option, -twiss_print;", 1)[0]
    source = re.sub(r"^chdir.*\n", "", source, flags=re.M)
    source = re.sub(r"(call, file=')((?!hsr\.madx)[^']+)", rf"\1{hsr_directory}/\2", source)
    source = source.replace("s,l,angle,x,z,theta", "s,l,angle,x,y,z,theta,phi,psi")
    madx(args.madx, hsr, source.replace("beam, energy=ep, charge=", "beam, charge=")
         + "\nstop;\n", hsr_path)
    return (read_survey(work / "booster/madx/booster.tfs", "booster"),
            read_survey(bta_path, "bta"),
            read_survey(work / "ags-lattice/madx/ags.tfs", "ags"),
            read_survey(hsr_path, "hsr"))


def ags_inches(north, east, height=0):
    # AD/RHIC/RD/82, section 4 and Appendix B.
    return (rot_y(1.782805e-5) @ np.array([north * 0.0254, 0, east * 0.0254])
            + np.array([30830.5001807, height, 29998.8628294]))


def by_name(branch, name):
    found, = [el for el in branch.elements if el.name == name]
    return found


def transform(branch, rotation, translation):
    def convert(frame):
        return Frame(rotation @ frame.r + translation, rotation @ frame.w)
    branch.begin = convert(branch.begin)
    for e in branch.elements:
        e.entrance, e.exit = convert(e.entrance), convert(e.exit)


def trim(branch, first=0, last=None, rebase=True):
    elements = branch.elements[first:last]
    branch.begin = elements[0].entrance
    branch.elements = elements
    if rebase:
        s0 = elements[0].s - elements[0].length
        for e in elements:
            e.s -= s0
        branch.s0 = 0.0


def cut_at_exit(branch, name):
    return branch.elements.index(by_name(branch, name)) + 1


def marker_in_straight(branch, drift_i, distance, name):
    el = branch.elements[drift_i]
    if el.kind != "drift" or not 0 <= distance <= el.length:
        raise ValueError(f"{name} is outside {el.name}")
    start_s = el.s - el.length
    frame = Frame(el.entrance.r + distance * el.entrance.w[:, 2], el.entrance.w)
    branch.elements[drift_i:drift_i+1] = [
        Element(el.name, "drift", start_s + distance, distance, 0, frame, el.entrance),
        Element(name, "marker", start_s + distance, 0, 0, frame, frame),
        Element(el.name, "drift", el.s, el.length - distance, 0, el.exit, frame),
    ]
    return frame


def fit_quads(branch, points, height, excluded=()):
    names = list(points)
    measured = np.array([ags_inches(*points[n], height) for n in names])
    entries = [by_name(branch, n) for n in names]
    model = np.array([e.exit.r - 0.5 * e.length * e.exit.w[:, 2] for e in entries])
    include = np.array([n not in excluded for n in names])
    mp, sp = model[include].mean(axis=0), measured[include].mean(axis=0)
    a, b = model[include] - mp, measured[include] - sp
    yaw = math.atan2(np.sum(a[:, 2]*b[:, 0] - a[:, 0]*b[:, 2]), np.sum(a*b))
    rotation = rot_y(yaw)
    translation = sp - rotation @ mp
    offsets = np.linalg.norm(model @ rotation.T + translation - measured, axis=1)
    print(branch.name, "quadrupole horizontal residuals (mm)",
          {n: round(float(d)*1000, 2) for n, d in zip(names, offsets)})
    transform(branch, rotation, translation)


def reversed_branch(branch):
    # A local half-turn reverses both tangent and horizontal axis.
    flip = rot_y(math.pi)
    total_s = branch.elements[-1].s
    elements = [
        Element(e.name, e.kind, total_s - (e.s - e.length), e.length, -e.angle,
                Frame(e.entrance.r, e.entrance.w @ flip), Frame(e.exit.r, e.exit.w @ flip))
        for e in reversed(branch.elements)
    ]
    return Branch(branch.name, elements[0].entrance, 0, elements)


def projected_l20(ags, target):
    i = cut_at_exit(ags, "MM_L20BD")
    for j in (i, i + 1):
        el = ags.elements[j]
        distance = float((target.r - el.entrance.r) @ el.entrance.w[:, 2])
        if 0 <= distance <= el.length:
            return marker_in_straight(ags, j, distance, "BTA_L20_PROJECTED")
    raise ValueError("BTA terminus projects outside the modeled L20 straight")


def layout(args, work, hsr_mode="au-inj", booster_quads=BOOSTER_QUADS):
    booster, bta, ags, hsr = native_surveys(args, work, hsr_mode)
    global_line = read_survey(ATR_SURVEYS / "survey-GlobalGLOBAL.tfs",
                              "atr_hsr")
    downstream = read_survey(ATR_SURVEYS / "survey-DownstreamDOWNSTREAM.tfs",
                             "hsr_warm_inj")
    trim(global_line, last=cut_at_exit(global_line, "NINE_END"))
    # Vertical placement of the legacy upstream rings and BtA is a layout assumption.
    height = 1.711363  # RHIC/AP/12 Eq. 6, H10 septum-center beam elevation.
    fit_quads(booster, booster_quads, height)
    fit_quads(bta, BTA_QUADS, height, excluded=("QH4", "QV5"))
    # Start BtA at the F6 septum entrance. The deck's F3-F6 Booster section is left
    # to the ring model; its F3 kicker modules are 8 mrad rbends that a survey
    # would follow as a 32 mrad bend (the operating kick is about 5 mrad).
    trim(bta, first=bta.elements.index(by_name(bta, "DHF6A1")), last=cut_at_exit(bta, "L20SPTM2"))

    # H13 straight center in the AGS ring, half way to the next main magnet.
    h13 = by_name(ags, "MM_H13CF")
    next_main = by_name(ags, "MM_H14CF")
    half = (next_main.s - next_main.length - h13.s) / 2
    theta = 2.099848558 + 0.0695422  # outward extraction is to the right at H13
    survey_h13 = ags_inches(14858.65784, 11114.63997, height)  # RD/75, SS-H13
    rotation = rot_y(theta) @ h13.exit.w.T
    transform(ags, rotation, survey_h13 - rotation @ (h13.exit.r + half*h13.exit.w[:, 2]))
    projected_l20(ags, bta.end)
    a06_index = cut_at_exit(ags, "MM_A06AF")
    marker_in_straight(ags, a06_index, ags.elements[a06_index].length / 2, "AGS_A06")
    h10_index = cut_at_exit(ags, "MM_H10BF")
    marker_in_straight(ags, h10_index, 0.40883922, "H10USF_SURVEY")

    # The H10 center and H13 launch are documented survey points. The chord
    # displays their connection pending an extracted-ray geometry through the fringes.
    start = np.array([31199.604935, height, 30286.568504])
    delta = global_line.begin.r - start
    heading = math.atan2(delta[0], delta[2])
    pitch = math.atan2(delta[1], np.linalg.norm(delta[[0, 2]]))
    axes = w_from_madx(heading, pitch, 0)
    chord_start, chord_end = Frame(start, axes), Frame(global_line.begin.r, axes)
    chord = Branch("ags_h10_to_h13", chord_start, 0, [
        Element("H10_H13_SURVEY_CHORD", "drift", np.linalg.norm(delta),
                np.linalg.norm(delta), 0, chord_end, chord_start),
    ])

    # Workbook recirculating end is the upstream face of SEPTUM_IND in
    # the native negative-charge MAD-X sequence. Geometry is in beam order.
    transform(hsr, rot_y(math.radians(-1.999898)), RHIC_CENTER)
    native_inj = by_name(hsr, "OSEPFL3").exit
    workbook = np.array([31917.494118395254, 0.0, 30697.712971182616])
    difference = np.linalg.norm(native_inj.r - workbook)
    print(f"HSR recirculating face vs workbook: {difference*1000:.6f} mm")
    if difference > 0.00001:
        raise ValueError("HSR recirculating port does not match the engineering workbook")
    hsr = reversed_branch(hsr)
    # In the reversed ring, SEPTUM_IND exit is native SEPTUM_IND entrance.
    return [booster, bta, ags, chord, global_line, downstream, hsr]


def patch_values(a, b):
    offset, rotation = a.relative(b)
    yaw, pitch, roll = pals_angles(rotation)
    return dict(zip(("x_offset", "y_offset", "z_offset", "x_rot", "y_rot", "z_rot"),
                    [*map(float, offset), pitch, yaw, roll]))


def add_survey_element(builder, part, occ, el):
    kind, groups = mapped_kind(el), {}
    length = float(el.length)
    offset, rotation = el.entrance.relative(el.exit)
    if el.kind in ("translation", "xrotation", "yrotation", "srotation"):
        kind, length = "Patch", 0.0
        groups = {"PatchP": patch_values(el.entrance, el.exit)}
    elif el.angle and length:
        sine = math.sin(el.angle)
        tilt = math.atan2(-rotation[1, 2] / sine, -rotation[0, 2] / sine)
        disp, turn = bend_motion(length, el.angle, tilt)
        if np.linalg.norm(disp - offset) > 0.0001 or np.linalg.norm(turn - rotation) > 1e-6:
            raise ValueError(f"{part}/{occ} bend inconsistent with survey")
        kind = "Bend"
        groups = {"BendP": {"angle_ref": float(el.angle), "tilt_ref": tilt}}
    definition = f"{part}.{occ}"
    builder.define(definition, kind, length=length, **groups)
    builder.append(part, definition, name=occ)


def builds(branches, root="booster", connections=CONNECTIONS,
           name="booster_to_hsr_survey_study"):
    builder = LatticeBuilder(name, ids=SequentialIds())
    by_branch = {br.name: br for br in branches}
    names = {}
    for br in branches:
        kind = "periodic" if br.name in ("booster", "ags", "hsr") else "linac"
        builder.add_branch(br.name, kind)
        yaw, pitch, roll = pals_angles(br.begin.w)
        definition = br.name + ".begin"
        if br.name == root:
            builder.define(definition, "BeginningEle",
                           FloorP=dict(zip(("x", "y", "z", "theta", "phi", "psi"),
                                           [*map(float, br.begin.r), yaw, pitch, roll])))
        else:
            builder.define(definition, "BeginningEle")
        builder.append(br.name, definition, name="begin")
        counts = Counter()
        for index, el in enumerate(br.elements):
            base = re.sub(r"[^a-zA-Z0-9_.-]", "_", el.name.lower()).strip("._") or "element"
            counts[base] += 1
            occ = base if counts[base] == 1 else f"{base}.{counts[base]}"
            names[br.name, index] = occ
            add_survey_element(builder, br.name, occ, el)

    joins = []
    for parent, exit_name, child, port in connections:
        source, target = by_branch[parent], by_branch[child]
        if exit_name == "end":
            a, after = source.end, None
        else:
            elem = by_name(source, exit_name)
            a, after = elem.exit, names[parent, source.elements.index(elem)]
        if port == "start":
            b, landing = target.begin, None
        else:
            elem = by_name(target, port)
            b, landing = elem.exit, names[child, target.elements.index(elem)]
        fix = patch_values(a, b)
        join_name = f"{parent}_to_{child}"
        key = "placement_" + join_name
        builder.define(key, "Patch", PatchP=fix)
        if landing:
            builder.append(parent, key, name=key)
            after = key
        else:
            builder.insert(child, key, name=key, after="begin")
        builder.add_fork(parent, child, after=after, to=landing,
                         to_side="exit" if landing else "entrance", name=join_name)
        joins.append({"from": parent, "from_place": exit_name, "to": child, "to_place": port,
                      "position_gap_m": float(np.linalg.norm(a.r-b.r)),
                      "heading_gap_rad": math.atan2(np.linalg.norm(np.cross(a.w[:,2], b.w[:,2])),
                                                    float(a.w[:,2] @ b.w[:,2])),
                      "from_xyz": a.r.tolist(), "to_xyz": b.r.tolist(), "placement": fix})
    return builder.build(), names, joins


def check(lattice, branches, names):
    geo = floor_geometry(lattice)
    result = {}
    for branch in branches:
        line = lattice.layout(branch.name)
        by_id = {frame.occurrence: frame.exit for frame in geo.branches[line.id].frames}
        faces = {row.name: by_id[row.id] for row in line.placements}
        gaps = []
        directions = []
        for i, element in enumerate(branch.elements):
            face = faces[names[branch.name, i]]
            gaps.append(np.linalg.norm(np.array(face.r) - element.exit.r))
            directions.append(np.linalg.norm(np.array(face.w)[:, 2] - element.exit.w[:, 2]))
        result[branch.name] = (float(max(gaps)), float(max(directions)))
    if max(r[0] for r in result.values()) > 0.00025 or max(r[1] for r in result.values()) > 1e-6:
        raise ValueError(f"Survey reproduction exceeds 0.25 mm or 1 µrad: {result}")
    return result


def write_reports(destination, branches, joins):
    (destination / "joins.json").write_text(json.dumps(joins, indent=2) + "\n")
    with (destination / "survey.csv").open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["branch", "element", "kind", "s_m", "length_m", "angle_rad", "x_north_m",
                    "y_up_m", "z_east_m", "theta_rad", "phi_rad", "psi_rad"])
        for br in branches:
            yaw, pitch, roll = pals_angles(br.begin.w)
            w.writerow([br.name, "start", "marker", br.s0, 0, 0, *br.begin.r, yaw, -pitch, roll])
            for el in br.elements:
                yaw, pitch, roll = pals_angles(el.exit.w)
                w.writerow([br.name, el.name, el.kind, el.s, el.length, el.angle,
                            *el.exit.r, yaw, -pitch, roll])

