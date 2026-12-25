# -*- coding: utf-8 -*-
"""P1: the mirrored arm under a strong clock, kinetic (zero temperature, Fermi line, kin_nl2.py) beside the plan's fluid model (lane C's program mirror\\mir6.py, imported, not changed).
usage: python p1_strong.py lin | fluid | kin <arm>@<length factor>[@<friction time, ps>] ... | sh"""
import json
import math
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kin_arm as ka
import kin_nl2 as k2

C, MAIN = (255.0, 50.0, 110.0), (136.056, 85.290, 136.056)
ARMS = {"M0 c220": (MAIN, (-0.2, 0.4), (0.0, 0.0), 220.0, (0.060, 0.100, 0.140)),
        "MC1": (C, (-0.5, 1.0), (1.0, 0.1), 250.0, (0.075, 0.115, 0.155)),
        "MC2": (C, (-0.3, 0.5), (0.5, 0.05), 250.0, (0.080, 0.130, 0.165)),
        "M0 none": (MAIN, (-0.2, 0.4), (0.0, 0.0), 0.0, (0.060, 0.100, 0.140))}
FLU = {"M0 c220": 0.7258, "MC1": 0.8248, "MC2": 0.8248, "M0 none": 0.0}
T0 = time.time()


def loss(n, rc=150.0):
    """momentum loss under the side contact of a 686-nm sheet, from p1_strip.out (1 THz)"""
    t = min(1.0, 57.2 / math.sqrt(n) / rc)
    return float(np.interp(t, [0, 0.25, 0.445, 0.55, 0.73, 1.0], [0, 0.15, 0.26, 0.32, 0.41, 0.54]))


def deg(z):
    return math.degrees(np.angle(z))


def linear(nm, scale=1.0, T=0.0, f=1.0, tau=ka.TAU):
    ln, si, so, lc, _ = ARMS[nm]
    z = []
    for b in (0, 1):
        r = ka.arm(ln, si[b], so[b], lc, T=T, scale=scale)
        ex = [loss(1 + si[b]) if (lc and i == 0) else 0.0 for i in range(len(r))]
        z.append(complex(ka.solve(r, f, "odd", T=T, tau=tau, iso=True, extra=ex, nth=12, grade=5)[0]))
    return z


def save(name, key, val):
    p = os.path.join(HERE, name)
    d = json.load(open(p)) if os.path.exists(p) else {}
    d[key] = val
    json.dump(d, open(p, "w"), indent=1)


