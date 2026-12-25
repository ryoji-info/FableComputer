# -*- coding: utf-8 -*-
"""Stage B, part B3: the loaded cell of gain\\cells_law_G.json: which other treatment of the wall would give lane D's gains?  The second program of b_wire.py (not changed), law G, with one thing changed at the wall at a time.
Written 24 December 2026 by the third subagent.  Processor only.   writes b_wire2.json

  "file"      as the file says it: phi0(h_w) = U + Z I, phi0 = B of the fluid at rest; the momentum equation next to the wall gets the full B of the moving fluid at the wall    (b_wire.py)
  "no head"   the same contact law, but the momentum equation gets phi0 at the wall in place of B: the part of B that comes from the motion is left out at the wall
  "head"      the contact law with the full B:  B(h_w, p_w) = U + Z I
  "stress"    as "file", but the stress at the wall is that of the last cell and not zero
  "half stress" the stress is zero half a cell outside the wall and not at the wall;  names can be joined: "stress, no head"
usage: b_wire2.py <cells> <steps per period> <filter> <variant> ..."""
import json
import os
import sys
import time

import numpy as np

import b_wire as W
from b_indep import NU0, TAU, TEE, VF, VF2, W0
from cell3 import HERE
import math


class Wall(W.Wire):
    kind = "file"

    def wall(self, p, U, V, h0):
        if "no head" in self.kind or "head" not in self.kind:
            h, b, B = super().wall(p, U, V, h0); return (h, b, B) if "no head" not in self.kind else (h, b, VF2 * (np.sqrt(h) - self.c) + self.Ew * (h - self.hw) - V)
        h = h0
        for _ in range(8):
            b = self.vel(p, h); f = VF2 * (np.sqrt(h) * (1 - b * b) ** -0.25 - self.c) + self.Ew * (h - self.hw) - V - U - self.Z * h * VF * b
            h = h - f / (VF2 / (2 * np.sqrt(h)) + self.Ew - self.Z * VF * b)
        b = self.vel(p, h); return h, b, VF2 * (np.sqrt(h) * (1 - b * b) ** -0.25 - self.c) + self.Ew * (h - self.hw) - V

    def rhs2(self, t, h, p, P, U, env, inp):
        r = super().rhs2(t, h, p, P, U, env, inp)
        if "stress" in self.kind:                       # take the two wall terms of the stress out again (all of it, or half of it: the stress is then zero half a cell outside the wall)
            e = env(t); a = 0 if inp is None else inp(t) * e; out = np.array([-1.0, 1.0]); hw = self.wall(p[:, [0, -1]] * out, U, a * self.Vw * out, h[:, [0, -1]])[0]; c = 0.5 if "half stress" in self.kind else 1.0; r[1][:, 0] -= c * self.mw / hw[:, 0] * P[:, 0] / (self.dx / 2); r[1][:, -1] += c * self.mw / hw[:, 1] * P[:, -1] / (self.dx / 2)
        return r


if __name__ == "__main__":
    N, per, f = int(sys.argv[1]), int(sys.argv[2]), float(sys.argv[3]); S = (0.0, 0.9, 1.0, 1.05); F = os.path.join(HERE, "b_wire2.json"); out = json.load(open(F, encoding="utf-8"))["runs"] if os.path.exists(F) else []
    print("lane D, first program 0.80; 2.26/0.67; 3.0/0.57; 3.08/0.54 (speeds 0.321, 0.358, 0.371; densities 0.76, 0.69, 0.65), second 0.79; 2.08/0.69; 2.83/0.60; 3.07/0.55 (0.309, 0.348, 0.36)", flush=True)
    for kind in sys.argv[4:]:
        t = time.time(); g = Wall(S, N, per, f); g.kind = kind; r = g.slots2(); out.append(dict(variant=kind, cells=N, steps_per_period=per, filter=f, rows=r)); json.dump(dict(what="the loaded cell, law G, second program, one thing changed at the wall at a time", time=time.strftime("%Y-%m-%d %H:%M:%S"), runs=out), open(F, "w", encoding="utf-8"), indent=1)
        print("%-8s %d cells: %s | %.0f s" % (kind, N, "; ".join("x %.2f %.3f/%.3f (speed %.3f, density %.2f)" % (x["scale"], x["gain_largest"], x["gain_smallest"], x["umax"], x["density_min"]) for x in r), time.time() - t), flush=True)
