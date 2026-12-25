# -*- coding: utf-8 -*-
"""Second sitting: numbers in volts, femtofarads and microwatts for the closed cells that amplify.
Voltage of a gate that makes the shift a (form V): plate rule  a x 0.2725 V x (distance / 5 nm);  by the model's own stiffness  a K_S V0 / (share of that gate in the capacitance over the S stretch).
Voltage gain S gate -> end (no load) = (output per input) x m K at the end x (share of the S gate) / K_S.   Pump power = what friction and viscosity take in the steady pumped state, whole cell 0.686 um wide (cell.py, mirror geometry).
usage: s73_numbers.py <m>"""
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cell import *

HERE = os.path.dirname(os.path.abspath(__file__))
torch.set_num_threads(2)
v0 = LU * 1e-9 / (F0 * 1e-12)
I0 = E * 1e16 * v0
V0 = ZU * 1e-6 * I0
P0 = V0 * I0


class Rec(Run):
    def noise(self):
        self.HH.append(self.h.clone())
        self.QQ.append(self.q.clone())
        self.PP.append(self.P.clone())
        super().noise()


m, out = int(sys.argv[1]), []
C = [("free cell (v2)", "search3_v2_085.json", "free:none:lev", 1.0), ("cell for 0.5 THz (t2)", "search3_t2_085_f05.json", "free:none:lev", 0.5)] + [("simple, " + k, "s70_u36_085.json", "28/6/50:" + k, 1.0) for k in ("So", "SS", "T", "Si")]
for nm, fn, isl, fb in C:
    w = [b["row"] for b in json.load(open(os.path.join(HERE, fn)))["best"] if b["island"] == isl][0]
    st, ln, l = tuple(w["stack"]), tuple(w["len"]), w["lev"]
    gS, gG, tS, tG = stack_g(st)
    KS, KG = float(K_of(1.0, gS)), float(K_of(1.0, gG))
    hs = 1 + l["T"] + l["So"]
    mKe = math.sqrt(hs) * float(K_of(hs, gS))
    volts = {e: dict(a=a, plate_V=a * 0.2725 / 5 * (st[0] if e == "T" else st[1]), model_V=a * KS * V0 / (tS if e == "T" else 1 - tS)) for e, k, a, p, _ in w["dr"]}
    cap = lambda d, L: EPS0 * EPSZ / (d * 1e-9) * 0.686e-6 * L * 1e-9 * 1e15
    c = Rec("mirror", [dict(stack=st, len=ln, lev=l, form="V", dr=[(e, k * fb, a, p, "cw") for e, k, a, p, _ in w["dr"]])], m, envs={"cw": cw(4.0)}, theta=1e-30)
    c.HH, c.QQ, c.PP = [], [], []
    c.go(16)
    n = c.npp
    H, Q, S = (torch.stack(a[-n:]).numpy()[:, :, 0] for a in (c.HH, c.QQ, c.PP))
    dx = c.g.dx[:, 0]
    uf = np.zeros_like(Q)
    uf[:, 1:-1] = 2 * Q[:, 1:-1] / (H[:, 1:] + H[:, :-1])
    u = 0.5 * (uf[:, 1:] + uf[:, :-1])
    fric = float((H * u * u / TAU * dx[None]).sum(1).mean()) * P0
    visc = float((-S * (uf[:, 1:] - uf[:, :-1])).sum(1).mean()) * P0
    r = dict(name=nm, stack=st, len=ln, K_S=KS, K_gap=KG, ratio=KG / KS, share_S_gate=1 - tS, density_end=hs, volts=volts, gain_factor=mKe * (1 - tS) / KS, C_So_fF=cap(st[1], ln[2]), C_Si_fF=cap(st[1], 2 * ln[0]), C_top_fF=cap(st[0], 2 * sum(ln)),
             speed=float(np.abs(uf).max()), friction_uW=fric * 0.686, viscosity_uW=abs(visc) * 0.686, total_uW=(fric + abs(visc)) * 0.686)
    out.append(r)
    print("%-22s K over S %.3f, in the gap %.3f (x %.2f); %s; voltage gain = %.3f x output/input; So %.2f fF each, Si %.2f fF, top gate %.2f fF; steady pump: speed %.3f, friction %.2f + viscosity %.2f = %.2f uW in the whole cell" % (
        nm, KS, KG, KG / KS, "  ".join("%s a %.3f: %.3f V plate, %.3f V model" % (e, v["a"], v["plate_V"], v["model_V"]) for e, v in volts.items()), r["gain_factor"], r["C_So_fF"], r["C_Si_fF"], r["C_top_fF"], r["speed"], r["friction_uW"], r["viscosity_uW"], r["total_uW"]), flush=True)
json.dump(out, open(os.path.join(HERE, "s73_numbers.json"), "w"), indent=1)
