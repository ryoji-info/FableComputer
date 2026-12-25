# -*- coding: utf-8 -*-
"""Driver of kin_ft.py (nonlinear kinetic runs at 353 K with the electrons' own heating) for the final arm.
usage: python q3_ft.py <label> <length factor> <friction ps> <cooling times, comma; 0 = electrons held at 353 K> <clocks, comma; n = nominal> [key=value ...]
keys: dp, P, dt, dx, tee, teeT (0/1), end (ps), arm (A85 | M220 | T4), nocontact (0/1), gch (scale of the exchange with the lead)
Written: q3_ft.json under the label; the printed lines are kept in the .out file of the call."""
import json
import math
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kin_ft as kf
from a85 import A85, M0, M220, deg, loss

T0 = time.time()


def save(k, v):
    p = os.path.join(HERE, "q3_ft.json")
    for _ in range(5):
        try:
            d = json.load(open(p)) if os.path.exists(p) else {}
            break
        except ValueError:
            time.sleep(0.3)
    d[k] = v
    json.dump(d, open(p + "." + str(os.getpid()), "w"), indent=1)
    os.replace(p + "." + str(os.getpid()), p)


def main(label, s, tau, tcs, clocks, dp=0.25, P=6.0, dt=0.005, dx=5.0, tee=kf.ka.TEE, teeT=0, end=10.6, arm="A85", nocontact=0, T=353.0, bits=(0, 1)):
    d = {"A85": A85, "M220": M220, "T4": M0}[arm]
    lc = 0.0 if nocontact else d["lc"]
    cl = [d["nominal"][tau] if c == "n" else float(c) for c in clocks]
    rows, tag = [], []
    for tc in tcs:
        for A in cl:
            for b in bits:
                rows.append(dict(si=d["si"][b], so=d["so"][b], A=A, tc=tc or 1.0, X=loss(1 + d["si"][b], T=T, tau=tau, tee=tee).real if lc else 0.0))
            tag.append((tc, A))
    iso = all(tc == 0 for tc in tcs)
    if not iso and any(tc == 0 for tc in tcs):
        raise SystemExit("held temperature and cooling times go into separate calls")
    a = kf.Arm(rows, d["len"], s, lc, tau=tau, tee=tee, teeT=bool(teeT), dp=dp, P=P, dt=dt, dx=dx, iso=iso, T=T)
    o = a.run(T_end=end, T_on=0.1, rise=1.0)
    Vg, I = a.gate(o)
    print("%s: %s, lengths x %.3f, friction %.2f ps, collisions %.4f ps%s, %.0f K%s ; dp %.2f to %.0f, dt %.4f ps, dx %.2f nm ; %.0f s" % (
        label, arm, s, tau, tee, " x (353/T)^2" if teeT else "", T, ", electrons held at this temperature" if iso else "", dp, P, dt, a.dx, time.time() - T0))
    out = []
    nb = len(bits)
    for i, (tc, A) in enumerate(tag):
        j = slice(nb * i, nb * i + nb)
        Y = o["Y"][j]
        r = dict(tc=tc, A=A, Y=[[[v.real, v.imag] for v in y] for y in Y], T=o["T"][j].tolist(), Tmax=o["Tmax"][j].tolist(), P=o["P"][j].tolist(), even2=o["even2"][j].tolist(), u=o["u"][j].tolist(), b=o["b"][j].tolist(), nmin=o["nmin"][j].tolist(), nmax=o["nmax"][j].tolist(),
                 V=float(Vg[nb * i]), I=[[v.real, v.imag] for v in I[j]], t_end=o["t_end"], bits=list(bits))
        z = Y[:, -1]
        if nb == 2:
            D = np.abs(Y[1] - Y[0])
            r.update(D=D.tolist(), apart=deg(z[1] / z[0]), sizes=np.abs(z).tolist())
            print("   %s clock %.4f: sizes %.4f %.4f (per clock %.3f %.3f), apart %6.1f, D %.4f, D/clock %.3f ; D of the periods %s" % (
                "cooling %.1f ps," % tc if tc else "", A, *np.abs(z), *(np.abs(z) / A), deg(z[1] / z[0]), D[-1], D[-1] / A, " ".join("%.4f" % v for v in D)))
        else:
            print("   %s clock %.4f: size %s per clock %s" % ("cooling %.1f ps," % tc if tc else "", A, np.abs(z), np.abs(z) / A))
            print("        1 THz at the end by period: %s" % " ".join("%.4f" % v for v in np.abs(Y[0])))
        for q in range(nb):
            k = nb * i + q
            print("        bit %d: phase %.1f deg ; temperature by period %s K (highest place %.0f) ; speed %.2f, drift of the gas %.2f v_F, density %.2f to %.2f ; even 2 THz %.4f ; power %.1f uW ; gate %.1f mV, %.3f mA per half" % (
                bits[q], deg(z[q]), " ".join("%.0f" % v for v in o["T"][k]), o["Tmax"][k].max(), o["u"][k], o["b"][k], o["nmin"][k], o["nmax"][k], o["even2"][k], o["P"][k, -1] * 1e6, Vg[k] * 1e3, abs(I[k]) * 1e3))
        out.append(r)
    sys.stdout.flush()
    save(label, dict(arm=arm, scale=s, tau=tau, tee=tee, teeT=teeT, iso=iso, T=T, dp=dp, P=P, dt=dt, dx=a.dx, end=end, rows=out, seconds=o["seconds"]))
    return a, o


if __name__ == "__main__":
    v = sys.argv[1:]
    kw = {}
    for q in v[5:]:
        k, w = q.split("=")
        kw[k] = w if k == "arm" else (int(w) if k in ("teeT", "nocontact") else (tuple(int(c) for c in w.split(",")) if k == "bits" else float(w)))
    main(v[0], float(v[1]), float(v[2]), [float(c) for c in v[3].split(",")], v[4].split(","), **kw)
