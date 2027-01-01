# -*- coding: utf-8 -*-
"""Recount of the first code (Part VIII, round 1): load stored arm rows.

Written from PLAN8.md and ROWS8.md alone, before any reader or result of the driver was opened.
Only files below first\\rows\\ are read here."""
import glob
import json
import os

import numpy as np

ROWS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "first", "rows")
ENDS = [38.864, 42.864, 46.864]
E = 1                                     # read end 42.864
KIND = {"P": 0, "N": 1}
FR = {"85": 0.85, "40": 0.40}
CLOCK = {"85": 0.260, "40": 0.375}


def read_set(name):
    """every row of rows\\<name>\\*.json, with the file it came from"""
    out = []
    for p in sorted(glob.glob(os.path.join(ROWS, name, "*.json"))):
        d = json.load(open(p, encoding="utf-8"))
        assert d["job"]["read_ends"] == ENDS, p
        for i, r in enumerate(d["rows"]):
            r["_file"] = os.path.basename(p)
            r["_i"] = i
            r["_engine"] = d["engine"]
            r["_job"] = d["job"]
            r["_time"] = d["time"]
            r["_job_n"] = len(d["rows"])           # rows in this file
            out.append(r)
    return out


def yy(r, end=E):
    """complex output of one row at one read end, every slot"""
    return np.array(r["y_re"][end], float) + 1j * np.array(r["y_im"][end], float)


class Block:
    """the groups of one kind of row of one set as arrays [group, cell, kind, (end,) slot]"""

    def __init__(self, rows, what):
        R = [r for r in rows if r["what"] == what]
        self.what = what
        self.n_rows = len(R)
        if not R:
            self.G = 0
            return
        self.groups = sorted(set(r["group"] for r in R))
        self.G = len(self.groups)
        if self.groups != list(range(1, self.G + 1)):
            raise ValueError("groups are not 1 to %d" % self.G)
        if len(R) != 32 * self.G:
            raise ValueError("%d rows for %d groups" % (len(R), self.G))
        sh = (self.G, 16, 2)
        self.y = np.full(sh + (3, 17), np.nan + 1j * np.nan)
        self.g = np.full(sh + (17,), np.nan)
        self.t = np.full(sh + (17,), 99, int)
        self.H = np.zeros(sh + (17,), int)                  # 1 = level set H, 0 = L
        self.inp = np.full(sh + (17,), np.nan)
        self.eps = np.full(sh, np.nan)
        self.ns = np.full(sh, np.nan)
        self.seed = np.full(sh, -1, dtype=object)
        self.um = np.full(sh, np.nan)
        self.hm = np.full(sh, np.nan)
        self.lost = np.zeros(sh, bool)
        seen = set()
        for r in R:
            k = (r["group"], r["cell"], r["kind"])
            if k in seen:
                raise ValueError("row twice: %s" % (k,))
            seen.add(k)
            i = (r["group"] - 1, r["cell"] - 1, KIND[r["kind"]])
            for e in range(3):
                self.y[i][e] = yy(r, e)
            self.g[i] = r["g"]
            self.t[i] = r["trit"]
            for s, l in enumerate(r["levels"]):
                if l not in ("H", "L"):
                    raise ValueError("level %r" % l)
                self.H[i][s] = l == "H"
            self.inp[i] = [np.nan if x is None else x for x in r["input"]]
            self.eps[i] = r["eps"]
            self.ns[i] = r["noise_scale"]
            self.seed[i] = r["seed"]
            self.um[i] = r["umax"]
            self.hm[i] = r["hmin"]
            self.lost[i] = bool(r["lost"])

    def cells(self, end=E):
        """z = y_P + y_N, [group, cell, slot]"""
        return self.y[:, :, 0, end] + self.y[:, :, 1, end]


def joined(a, K):
    """sum over runs of K neighbouring cells; the cells of all groups stand one after the other (group 1 cells 1-16, group 2, ...)
    a: [group, cell, slot] -> [read, slot]"""
    n = a.shape[0] * a.shape[1]
    m = n // K
    f = a.reshape((n,) + a.shape[2:])
    return f[: m * K].reshape((m, K) + a.shape[2:]).sum(axis=1)
