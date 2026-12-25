# -*- coding: utf-8 -*-
"""Designs of a mirrored arm: evaluation of many at once (lane C).
design = dict(A, clock={'T': 1, 'So': r, 'Si': e}, Si=(bit0, bit1), So=(bit0, bit1), len=(a, g, o), gc, lc, form)
   T: top-gate halves in antiphase (TL -1, TR +1);  So: outer S gates in antiphase (SoL -r, SoR +r);  Si: inner S gate (one electrode, so an even drive);  Te: whole top gate with one sign (even drive);
   Soe: both outer S gates with the same sign (even drive);   So levels are the same on both sides."""
import math
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mir import *            # noqa
import lin

CONTACT = {"none": (0.0, 0.0), "c50": (0.1650, 50.0), "c220": (0.7258, 220.0)}


def row_of(d):
    c = d.get("clock", dict(T=1.0))
    t, te, so, soe = c.get("T", 0.0), c.get("Te", 0.0), c.get("So", 0.0), c.get("Soe", 0.0)
    gc, lc = CONTACT[d["contact"]] if "contact" in d else (d.get("gc", 0.0), d.get("lc", 0.0))
    return dict(A=d["A"], form=d.get("form", "V"), clock=dict(TL=-t + te, TR=t + te, SoL=-so + soe, SoR=so + soe, Si=c.get("Si", 0.0)), Si=d.get("Si", (-0.20, 0.40)), SoL=d.get("So", (0.0, 0.0)), SoR=d.get("So", (0.0, 0.0)),
                len=d.get("len", MAIN), gc=gc, lc=lc)


def sigma_batch(ds, X=20.0, n=(60, 40, 60)):
    """linear noise, rms per quadrature, 1 um, of the odd output for each design and bit [designs, 2]; coarser than lin.sigma (steps of about 0.004)"""
    x, w = lin.fgrid(X)
    s = 1j * W0 * x[None]
    nuh = NU0 / (1 + s * TEE)
    rows = [(d, b) for d in ds for b in (0, 1)]
    q, T = np.ones((len(rows), len(x)), complex), np.zeros((len(rows), len(x)), complex)
    last = None
    for p, gk in enumerate((G_S, G_G, G_S)):
        cs, hh = [], []
        for d, b in rows:
            r = row_of(d)
            ln = np.array(r["len"], float) / LU
            e = np.r_[0, np.cumsum(ln)]
            xx = np.linspace(e[p], e[p + 1], 2 * n[p] + 1)
            si, so = r["Si"][b], r["SoR"][b]
            hs = 1 + si * edge_i(xx, e[1]) + so * edge_o(xx, e[2])
            dhs = (-si * 0.5 / np.cosh((xx - e[1]) / WE) ** 2 + so * 0.5 / np.cosh((xx - e[2]) / WE) ** 2) / WE
            m = np.sqrt(hs)
            cs.append(np.array([hs, m, K_of(hs, gk), dhs / hs, dhs / (2 * m), r["gc"] * contact_p(xx, r["lc"]) if r["gc"] > 0 else 0 * xx]))
            hh.append(ln[p] / n[p])
        cs, d = np.array(cs), np.array(hh)[:, None]

        def f(i, q, T):
            hs, m, K, r, dm, G = [cs[:, k, i][:, None] for k in range(6)]
            den = s + G * m * K
            dq = (-T + nuh * q * r) / (hs * K / den + nuh)
            phi = -m * K * dq / den
            P = nuh * (dq - q * r)
            return dq, -(s + 1 / TAU) * q + phi * dm + P * dm / m, phi, P

        for k in range(n[p]):
            i = 2 * k
            a1 = f(i, q, T)
            a2 = f(i + 1, q + 0.5 * d * a1[0], T + 0.5 * d * a1[1])
            a3 = f(i + 1, q + 0.5 * d * a2[0], T + 0.5 * d * a2[1])
            a4 = f(i + 2, q + d * a3[0], T + d * a3[1])
            q = q + d / 6 * (a1[0] + 2 * a2[0] + 2 * a3[0] + a4[0])
            T = T + d / 6 * (a1[1] + 2 * a2[1] + 2 * a3[1] + a4[1])
        last = (cs, f)
    cs, f = last
    _, _, phi, P = f(-1, q, T)
    m, K = cs[:, 1, -1][:, None], cs[:, 2, -1][:, None]
    Z = (-(phi - P / m) / q).real / 2
    g = Z / np.abs(m * K + nuh * s / m) ** 2
    I = (w[None] * g * lin.w_read(x)[None]).sum(1) + g[:, -1] / (math.pi ** 2 * X)
    return np.sqrt(4 * THETA1 * F0 * I).reshape(-1, 2)


