# -*- coding: utf-8 -*-
"""Loads the row files of the second code, round 2 (layout: second\\ROWS.md and ROWS_B.md; the code that wrote them: second\\drive3.py, functions pack and batch).
The files choice_*.json are never opened here.  The output of a mirrored arm is made here from its two ends: (right - left)/2 (PLAN2.md, 1.5); of a quarter cell it is the right end (the drain)."""
import glob, hashlib, json, math, os

import numpy as np

MODEL2 = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); SECOND = os.path.join(MODEL2, "second"); HERE = os.path.dirname(os.path.abspath(__file__))
BLOCK_STEPS = 32


def cplx(x):
    """nested lists [re, im] with null for what is missing -> complex array, nan where missing"""
    a = np.array([[[np.nan if v is None else v for v in p] for p in s] for s in x], float); return a[..., 0] + 1j * a[..., 1]


def sha(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def load(folder):
    """-> rows (list of dicts, phasors as arrays [slot][read end]), files {name: {sha256, finished, runs, sets, rows}}"""
    rows, files = [], {}
    for p in sorted(glob.glob(os.path.join(SECOND, folder, "*.json"))):
        n = os.path.basename(p)
        if n.startswith("choice"):
            continue
        with open(p, encoding="utf-8") as f:
            x = json.load(f)
        dt = {(r["geometry"], tuple(r["lengths_nm"]), r["law"], r["k_edge_nm"], r["cells"]): r["dt"] for r in x["runs"]}
        files[n] = dict(folder=folder, sha256=sha(p), finished=x["finished"], runs=x["runs"], sets=x["sets"], rows=len(x["rows"]), slot=x["slot"], read_ends=x["read_ends"], slots=x["slots"], code=x["code"])
        for r in x["rows"]:
            st = x["sets"][r["set"]]; kind = st.get("kind", "mirror"); right, left = cplx(r["Z_ends"]["right"]), cplx(r["Z_ends"]["left"])
            q = {k: v for k, v in r.items() if k not in ("Z", "Z_plan", "Z_part6", "Z_ends", "Z2_even")}
            q.update(file=n, folder=folder, kind=kind, right=right, left=left, y=(right - left) / 2 if kind == "mirror" else right, stored=cplx(r["Z"]), plan=cplx(r["Z_plan"]), part6=cplx(r["Z_part6"]), even2=cplx(r["Z2_even"]),
                     loss=math.inf if r["lost_at"] is None else float(r["lost_at"]), slot=x["slot"], record=BLOCK_STEPS * dt[kind, tuple(st["lengths"]), r["law"], r["k_edge_nm"], r["cells"]])
            rows.append(q)
    return rows, files


def index(rows):
    """{(set, what, scale, clock, pair, arm): row}; a row that is there twice is an error"""
    d = {}
    for r in rows:
        k = (r["set"], r["what"], r["scale"], r["clock"], r["pair"], r["arm"]); assert k not in d, ("twice", k); d[k] = r
    return d
