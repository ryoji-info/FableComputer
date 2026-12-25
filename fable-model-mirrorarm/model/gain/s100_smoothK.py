# -*- coding: utf-8 -*-
"""Second sitting: is the sharp step of the stiffness K between the gated stretches and the gap the reason why some results depend on the grid?
By hand: the potential is continuous over the step, so density and speed jump there; the viscous loss of a jump in one grid cell grows as 1/dx.  With the stack 28/6/50 K changes by a factor of 3 (plan's 5/5/5: less).
Here the effective gate distance (and the top gate's share) changes smoothly over a length wk (10 % to 90 %, nm), as fringe fields would make it; everything else is unchanged.  wk = 0: the plan's sharp step.
part load: voltage gain with load of the five cells of s81 (as s99_loadgrid.py);  part free: output per input in one slot of the simple closed cells So and T without load (as s66_slot_closed.py);  part ring: rate of the wired chain (best cell of s93_T_085.json).
usage: s100_smoothK.py <part> <wk,...> <cells per half,...> [f=1.0: all lengths x f]"""
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chain2 import *

HERE = os.path.dirname(os.path.abspath(__file__))
torch.set_num_threads(2)
part, WK, NC = sys.argv[1], [float(v) for v in sys.argv[2].split(",")], [int(v) for v in sys.argv[3].split(",")]
opt = dict(a.split("=") for a in sys.argv[4:] if "=" in a)
FL = float(opt.get("f", 1.0))
WKNOW = [0.0]
Sharp = cell.Grid


class SmoothGrid(Sharp):
    def __init__(self, geom, rows, m=4):
        super().__init__(geom, rows, m)
        if WKNOW[0] > 0:
            wid = WKNOW[0] / LU / (2 * math.atanh(0.8))
            s = lambda x: 0.5 * (1 + np.tanh(x / wid))
            w = s(np.abs(self.xc) - self.b0[None]) - s(np.abs(self.xc) - self.b1[None])
            r = np.array([stack_g(q.get("stack", (5, 5, 5)))[3] / stack_g(q.get("stack", (5, 5, 5)))[2] for q in rows])
            self.gc_ = self.gS[None] + (self.gG - self.gS)[None] * w
            self.ratio_top = 1 + (r - 1)[None] * w
            self.K = K_of(self.hs, self.gc_)
            self.mK = self.mc * self.K


cell.Grid = SmoothGrid
split = lambda n: (round(n * 0.5), round(n * 0.31), n - round(n * 0.5) - round(n * 0.31))
t0 = time.time()
path = os.path.join(HERE, "s100_smoothK_%s%s.json" % (part, "" if FL == 1 else "_f%.2f" % FL))
out = json.load(open(path)) if os.path.exists(path) else []
for wk in WK:
    for n in NC:
        WKNOW[0] = wk
        s = []
        if part in ("load", "free"):
            if part == "load":
                C = [(fn.split("_")[1] + " " + k, [q for q in json.load(open(os.path.join(HERE, fn)))["best"] if q["island"].split(":")[1] == k][0]["cand"]) for fn, k in (("s81_fix_085.json", "Si"), ("s81_fix_085.json", "So"), ("s81_fix_085.json", "T"), ("s81_free_085.json", "Si"), ("s81_free_085.json", "So"))]
            else:
                C = [(k, dict(b["row"], pump=b["row"]["dr"])) for k in ("So", "T") for b in json.load(open(os.path.join(HERE, "s70_u36_085.json")))["best"] if b["island"] == "28/6/50:" + k]
            R = []
            for _, b in C:
                for a in (0.0, 1.0):
                    for ph in (0.0, 90.0):
                        r = dict(stack=tuple(b["stack"]), len=tuple(v * FL for v in b["len"]), lev=b["lev"], form="V", tau=b["tau"], dr=[(q[0], q[1], q[2] * a, q[3], "win") for q in b["pump"]] + [("SoR", 1, 0.01, ph, "win"), ("SoL", 1, -0.01, ph, "win")])
                        if part == "load":
                            r.update(load=b["load"], Rc=b["Rc"])
                        R.append(r)
            c = (ChainRun if part == "load" else cell.Run)("mirror", R, split(n), envs={"win": lambda t: window(t, 1)})
            r = c.go(10, keep=part == "free")
            if part == "load":
                t, y = c.odd()
            else:
                t, y = r["ts"], 0.5 * (r["raw"]["R"] - r["raw"]["L"])
            Z = phasor_at(t, y, 38.864)
            for i, (name, b) in enumerate(C):
                sf = shift_factor(tuple(b["stack"])) if part == "load" else 1.0
                g = [svd2(Z[4 * i + 2 * j], Z[4 * i + 2 * j + 1], 0.01)[1] * sf for j in (0, 1)]
                u = float(r["umax"][:, 4 * i + 2:4 * i + 4].max())
                out.append(dict(part=part, wk_nm=wk, cells=n, cell=name, without_pump=float(g[0][0]), with_pump=float(g[1][0]), worst=float(g[1][1]), speed=u))
                s.append("%s %.2f -> %.2f; %.2f (%.3f)" % (name, g[0][0], g[1][0], g[1][1], u))
        else:
            b = json.load(open(os.path.join(HERE, "s93_T_085.json")))["best"][0]["cand"]
            b = dict(b, len=[v * FL for v in b["len"]])
            SC = (0.75, 1.0)
            for sc, q in zip(SC, ring_rates([dict(b, pump=[(p[0], p[1] * sc, p[2]) for p in b["pump"]]) for sc in SC], m=split(n), nper=20, last=6)):
                out.append(dict(part=part, wk_nm=wk, cells=n, scale=sc, **q))
                s.append("voltage x %.2f: %.3f (%.3f)" % (sc, q["rate"], q["speed"]))
        print("step over %g nm, %d cells per half: %s | %.0f s" % (wk, n, "   ".join(s), time.time() - t0), flush=True)
        json.dump(out, open(path, "w"), indent=0)
