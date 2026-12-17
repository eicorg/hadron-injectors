"""Read an EIN full-survey CSV (sv_ein_full_*.csv) into branches of frames.

The survey (May 2026 lattice release) puts every branch in one frame with the
cathode at the origin. Columns: name, element_type, s, length, angle, X, Y, Z,
theta, phi, psi. Each branch is bracketed by `_begin_<branch>` and
`_end_<branch>` markers. Each row's (X, Y, Z, theta, phi, psi) is the frame at
the element's EXIT (checked: 2109 of 2120 straight elements reproduce the next
position to 1e-6 m; 11 gun-line rows are off by 1 mm, rounded lengths).

Orientation follows MAD-X and Bmad (Bmad manual eq. 16.2):
    W = R_y(theta) R_{-x}(phi) R_z(psi),
whose columns are the local x, y, z axes in global coordinates; positive phi
points the beam up. EICViBE's FloorP uses R_x(phi) instead (positive phi
down), so compare positions and axes, never raw phi.
"""

from __future__ import annotations

import csv
import math
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np


def rot_x(a: float) -> np.ndarray:
    c, s = math.cos(a), math.sin(a)
    return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])


def rot_y(a: float) -> np.ndarray:
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])


def rot_z(a: float) -> np.ndarray:
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])


def w_from_madx(theta: float, phi: float, psi: float) -> np.ndarray:
    """MAD-X/Bmad orientation matrix: R_y(theta) R_x(-phi) R_z(psi)."""
    return rot_y(theta) @ rot_x(-phi) @ rot_z(psi)


def pals_angles(w: np.ndarray) -> tuple[float, float, float]:
    """(y_rot, x_rot, z_rot) with w = R_y(y_rot) R_x(x_rot) R_z(z_rot), right-handed
    (EICViBE PatchP and FloorP convention)."""
    x_rot = math.asin(max(-1.0, min(1.0, -w[1, 2])))
    y_rot = math.atan2(w[0, 2], w[2, 2])
    z_rot = math.atan2(w[1, 0], w[1, 1])
    return y_rot, x_rot, z_rot


@dataclass
class Frame:
    r: np.ndarray
    w: np.ndarray

    def relative(self, other: "Frame") -> tuple[np.ndarray, np.ndarray]:
        """`other` in this frame's local axes: (offset, rotation)."""
        return self.w.T @ (other.r - self.r), self.w.T @ other.w


@dataclass
class Element:
    name: str
    kind: str
    s: float  # at exit
    length: float
    angle: float
    exit: Frame
    entrance: Frame | None = None


@dataclass
class Branch:
    name: str
    begin: Frame
    s0: float
    elements: list[Element] = field(default_factory=list)

    @property
    def end(self) -> Frame:
        return self.elements[-1].exit if self.elements else self.begin

    def boundaries(self):
        """(place, s, frame) at every element boundary: 'start', then after each element."""
        yield ("start", self.s0, self.begin)
        for e in self.elements:
            yield (e.name, e.s, e.exit)


def read_survey(path: str | Path) -> dict[str, Branch]:
    branches: dict[str, Branch] = {}
    current: Branch | None = None
    with open(path, newline="") as f:
        for row in csv.DictReader(f):
            name = row["name"]
            frame = Frame(
                np.array([float(row["X"]), float(row["Y"]), float(row["Z"])]),
                w_from_madx(float(row["theta"]), float(row["phi"]), float(row["psi"])),
            )
            if name.startswith("_begin_"):
                current = Branch(name[len("_begin_"):], frame, float(row["s"]))
                branches[current.name] = current
                continue
            if name.startswith("_end_"):
                current = None
                continue
            if current is None:
                raise ValueError(f"row {name} outside any _begin_/_end_ pair")
            num = lambda key: float(row[key]) if row[key].strip() else 0.0  # noqa: E731
            prev = current.elements[-1].exit if current.elements else current.begin
            current.elements.append(
                Element(name, row["element_type"], num("s"), num("length"), num("angle"), frame, prev)
            )
    return branches
