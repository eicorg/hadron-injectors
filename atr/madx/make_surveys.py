"""Regenerate the geometry-only AtR survey tables from the source decks.

Each deck is run unchanged up to the SURVEY command it already contains for the
line in question; that command's launch frame (THETA0, PHI0, PSI0, X0, Y0, Z0)
is kept, and it is rerun with every survey column written to a TFS file.
PLOT commands are dropped. Strengths (and any matching the deck performs) do
not affect the survey; only lengths, bend angles and tilts do.

Usage: python make_surveys.py [--madx MADX] [--out DIR] [--check]
  --out    where to write the tables (default: ../survey)
  --check  compare with the tables in ../survey instead of replacing them
Standard library only.
"""

import argparse
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "source"
SURVEYS = HERE.parent / "survey"
GLOBAL = "HSR-Injection-Global-120826.madx"
DOWNSTREAM = "HSR-Injection-Downstream-100826.madx"
# (output table, deck, sequence, text identifying the deck's own SURVEY command)
TABLES = (
    ("survey-GlobalGLOBAL.tfs", GLOBAL, "GLOBAL", 'FILE="global-survey.csv"'),
    ("survey-GlobalDOWNSTREAM.tfs", GLOBAL, "DOWNSTREAM", 'FILE = "downstream-survey.csv"'),
    ("survey-DownstreamDOWNSTREAM.tfs", DOWNSTREAM, "DOWNSTREAM", 'FILE="downstream-100826-survey.csv"'),
)
LAUNCH = re.compile(r"\b(THETA0|PHI0|PSI0|X0|Y0|Z0)\s*=\s*([^,;]+)", re.I)


def deck_until_survey(text, sequence, marker):
    """Deck text before its own SURVEY command, and that command's launch."""
    found = [m for m in re.finditer(r"(?im)^\s*SURVEY\s*,[^;]*;", text) if marker in m.group(0)]
    if len(found) != 1 or not re.search(rf"SEQUENCE\s*=\s*{sequence}\b", found[0].group(0), re.I):
        raise ValueError(f"expected one SURVEY of {sequence} with {marker}")
    launch = ", ".join(f"{k.upper()}={v.strip()}" for k, v in LAUNCH.findall(found[0].group(0)))
    head = text[:found[0].start()]
    head = re.sub(r"(?im)^\s*PLOT\s*,[^;]*;", "", head)
    return head, launch


def run(madx, deck, sequence, table, work):
    text = (SOURCE / deck).read_text()
    marker = dict((t[0], t[3]) for t in TABLES)[table]
    head, launch = deck_until_survey(text, sequence, marker)
    script = head + f"""
USE, SEQUENCE = {sequence};
SELECT, FLAG = SURVEY, CLEAR;
SURVEY, SEQUENCE = {sequence}, {launch}, FILE = "{table}";
STOP;
"""
    proc = subprocess.run([madx], cwd=work, input=script, universal_newlines=True,
                          stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    out = work / table
    if proc.returncode or "finished normally" not in proc.stdout or not out.is_file():
        raise RuntimeError(f"MAD-X failed for {table}:\n{proc.stdout[-3000:]}")
    return out, launch


def rows(path):
    keys, data = None, []
    for line in path.read_text().splitlines():
        if line.startswith("*"):
            keys = line.split()[1:]
        elif line.lstrip().startswith('"'):
            data.append(dict(zip(keys, shlex.split(line))))
    return data


def compare(new, old):
    """Largest differences in position (m) and angle (rad); names must match."""
    a, b = rows(new), rows(old)
    if [r["NAME"] for r in a] != [r["NAME"] for r in b]:
        raise ValueError(f"{new.name}: element names or order differ")
    dpos = max(abs(float(r[k]) - float(s[k])) for r, s in zip(a, b) for k in ("S", "X", "Y", "Z"))
    dang = max(abs(float(r[k]) - float(s[k])) for r, s in zip(a, b) for k in ("THETA", "PHI", "PSI"))
    return len(a), dpos, dang


def main():
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--madx", default="madx")
    p.add_argument("--out", type=Path, default=SURVEYS)
    p.add_argument("--check", action="store_true")
    args = p.parse_args()
    worst = 0.0
    with tempfile.TemporaryDirectory(prefix="atr-survey-") as tmp:
        for table, deck, sequence, _ in TABLES:
            work = Path(tmp) / table.replace(".tfs", "")
            work.mkdir()
            out, launch = run(args.madx, deck, sequence, table, work)
            try:
                n, dpos, dang = compare(out, SURVEYS / table)
                note = f"vs committed: max |d pos| {dpos:.3e} m, max |d angle| {dang:.3e} rad"
            except (ValueError, FileNotFoundError) as e:
                n, dpos, note = len(rows(out)), float("inf"), f"not comparable with committed ({e})"
            worst = max(worst, dpos)
            print(f"{table}: {n} rows from {deck} ({sequence}; {launch}); {note}")
            if not args.check:
                args.out.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(out, args.out / table)
    if args.check and worst > 2e-6:
        sys.exit("survey tables differ from the committed ones by more than 2 micrometres")


if __name__ == "__main__":
    main()
