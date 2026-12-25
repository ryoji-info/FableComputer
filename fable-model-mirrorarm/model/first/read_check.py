# -*- coding: utf-8 -*-
"""The read of part A against Part VI's read y, read end by read end, in rows without noise: the held states (held2_first.json) and the noise-free pairs of the tuning rows (rows2\\tune_*.json).
"expected" is what the formula of part A adds to y because the clock moves h_ref at the wall: (phasor of the swing) x nu^ s/(K + nu^ s) (cell2.expected_difference)."""
import json
import os

import numpy as np

import cell2 as M2
import cellmodel as M
import rows2 as R2
from held_states import mrow, qrow

z = lambda a: np.array([[complex(*v) for v in r] for r in a]); TR = M.TR5


def line(name, Z, Y, X, clk, sizes):
    """Z, Y, X: (row, read end) or (row, read end, slot); clk per row"""
    c = clk.reshape((-1,) + (1,) * (Z.ndim - 1)); ax = tuple(i for i in range(Z.ndim) if i != 1); a, b = (np.abs(Z - Y) / c).max(ax), (np.abs(Z - Y - X) / c).max(ax); r = (np.abs(Z - Y) / np.abs(Y)).max(ax)
    print("| %s | %s | %s | %s |" % (name, " / ".join("%.4f" % v for v in a), " / ".join("%.4f" % v for v in b), " / ".join("%.1f %%" % (100 * v) for v in r[:2]))); return b


print("read ends " + " / ".join("%.3f" % t for t in TR) + "; everything over the clock's amplitude; largest value over the rows\n| rows without noise | read of part A less Part VI's read | the same less what the clock's swing at the wall gives | first column over the size of the wave, first two read ends |\n|---|---|---|---|")
h = json.load(open(os.path.join(M.HERE, "held2_first.json"), encoding="utf-8"))["rows"]
for kind in ("mirror", "quarter"):
    q = [r for r in h if r["geometry"] == kind]; mk = (lambda r: mrow(r["contact"], r["form"], r["clock"], r["bit"])) if kind == "mirror" else (lambda r: qrow(r["R_ohm_um"], r["form"], r["clock"], r["bit"]))
    X = M2.expected_difference(M2.Job(M.Geo(kind), [mk(r) for r in q], nslots=3))[:, :, 2]; line("held states, %s (%d)" % (kind, len(q)), z([r["Z"] for r in q]), z([r["Z_part_VI"] for r in q]), X, np.array([r["clock"] for r in q]), None)
for s in R2.SETS:
    T = R2.results("tune", s.name)
    if T:
        e = [T["%s_c%.3f_%s_nf" % (s.name, c, a)] for c in s.clocks for a in "AB"]; X = M2.expected_difference(M2.Job(s.geo(), [s.row("tune", c, a, 0.0, 0) for c in s.clocks for a in "AB"]))
        line("%s, noise-free pairs, slots 1 to 16" % s.name, np.array([v["Z"] for v in e])[:, :, 1:], np.array([v["Y"] for v in e])[:, :, 1:], X[:, :, 1:], np.array([c for c in s.clocks for a in "AB"]), None)