def evaluate_switch(ds, N=40, reads=(38.864, 42.864), **kw):
    """two rows per design, bit 0 then 1 and bit 1 then 0; wave for unequal bits after the change of the bit; largest speed over both slots, so also while the charge moves"""
    rows = []
    for d in ds:
        r = row_of(d)
        for a, b in ((1, 0), (0, 1)):                                      # first row ends in bit 0, second in bit 1
            rows.append(dict(r, **{k: [r[k][a], r[k][b]] for k in ("Si", "SoL", "SoR")}))
    o = run(rows, N=N, nslot=2, read_slots=(1,), reads=reads, **kw)
    sg = np.sqrt((sigma_batch(ds) ** 2).mean(1))
    out = []
    for i, d in enumerate(ds):
        z0, z1 = o["Z"][2 * i, 0, -1], o["Z"][2 * i + 1, 0, -1]
        D = float(abs(z1 - z0))
        out.append(dict(D=D, u=float(max(o["umax"][2 * i:2 * i + 2])), u0=float(o["umax"][2 * i]), u1=float(o["umax"][2 * i + 1]), uheld=float(o["uslot"][2 * i:2 * i + 2, 0].max()), s0=float(abs(z0)), s1=float(abs(z1)),
                        ang=float(np.degrees(np.angle(z1 * np.conj(z0)))), ph0=float(np.degrees(np.angle(z0))), sig=float(sg[i]), DoS=D / float(sg[i]),
                        h2=[float(abs(v)) for v in (o["har"][2 * i, 0, 0, 2], o["har"][2 * i, 0, 2, 2], o["har"][2 * i + 1, 0, 0, 2], o["har"][2 * i + 1, 0, 2, 2])], hmin=float(min(o["hmin"][2 * i:2 * i + 2])),
                        where=[float(o["umax_x_nm"][2 * i]), float(o["umax_x_nm"][2 * i + 1])]))
    return out, o


def evaluate(ds, N=50, nslot=1, noise=True, reads=READS, **kw):
    """wave for unequal bits at the best read end, largest speed, noise, 2-THz part ..."""
    o = pair([row_of(d) for d in ds], N=N, nslot=nslot, read_slots=(nslot - 1,), reads=reads, **kw)
    s = sigma_batch(ds) if noise else np.full((len(ds), 2), np.nan)
    sg = np.sqrt((s ** 2).mean(1))
    j = 1
    out = []
    for i, d in enumerate(ds):
        z0, z1 = o["z0"][i], o["z1"][i]
        out.append(dict(D=float(o["D"][i, j]), Dbest=float(np.max(o["D"][i])), jbest=int(np.argmax(o["D"][i])) if np.isfinite(o["D"][i]).all() else -1, u=float(o["u"][i]), u0=float(o["umax"][2 * i]), u1=float(o["umax"][2 * i + 1]),
                        s0=float(abs(z0[j])), s1=float(abs(z1[j])), ang=float(np.degrees(np.angle(z1[j] / z0[j]))), ph0=float(np.degrees(np.angle(z0[j]))), sig=float(sg[i]), DoS=float(o["D"][i, j] / sg[i]),
                        h2=[float(abs(v)) for v in (o["har"][2 * i, 0, 0, 2], o["har"][2 * i, 0, 2, 2], o["har"][2 * i + 1, 0, 0, 2], o["har"][2 * i + 1, 0, 2, 2])], hmin=float(min(o["hmin"][2 * i], o["hmin"][2 * i + 1])),
                        where=[float(o["umax_x_nm"][2 * i]), float(o["umax_x_nm"][2 * i + 1])]))
    return out, o


def show(name, d, r):
    c = d.get("clock", dict(T=1.0))
    return "%-22s A %.3f %-22s Si %+.2f/%+.2f So %+.2f/%+.2f len %5.1f %5.1f %5.1f gc %.3f | %.3f %.3f at %5.1f D %.4f u %.3f %.3f sig %.5f D/sig %.1f | 2f mid %.3f %.3f end %.3f %.3f" % (
        name, d["A"], " ".join("%s%+.2f" % (k, v) for k, v in c.items()), *d.get("Si", (-0.2, 0.4)), *d.get("So", (0.0, 0.0)), *d.get("len", MAIN), row_of(d)["gc"], r["s0"], r["s1"], r["ang"], r["D"], r["u0"], r["u1"], r["sig"], r["DoS"],
        r["h2"][0], r["h2"][2], r["h2"][1], r["h2"][3])
