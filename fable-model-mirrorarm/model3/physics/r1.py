# -*- coding: utf-8 -*-
"""r1.py (physics check of round 3): runs of kin3.py.  One call = one friction time, one length factor; rows = levels x cooling times (x clocks).
usage: python r1.py <out stem> key=value ...
  arm A85 | A85S ; tau 0.85 | 0.40 ; s length factor ; tc 1,2.5,5 (0 = electrons held at T) ; lam 0,1 (or 9 = nine levels 0 .. 1) ; clock n (nominal) or numbers ; power 1 (measured law) | 0 (collision time held)
  T 353 ; W 686 ; dx 5 ; dt 0.005 ; dp 0.25 ; end 10.6 ; strip 60,10 (nm as modelled, scaled with s; "strip=60,10,abs": not scaled)
Written: <stem>.json (all numbers of the rows) and the printed lines (kept in <stem>.out by the call)."""
import json
import math
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import torch

torch.set_num_threads(int(os.environ.get("OMP_NUM_THREADS", "2")))
import kin3 as k3
from kin3 import NOM, NOMS, Arm3, deg


def cl(z):
    return [[float(v.real), float(v.imag)] for v in np.atleast_1d(z)]


def main(stem, arm="A85", tau="0.85", s="0.76", tc="2.5", lam="0,1", clock="n", power="1", T="353", W="686", dx="5", dt="0.005", dp="0.25", P="6", end="10.6", strip="60,10", tee=None):
    tau, s, power, T, W = float(tau), float(s), float(power), float(T), float(W)
    lams = [i / 8 for i in range(9)] if lam == "9" else [float(v) for v in lam.split(",")]
    tcs = [float(v) for v in tc.split(",")]
    cls = [(NOMS if arm == "A85S" else NOM)[tau] if c == "n" else float(c) for c in clock.split(",")]
    sp = strip.split(",")
    st = [float(v) * (1.0 if len(sp) > 2 else s) for v in sp[:2]]
    rows = [dict(lam=l, A=A, tc=c or 1.0) for c in tcs for A in cls for l in lams]
    iso = all(c == 0 for c in tcs)
    if not iso and any(c == 0 for c in tcs):
        raise SystemExit("held temperature and cooling times go into separate calls")
    kw = {} if tee is None else dict(tee=float(tee))
    a = Arm3(rows, scale=s, tau=tau, T=T, power=0.0 if iso else power, strip=st if arm == "A85S" else None, W=W, dp=float(dp), P=float(P), dt=float(dt), dx=float(dx), iso=iso, **kw)
    if arm != "A85S":                                                        # A85: the clock gate reaches the end; the mean over the last strip nm is reported beside the wall read
        c = np.clip(np.abs(a.x) + a.dx / 2 - np.maximum(np.abs(a.x) - a.dx / 2, a.L - st[0]), 0, None)
        c[c < 1e-9] = 0
        a.wr, a.wl = np.where(a.x > 0, c, 0) / c[a.x > 0].sum(), np.where(a.x < 0, c, 0) / c[a.x < 0].sum()
    o = a.run3(T_end=float(end))
    print("%s: %s, lengths x %.3f, friction %.2f ps, %s, collision time 0.083 ps%s, W %.0f nm, dx %.2f nm, dt %.4f ps, dp %.3f ; strip %.1f nm, slit %.1f nm ; %.0f s, written %s" % (
        os.path.basename(stem), arm, s, tau, "electrons held at %.0f K" % T if iso else "lattice %.0f K, own heat" % T, " x (353 K/T)^%.1f" % power if power and not iso else "", W, a.dx, a.dt, a.dp, *st, o["seconds"], time.strftime("%Y-%m-%d %H:%M:%S")))
    out = []
    for i, q in enumerate(rows):
        r = dict(lam=q["lam"], A=q["A"], tc=0.0 if iso else q["tc"], Y=cl(o["Y"][i]), S=cl(o["S"][i]), T=o["T"][i].tolist(), Tmax=o["Tmax"][i].tolist(), P=o["P"][i].tolist(), even2=float(o["even2"][i]), u=float(o["u"][i]), b=float(o["b"][i]),
                 nmin=float(o["nmin"][i]), nmax=float(o["nmax"][i]), V=float(o["Vg"][i]), I=cl(o["I"][i])[0])
        out.append(r)
        print("   cool %.2f clock %.4f lam %.3f: wall %.4f at %6.1f deg, strip mean %.4f at %6.1f deg ; T %.0f (hottest %.0f) K ; %.2f uW ; gate %.1f mV %.3f mA ; speed %.2f, density %.2f to %.2f, even 2 THz %.3f ; wall by period %s" % (
            r["tc"], q["A"], q["lam"], abs(o["Y"][i, -1]), deg(o["Y"][i, -1]), abs(o["S"][i, -1]), deg(o["S"][i, -1]), o["T"][i, -1], o["Tmax"][i].max(), o["P"][i, -1] * 1e6, o["Vg"][i] * 1e3, abs(o["I"][i]) * 1e3, o["u"][i], o["nmin"][i], o["nmax"][i], o["even2"][i],
            " ".join("%.3f" % abs(v) for v in o["Y"][i])))
    nl = len(lams)
    if 0.0 in lams and 1.0 in lams:
        for j in range(0, len(rows), nl):
            i0, i1 = j + lams.index(0.0), j + lams.index(1.0)
            for nm in ("Y", "S"):
                z = o[nm]
                d = z[i1] - z[i0]
                print("   cool %.2f clock %.4f, %s: wave for unequal bits %.4f at %.1f deg ; by period %s" % (0.0 if iso else rows[j]["tc"], rows[j]["A"], "wall read" if nm == "Y" else "strip read", abs(d[-1]), deg(d[-1]), " ".join("%.4f" % abs(v) for v in d)))
    sys.stdout.flush()
    json.dump(dict(arm=arm, tau=tau, s=s, T0=T, W=W, power=power, iso=iso, strip=st, dx=a.dx, dt=a.dt, dp=a.dp, N=a.N, end=float(end), t_end=o["t_end"], rows=out, x=a.x.tolist(), Tx=o["Tx"].tolist(), H0=o["H0"].tolist(), H1=[cl(v) for v in o["H1"]], seconds=o["seconds"],
                   written=time.strftime("%Y-%m-%d %H:%M:%S")), open(stem + ".json", "w"))


if __name__ == "__main__":
    main(os.path.join(HERE, sys.argv[1]), **dict(v.split("=") for v in sys.argv[2:]))
