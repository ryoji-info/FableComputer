# -*- coding: utf-8 -*-
"""Second sitting: thermal noise of the fluid in a searched CLOSED mirrored cell used as a gate cell in one slot (plan's section 4 and part A: random force and random stress, wall read V = m K (h - h_ref) - (m/h) P, phasor over the period ending at 38.864).
(a) check at rest: mirrored 5/5/5 cell, no voltage, W = 1 um: odd part of the two wall reads, rms per quadrature; two halves of an unheld sheet: the odd wave has twice the area of the quarter cell, so 0.008232 / sqrt 2 = 0.005821 is expected
(b) the searched cell, W = 0.686 um: pump and weak odd 1-THz input (SoR +v, SoL -v) inside the plan's window, input at its best phase; a wrong output has the wrong sign on the amplified axis.
usage: s69_noise_closed.py <out name> <search3 file> <island> <m> <scale,scale,...> [rows=96]"""
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cand import *


class MirW(Run):
    def prepare(self):
        self.rec_ = [[], [], [], []]

    def noise(self):
        for a, x in zip(self.rec_, (1.5 * self.h[-1] - 0.5 * self.h[-2], 1.5 * self.P[-1] - 0.5 * self.P[-2], 1.5 * self.h[0] - 0.5 * self.h[1], 1.5 * self.P[0] - 0.5 * self.P[1])):
            a.append(x.clone())
        super().noise()

    def odd_read(self, ts):
        hR, PR, hL, PL = [torch.stack(a).numpy() for a in self.rec_]
        sw = [sum((np.array([self.amp(key, t) for t in ts])[:, None] * v[j][None] for key, v in self.end_swing), np.zeros((len(ts), self.B))) for j in (0, 1)]
        s, K = 1j * self.w0, self.g.K
        VR, VL = K[-1][None] * (hR - self.g.hsf[-1][None] - sw[1]) - PR / hR, K[0][None] * (hL - self.g.hsf[0][None] - sw[0]) - PL / hL
        return 0.5 * (VR - VL), K[-1] + self.g.nu0 / (1 + s * TEE) * s


name, fn, isl, m, SC = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), [float(v) for v in sys.argv[5].split(",")]
opt = dict(a.split("=") for a in sys.argv[6:] if "=" in a)
NB, t0 = int(opt.get("rows", 96)), time.time()
src = json.load(open(os.path.join(HERE, fn)))
w = [b["row"] for b in (src["best"] if isinstance(src, dict) else src) if b["island"] == isl][0]
B, n0, n1 = 48, 8, 14
c = MirW("mirror", [dict(stack=(5, 5, 5), len=MAIN, form="V")] * B, m, theta=THETA1, seed=5)
c.prepare()
c.go(n0 + n1)
ts = np.arange((n0 + n1) * c.npp) * c.dt
y, div = c.odd_read(ts)
z = np.array([2j * (y[k * c.npp:(k + 1) * c.npp] * np.exp(-1j * c.w0 * ts[k * c.npp:(k + 1) * c.npp])[:, None]).mean(0) / div for k in range(n0, n0 + n1)])
s = float(np.sqrt(np.mean(np.abs(z) ** 2) / 2))
print("(a) at rest, 5/5/5 mirrored, W 1 um, %d cells per half: rms per quadrature of the odd wall read %.5f, expected 0.00582, ratio %.3f; %d reads of %d rows | %.0f s" % (21 * m, s, s / 0.005821, z.size, B, time.time() - t0), flush=True)
out = dict(row=w, file=fn, island=isl, m=m, rest_rms=s, points=[])
row = lambda sc, v, ph: dict(stack=tuple(w["stack"]), len=tuple(w["len"]), lev=w["lev"], form="V", dr=[(e, k, a * sc, p, "win") for e, k, a, p, _ in w["dr"]] + [("SoR", 1, v, ph, "win"), ("SoL", 1, -v, ph, "win")])
for sc in SC:
    PH = [11.25 * i for i in range(16)]
    c = Run("mirror", [row(sc, 0.01, ph) for ph in PH], m, envs={"win": lambda t: window(t, 1)}, dt_factor=1.0)
    r = c.go(10, keep=True)
    Z = phasor(r["ts"], 0.5 * (r["raw"]["R"] - r["raw"]["L"]), READS[0])
    k = int(np.argmax(np.abs(Z)))
    ph, axis = PH[k], Z[k] / abs(Z[k])
    print("(b) voltages x %.2f: best phase of the input %.1f deg, output %.4f at input 0.01, speed %.3f, without noise" % (sc, ph, abs(Z[k]), r["umax"][:, k].max()), flush=True)
    pt = dict(scale=sc, phase=ph, clean=float(abs(Z[k])), speed=float(r["umax"][:, k].max()), rows=[])
    out["points"].append(pt)
    for v in (0.0, 0.01, 0.02, 0.03):
        c = MirW("mirror", [row(sc, v, ph)] * NB, m, envs={"win": lambda t: window(t, 1)}, theta=THETA1 / 0.686, seed=300 + int(1e4 * v) + int(100 * sc))
        c.prepare()
        r = c.go(10)
        ts = np.arange(10 * c.npp) * c.dt
        y, div = c.odd_read(ts)
        d = ~np.isnan(r["dead"])
        zz = phasor(ts, y, READS[0]) / div
        a, q = (zz * np.conj(axis)).real[~d], (zz * np.conj(axis)).imag[~d]
        pt["rows"].append(dict(v=v, mean=float(a.mean()), std=float(a.std()), std_other=float(q.std()), wrong=int((a < 0).sum()), n=int((~d).sum()), dead=int(d.sum()), speed=float(np.median(r["umax"].max(0)[~d]))))
        print("    input %.3f: output on the amplified axis mean %+.4f, spread %.4f (other axis %.4f), wrong sign %d of %d, failed rows %d, median of the largest speed (with noise) %.3f | %.0f s" % (v, a.mean(), a.std(), q.std(), (a < 0).sum(), (~d).sum(), d.sum(), pt["rows"][-1]["speed"], time.time() - t0), flush=True)
        json.dump(out, open(os.path.join(HERE, "s69_%s_m%d.json" % (name, m)), "w"), indent=0)
