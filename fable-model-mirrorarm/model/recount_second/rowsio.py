# -*- coding: utf-8 -*-
"""Loads the row files of second\\rows as ROWS.md describes them (tune_*, test_*, less_*; not the .job.json, choice_* and held_* files).
Nothing of the lane's folder is imported."""
import glob, hashlib, json, os

import numpy as np

ROWS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "second", "rows")
SLOT = 58.58 / 1.0                                                          # Appendix A.4; the files give the exact 58.581193853837874
ENDS = (38.864, 42.864, 46.864, 50.864, 54.864)
FILES = {}


def names():
    return [f for f in sorted(glob.glob(os.path.join(ROWS, "*.json"))) if os.path.basename(f).startswith(("tune_", "test_", "less_")) and not f.endswith(".job.json")]


def load_all():
    global SLOT
    out = []
    for f in names():
        raw = open(f, "rb").read(); d = json.loads(raw); b = os.path.basename(f)
        FILES[b] = dict(sha256=hashlib.sha256(raw).hexdigest(), size=len(raw), finished=d["finished"], runs=d["runs"], slot=d["slot"], read_ends=d["read_ends"], n=len(d["rows"]), job=d["job"], note=d.get("note"))
        assert tuple(d["read_ends"]) == ENDS and d["slots"] == 17 and abs(d["slot"] - 58.58) < 0.005, b
        SLOT = d["slot"]
        for r in d["rows"]:
            r["file"] = b; out.append(r)
    return out


def cz(a):
    """nested [re, im] with None -> complex array with nan"""
    x = np.array([[[np.nan if v is None else v for v in e] for e in s] for s in a], float)
    return x[..., 0] + 1j * x[..., 1]


def arm_output(r, key="Z"):
    """[slot][read end], the arm's output.  Mirrored arm: taken from the two ends, (right - left)/2, as PLAN.md section 2 says (key "Z" only)"""
    if key == "Z" and "Z_ends" in r:
        return 0.5 * (cz(r["Z_ends"]["right"]) - cz(r["Z_ends"]["left"]))
    return cz(r[key])
