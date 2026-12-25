# -*- coding: utf-8 -*-
"""The arms of round 3 (common\\plan3_values.json) as cells and rows of cell4.py.  Written 24 December 2026.
  ARM["A85"]    the final arm of round 2, read at the wall (plan 2, 1.5; output Z)
  ARM["A85S"]   the same arm with a strip over the last 60 nm of each end; the clock ends 70 nm before the ends (plan 3, 1.4; output S)
  arm.row(clock, lam | bits, friction, width, noise, seed)   one arm row (a dict for cell4.Job)
Width (plan 3, 1.2): W = width x 0.686 um, so every random term has the factor sqrt(W0/W); g_c = 0.5279 / width."""
import json
import os

import cell4 as M

COMMON = os.path.normpath(os.path.join(M.HERE, "..", "common"))
load = lambda *p: json.load(open(os.path.join(*p), encoding="utf-8"))
V = load(COMMON, "plan3_values.json")
W0_UM, READS, READ = V["model"]["W0_um"], V["model"]["read_ends_stored"], V["model"]["read_end_all_sets"]
FR = {"0.85": dict(ps=0.85, tau=V["model"]["friction"]["0.85"]["tau_units"], clock=V["model"]["friction"]["0.85"]["nominal_clock"]),
      "0.40": dict(ps=0.40, tau=V["model"]["friction"]["0.40"]["tau_units"], clock=V["model"]["friction"]["0.40"]["nominal_clock"])}
STRIP = {k: dict(clocks=[float(x) for x in v["tuning_clocks"]], nominal=float(v["nominal_clock"])) for k, v in V["amendments"]["A3_strip_clocks"].items() if k in FR}
assert READS == M.TR5[:3] and READ == M.TR5[1] and M.SLOT == V["model"]["slot_units"] and FR["0.85"]["tau"] == M.TAU["85"] and FR["0.40"]["tau"] == M.TAU["40"]


class Arm:
    def __init__(self, name):
        d = V["arm_A85"]; s = V["arm_A85S"]; ln = d["lengths_nm"]; self.name = name; self.has_strip = name == "A85S"
        self.lengths = tuple(float(ln[k]) for k in ("inner_S", "gap", "outer_S")); self.stack = tuple(float(v) for v in d["stack_nm"])
        self.gc0, self.lc = float(d["contact"]["g_c_at_W0"]), float(d["contact"]["l_c_nm"]); self.lv = tuple({k: float(v) for k, v in d["levels"][b].items() if v} for b in ("bit0", "bit1"))
        self.form, self.el = d["clock"]["form"], d["clock"]["electrodes"]; self.strip, self.slit = (float(s["strip_nm"]), float(s["slit_nm"])) if self.has_strip else (0.0, 0.0)
        assert not self.has_strip or self.strip + self.slit == s["clock_ends_before_each_end_nm"]
        self.out = "S" if self.has_strip else "Z"                     # the key of the output in the result of a run

    def cell(self, k=1):
        c = M.Cell("mirror", self.lengths, self.stack, strip=self.strip, slit=self.slit)
        return c if k == 1 else M.Cell("mirror", self.lengths, self.stack, N=k * c.N, strip=self.strip, slit=self.slit)

    def row(self, clock, lam=None, bits=None, fr="0.85", width=1.0, noise=0.0, seed=0, **kw):
        """lam: a level per slot (0 = bit 0, 1 = bit 1); or bits: 0 or 1 per slot; None and None: held at bit 0"""
        r = dict(form=self.form, fast={e: a * clock for e, a in self.el.items()}, lv0=self.lv[0], lv1=self.lv[1], bits=bits, lam=lam, gc=self.gc0 / width, lc=self.lc, kappa=V["model"]["kappa"], W=W0_UM * width, tau=FR[fr]["tau"], noise=float(noise), seed=int(seed))
        r.update(kw)
        return r


ARM = {k: Arm(k) for k in ("A85", "A85S")}

if __name__ == "__main__":
    import numpy as np
    for a in ARM.values():
        c = a.cell(); print(a.name, "cells", c.N, "dx %.4f nm" % (c.dx * M.LU), "levels", a.lv, "g_c", a.gc0, "strip", a.strip, a.slit, "weights", len(c.sw), "sum %.15f" % c.sw.sum() if len(c.sw) else "")
    c, s = ARM["A85"].cell(), ARM["A85S"].cell(); x = s.x * M.LU; k = np.abs(np.abs(x) - 315) < 1e-6
    print("profile of the clock TR, A85S: largest %.6f; at 300, 315, 325 nm %.4f %.4f %.4f; mean over the strip %.6f; TL is the mirror image: %s" % (s.W["TR"].max(), *np.interp((300, 315, 325), x, s.W["TR"]), s.W["TR"][::-1][:len(s.sw)] @ s.sw, np.abs(s.W["TL"] - s.W["TR"][::-1]).max() < 1e-15))
    print("strip mean of x (nm from the end): %.6f (30 for the last 60 nm);  of x^2: %.4f (1200)" % ((385 - x[::-1][:len(s.sw)]) @ s.sw, ((385 - x[::-1][:len(s.sw)]) ** 2) @ s.sw))
    w = V["analogue"]["widths_over_W0"]["0.7"]; f = 2 / (0.7 ** 0.5 + 0.3 ** 0.5); print("widths for w = 0.7: plan", w, "; by the rule %.6f %.6f" % (f * 0.7 ** 0.5, f * 0.3 ** 0.5))
