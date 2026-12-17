"""Check the LTB and Booster placements in survey.csv against Booster TN 216.

TN 216 (E. Bleser, 1993), Appendix I, gives the LTB line HI and the Booster
C5 input line AB and output line FG in AGS grid metres, N = a + m*E. Table 2
gives the C5 bending radius and the QV13-to-I and F-to-foil distances.
The check compares quantities that do not depend on the floor frame: the HI
to FG angle, and where the C5 tangent point T and exit point F sit relative
to the QV13 centre on HI. It also compares the end of the converted MAD8 LTB
with the C-A/AP/192 H- trajectory at the foil.

Usage: python tn216_check.py [survey.csv]
"""

import csv
import math
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent

# TN 216 Appendix I lines (AGS grid metres) and Table 2 values.
HI = (361.3799, -14.8757)
AB = (379.4811, -2.64205)
FG = (375.6502, -5.27651)
RHO = 13.86558          # derived bending radius, m
BEND = math.radians(10)
QV13_TO_I = 1.17659     # m
F_TO_FOIL = 0.27260     # m
QV13_EAST = -51.5993 * 0.0254   # TN 203 Table 1, inches -> m
# C-A/AP/192 eq. (25): H- at the foil relative to the C6 centreline.
FOIL_X, FOIL_XP = -29.3e-3, -2.88e-3


def cross(a, b):
    return a[0] * b[1] - a[1] * b[0]


def unit(v):
    return v / np.linalg.norm(v)


def intersect(p1, d1, p2, d2):
    t = np.linalg.solve(np.array([d1, -d2]).T, p2 - p1)
    return p1 + t[0] * d1


def tn216_line(a, m):
    """Point and beam direction of N = a + m E. The beam moves to smaller E."""
    return np.array([0.0, a]), unit(np.array([-1.0, -m]))


def invariants(q13, d_hi, t, f, d_fg):
    return {
        "angle HI to FG (mrad)": math.asin(cross(d_fg, d_hi)) * 1e3,
        "T perpendicular to HI (mm)": cross(d_hi, t - q13) * 1e3,
        "T along HI from QV13 (mm)": np.dot(t - q13, d_hi) * 1e3,
        "F along FG from QV13 (mm)": np.dot(f - q13, d_fg) * 1e3,
        "F perpendicular to FG from QV13 (mm)": cross(d_fg, f - q13) * 1e3,
    }


def reference():
    p_hi, d_hi = tn216_line(*HI)
    p_ab, d_ab = tn216_line(*AB)
    p_fg, d_fg = tn216_line(*FG)
    t = intersect(p_ab, d_ab, p_fg, d_fg)
    f = t + RHO * math.tan(BEND / 2) * d_fg
    q13 = np.array([QV13_EAST, HI[0] + HI[1] * QV13_EAST])
    return invariants(q13, d_hi, t, f, d_fg)


def model(path):
    rows = list(csv.DictReader(open(path)))

    def row(branch, name):
        return next(r for r in rows if r["branch"] == branch and r["element"] == name)

    # (east, north) ordering has the same handedness as the TN 216 (E, N) plot.
    def point(r):
        return np.array([float(r["z_east_m"]), float(r["x_north_m"])])

    def direction(r):
        theta = float(r["theta_rad"])
        return np.array([math.cos(theta), math.sin(theta)])

    qv13 = row("ltb", "QV13")
    d_hi = direction(qv13)
    q13 = point(qv13) - d_hi * float(qv13["length_m"]) / 2
    c5t, c5z = row("booster", "DHC5T"), row("booster", "DHC5Z")
    # Ring entrance B: start of DHC5T, back along the incoming tangent.
    upstream = rows[rows.index(c5t) - 1]
    d_ab, b = direction(upstream), point(upstream)
    f, d_fg = point(c5z), direction(c5z)
    t = intersect(b, d_ab, f, d_fg)
    found = invariants(q13, d_hi, t, f, d_fg)

    foil, ltb_end = row("booster", "IJFOIL"), row("ltb", "IJFOIL")
    centre = np.mean([point(r) for r in rows if r["branch"] == "booster"], axis=0)
    d = direction(foil)
    normal = np.array([-d[1], d[0]])
    inward = normal if np.dot(centre - point(foil), normal) > 0 else -normal
    offset = point(ltb_end) - point(foil)
    along = np.dot(offset, d)
    angle = math.asin(np.dot(direction(ltb_end), inward))
    # Carry the LTB end ray to the ring foil plane.
    at_plane = np.dot(offset, inward) - along * math.tan(angle)
    ltb_entry = point(row("ltb", "DREND"))
    extra = {
        "ring C5 exit to IJFOIL (m)": float(foil["s_m"]) - float(c5z["s_m"]),
        "LTB end along beam from ring IJFOIL (mm)": along * 1e3,
        "LTB end ray at foil plane, toward ring centre (mm)": at_plane * 1e3,
        "LTB end angle toward ring centre (mrad)": angle * 1e3,
        "QV13 to LTB DHC5 entrance (m)": float(np.dot(ltb_entry - q13, d_hi)),
    }
    return found, extra


def main():
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "survey.csv"
    expected = reference()
    found, extra = model(path)
    print(f"{'quantity':40s} {'TN 216':>10s} {'model':>10s} {'diff':>8s}")
    for key, value in expected.items():
        print(f"{key:40s} {value:10.2f} {found[key]:10.2f} {found[key] - value:8.2f}")
    print("\nH- arrival at the foil (C-A/AP/192 eq. 25: -29.3 mm, -2.88 mrad from C6 centreline;"
          f" TN 216: F to foil {F_TO_FOIL} m, QV13 to I {QV13_TO_I} m)")
    for key, value in extra.items():
        print(f"  {key:52s} {value:9.4f}")


if __name__ == "__main__":
    main()