if __name__ == "__main__":
    job = sys.argv[1]
    if job == "lin":
        import p1_arm as pa
        print("linear answers at zero temperature against a common factor of the lengths; the factor where the angle between the bits is the model's")
        for nm in ARMS:
            A = [pa.fluid(nm, b, 1.0) for b in (0, 1)]
            am = deg(A[1] / A[0])
            rows = []
            for s in np.arange(0.80, 1.001, 0.02):
                z = linear(nm, float(s))
                rows.append((float(s), abs(z[0]), abs(z[1]), deg(z[1] / z[0]), abs(z[1] - z[0])))
            r = np.array(rows)
            ang = r[:, 3]
            i = [k for k in range(len(r) - 1) if (ang[k] - am) * (ang[k + 1] - am) <= 0]
            sa = [float(r[k, 0] + (am - ang[k]) / (ang[k + 1] - ang[k]) * 0.02) for k in i]
            print("%-8s model: angle %.1f D %.3f | " % (nm, am, abs(A[1] - A[0])) + "  ".join("%.2f: %.2f/%.2f %.0f D %.2f" % q for q in rows))
            print("         model's angle at the factor(s) " + ", ".join("%.3f" % v for v in sa), flush=True)
            save("p1_strong_lin.json", nm, dict(angle_model=am, D_model=abs(A[1] - A[0]), rows=rows, factor=sa))
    if job == "fluid":
        sys.path.insert(1, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "mirror"))
        import mir6
        for nm in ARMS:
            ln, si, so, lc, ck = ARMS[nm]
            rows = [dict(A=A, Si=si, SoL=so, SoR=so, len=ln, gc=FLU[nm], lc=lc) for A in (0.005,) + ck]
            o = mir6.pair(rows, N=100, nslot=1)
            out = []
            for i, A in enumerate((0.005,) + ck):
                D = float(o["D"][i, 1])
                z0, z1 = o["z0"][i, 1], o["z1"][i, 1]
                h2 = o["har"][2 * i:2 * i + 2, 0, :, 2]
                out.append(dict(A=A, D=D, D_over_A=D / A, z0=[z0.real, z0.imag], z1=[z1.real, z1.imag], u=float(o["u"][i]), h2=[[[q.real, q.imag] for q in p] for p in h2]))
                print("%-8s model  clock %.3f: sizes %.4f %.4f, apart %5.1f, D %.4f, D per clock %.3f (%.2f of the weak clock), largest speed %.4f = %.2f v_F ; 2-THz density middle %.4f %.4f, end %.4f %.4f" % (
                    nm, A, abs(z0), abs(z1), deg(z1 / z0), D, D / A, D / A / out[0]["D_over_A"], out[-1]["u"], out[-1]["u"] / 0.429, *np.abs(h2[:, 0]), *np.abs(h2[:, 1])), flush=True)
            save("p1_strong_fluid.json", nm, out)
        print("time %.0f s" % (time.time() - T0))
    if job == "kin":
        for arg in sys.argv[2:]:
            nm, sc, tau = (arg.split("@") + [str(ka.TAU)])[:3]
            nm = nm.replace("_", " ")
            sc, tau = float(sc), float(tau)
            ln, si, so, lc, ck = ARMS[nm]
            cl = (0.005,) + ck
            rows = [dict(si=si[b], so=so[b], A=A, X=loss(1 + si[b]) if lc else 0.0) for A in cl for b in (0, 1)]
            a = k2.Arms(rows, ln, scale=sc, lc=lc, tau=tau)
            o = a.run()
            zl = linear(nm, sc, tau=tau)
            Dl = abs(zl[1] - zl[0])
            out = dict(linear=[[z.real, z.imag] for z in zl], rows=[])
            print("%-8s kinetic, lengths x %.3f, friction time %.2f ps; linear program: %.3f %.3f, apart %.1f, D %.3f per clock" % (nm, sc, tau, abs(zl[0]), abs(zl[1]), deg(zl[1] / zl[0]), Dl))
            for i, A in enumerate(cl):
                z0, z1 = o["z"][2 * i], o["z"][2 * i + 1]
                D = abs(z1 - z0)
                j = slice(2 * i, 2 * i + 2)
                out["rows"].append(dict(A=A, D=D, z0=[z0.real, z0.imag], z1=[z1.real, z1.imag], b=o["bmax"][j].tolist(), where=o["where"][j].tolist(), nmin=o["nmin"][j].tolist(), nmax=o["nmax"][j].tolist(),
                                        h2=[[[q.real, q.imag] for q in p] for p in o["h2"][j]], drift=o["drift"][j].tolist()))
                print("     clock %.3f: sizes %.4f %.4f, apart %5.1f, D %.4f, D per clock %.3f (%.2f of the weak clock) ; largest speed %.2f %.2f v_F at %.0f %.0f nm ; density %.2f to %.2f, %.2f to %.2f ; 2-THz density middle %.4f %.4f, end %.4f %.4f ; change between the two periods %.4f %.4f" % (
                    A, abs(z0), abs(z1), deg(z1 / z0), D, D / A, D / A / (out["rows"][0]["D"] / cl[0]), *o["bmax"][j], *o["where"][j], o["nmin"][2 * i], o["nmax"][2 * i], o["nmin"][2 * i + 1], o["nmax"][2 * i + 1],
                    *np.abs(o["h2"][j, 0]), *np.abs(o["h2"][j, 1]), *o["drift"][j]))
            print("     time %.0f s" % (time.time() - T0), flush=True)
            save("p1_strong_kin.json", "%s@%.3f@%.2f" % (nm, sc, tau), out)
    if job == "sh":
        """second harmonic of one wave in the unbiased closed cell (M0, all levels 0, no contact): how large is the quadratic term?  kinetic with lengths x s, so that its odd wave rings where the model's does"""
        sys.path.insert(1, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "mirror"))
        import mir6
        AA = (0.01, 0.02, 0.04, 0.08)
        o = mir6.run([dict(A=A, Si=0.0, SoL=0.0, SoR=0.0, len=MAIN, gc=0.0, lc=0.0) for A in AA], N=100, nslot=1)
        fl = []
        for i, A in enumerate(AA):
            h1, h2 = o["har"][i, 0, :, 1], o["har"][i, 0, :, 2]
            e1 = abs(h1[2] - h1[1]) / 2
            fl.append((A, e1, abs(h2[0]), abs(h2[1] + h2[2]) / 2))
            print("model    clock %.2f: 1-THz density at the end %.4f, 2-THz density middle %.6f, end %.6f ; 2-THz over the square of the 1-THz: middle %.3f, end %.3f" % (*fl[-1], fl[-1][2] / e1 ** 2, fl[-1][3] / e1 ** 2), flush=True)
        kin = {}
        for tee in (0.083009, 0.0083, 0.83):
            for s in ((0.86, 0.88, 0.90, 1.0) if tee == 0.083009 else (0.88,)):
                a = k2.Arms([dict(si=0.0, so=0.0, A=A) for A in AA], MAIN, scale=s, tee=tee, dx=4.0 if tee > 0.02 else 3.0)
                if tee < 0.02:
                    a.dt = min(a.dt, 0.6 * tee)
                r = a.run()
                rows = []
                for i, A in enumerate(AA):
                    e1 = abs(r["h1"][i, 2])
                    rows.append((A, e1, abs(r["h2"][i, 0]), abs(r["h2"][i, 1])))
                    print("kinetic  collisions %.4f ps, lengths x %.2f, clock %.2f: 1-THz density at the end %.4f, 2-THz density middle %.6f, end %.6f ; over the square: middle %.3f, end %.3f" % (
                        tee, s, *rows[-1], rows[-1][2] / e1 ** 2, rows[-1][3] / e1 ** 2), flush=True)
                kin["%.4f x %.2f" % (tee, s)] = rows
                json.dump(dict(model=fl, kinetic=kin), open(os.path.join(HERE, "p1_strong_sh.json"), "w"), indent=1)
        print("time %.0f s" % (time.time() - T0))
