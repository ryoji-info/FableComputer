# -*- coding: utf-8 -*-
"""R1: the linear reference for the contact test, main cell of Part VI, clock through the top gate (reference subagent, 23 December 2026).  Writes lin_ref.json.

For the nine contacts, the levels 0, -0.20, +0.40 and the drifts 0, 0.5 and 0.7 of 0.1195:
  answer      y = h(L) - h_ref(L) per unit clock at 1 THz (complex, against the clock: the clock is sin(w0 t), y = Im(Z exp(i w0 t)), Z = answer)
  gain        20 log10 |answer with drift / answer without|, for each level and for the wave of unequal bits
  bits        angle between the answers of -0.20 and +0.40 (bit 1 against bit 0), size of their difference
  resonance   place and full width at half of the power |y|^2 against the frequency of the clock; and the free wave exp(s t) of the cell: its frequency and rate
  threshold   the drift at which the free wave stops decaying, per level (searched up to the Fermi velocity, 0.429 of the unshifted fluid speed)
Without drift all three readings of the stress condition at the source end are given ('dens', 'half', 'pres', see lin_cell.py); 'half' is what the programs do with a small wave."""
import json
import math
import os
import sys
import time

import numpy as np
from scipy.optimize import brentq, minimize_scalar

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from lin_cell import *          # noqa

LEVELS = (0.0, -0.20, 0.40)
DRIFTS = (0.0, 0.5, 0.7)
R = np.array(CONTACTS)
Zs = R / ZU
deg = lambda z: float(np.degrees(np.angle(z)))
cx = lambda v: [[float(z.real), float(z.imag)] for z in v]
key = lambda s: "%+.2f" % s
t0 = time.time()
out = dict(note="Linear reference, R1 of the reference subagent. Clock through the top gate, per unit clock. Meaning of the keys: lin_ref.py, REPORT.md", contacts_ohm_um=list(CONTACTS),
           levels=list(LEVELS), threshold_used=JTH, drift_of_threshold=list(DRIFTS), impedance_unit_ohm_um=ZU, answer={}, bits={}, gain_dB={}, resonance={}, free_wave={}, threshold={})

cells = {(f, s): Cell(s, f * JTH) for f in DRIFTS for s in LEVELS}
Y = {}
for f in DRIFTS:
    forms = ("dens", "half", "pres") if f == 0 else ("two conditions",)
    for fo in forms:
        for s in LEVELS:
            y = cells[f, s].answer(1j * W0, Zs, fo if f == 0 else "dens")[0][:, 0]
            Y[f, fo, s] = y
            out["answer"]["%.1f|%s|%s" % (f, fo, key(s))] = cx(y)
        a, b = Y[f, fo, -0.20], Y[f, fo, 0.40]
        out["bits"]["%.1f|%s" % (f, fo)] = dict(size_bit0=np.abs(a).tolist(), size_bit1=np.abs(b).tolist(), angle_deg=np.degrees(np.angle(b / a)).tolist(), unequal=np.abs(b - a).tolist())
main = {0.0: "half", 0.5: "two conditions", 0.7: "two conditions"}
for f in DRIFTS[1:]:
    g = {key(s): (20 * np.log10(np.abs(Y[f, main[f], s]) / np.abs(Y[0.0, "half", s]))).tolist() for s in LEVELS}
    D = lambda f_, fo: np.abs(Y[f_, fo, 0.40] - Y[f_, fo, -0.20])
    g["unequal bits"] = (20 * np.log10(D(f, main[f]) / D(0.0, "half"))).tolist()
    out["gain_dB"]["%.1f" % f] = g

print("answers per unit clock at 1 THz")
for f in DRIFTS:
    for fo in (("half", "dens", "pres") if f == 0 else ("two conditions",)):
        b = out["bits"]["%.1f|%s" % (f, fo)]
        print(" drift %.1f of the threshold, %s" % (f, fo))
        for i, r in enumerate(R):
            print("   R %5.1f  level 0: %7.4f at %7.2f deg | bit 0 %7.4f at %7.2f | bit 1 %7.4f at %7.2f | angle %6.2f, unequal bits %7.4f (%.3f of R = 0)" % (
                r, abs(Y[f, fo, 0.0][i]), deg(Y[f, fo, 0.0][i]), abs(Y[f, fo, -0.2][i]), deg(Y[f, fo, -0.2][i]), abs(Y[f, fo, 0.4][i]), deg(Y[f, fo, 0.4][i]), b["angle_deg"][i], b["unequal"][i], b["unequal"][i] / b["unequal"][0]))
print("drift gain in dB (against no drift, 'half'): level 0, -0.20, +0.40, wave for unequal bits")
for f in DRIFTS[1:]:
    g = out["gain_dB"]["%.1f" % f]
    for i, r in enumerate(R):
        print("   %.1f  R %5.1f: %+6.2f %+6.2f %+6.2f | %+6.2f" % (f, r, g["+0.00"][i], g["-0.20"][i], g["+0.40"][i], g["unequal bits"][i]))
json.dump(out, open(os.path.join(HERE, "lin_ref.json"), "w"), indent=1)
print("   %.0f s" % (time.time() - t0), flush=True)

# ---- resonance: |y|^2 against the frequency of the clock, all contacts at once on a grid, then refined
print("resonance: peak of |y| (THz), its size, full width at half power (THz), Q = peak / width | free wave: frequency (THz), rate (1/unit of time), width -rate/pi (THz)")
fr = np.r_[np.arange(0.05, 0.4, 0.05), np.arange(0.4, 1.6, 0.02), np.arange(1.6, 2.41, 0.05)]
for f in DRIFTS:
    for s in LEVELS:
        c = cells[f, s]
        fo = "half" if f == 0 else "dens"
        P = np.array([np.abs(c.answer(1j * W0 * x, Zs, fo)[0][:, 0]) ** 2 for x in fr])
        rec, fw = [], []
        s0 = complex(-0.2 * (1 - f), W0 * 0.98)
        for i, r in enumerate(R):
            pw = lambda x: float(np.abs(c.answer(1j * W0 * x, Zs[i], fo)[0][0, 0]) ** 2)
            j = int(np.argmax(P[:, i]))
            a, b = fr[max(j - 1, 0)], fr[min(j + 1, len(fr) - 1)]
            m = minimize_scalar(lambda x: -pw(x), bounds=(a, b), method="bounded", options=dict(xatol=1e-5))
            x, p = float(m.x), -float(m.fun)
            half = P[:, i] - p / 2
            lo = [k for k in range(j) if half[k] < 0 <= half[k + 1]]
            hi = [k for k in range(j, len(fr) - 1) if half[k] >= 0 > half[k + 1]]
            xl = brentq(lambda v: pw(v) - p / 2, fr[lo[-1]], fr[lo[-1] + 1]) if lo else None
            xh = brentq(lambda v: pw(v) - p / 2, fr[hi[0]], fr[hi[0] + 1]) if hi else None
            rec.append(dict(R=float(r), peak_THz=x, size=math.sqrt(p), lower_THz=xl, upper_THz=xh, width_THz=None if xl is None or xh is None else xh - xl))
            try:                                                     # free wave, followed from contact to contact in small steps
                for z in np.linspace(R[i - 1] / ZU if i else 0.0, Zs[i], 9 if i else 1):
                    s0 = c.mode(z, s0, fo)
                ok = abs(c.Zin(s0, fo) + Zs[i]) < 1e-6
                fw.append(dict(R=float(r), frequency_THz=s0.imag / W0, rate=s0.real, width_THz=-s0.real / math.pi / F0, found=bool(ok)))
            except Exception as e:                                   # noqa
                fw.append(dict(R=float(r), found=False, error=str(e)))
        out["resonance"]["%.1f|%s" % (f, key(s))] = rec
        out["free_wave"]["%.1f|%s" % (f, key(s))] = fw
        for a, b in zip(rec, fw):
            print("   drift %.1f level %+.2f R %5.1f: %.3f, %7.3f, %s, %s | %s" % (f, s, a["R"], a["peak_THz"], a["size"], "%.3f" % a["width_THz"] if a["width_THz"] else "none", "%.2f" % (a["peak_THz"] / a["width_THz"]) if a["width_THz"] else "-",
                                                                                "%.3f, %+.4f, %.3f" % (b["frequency_THz"], b["rate"], b["width_THz"]) if b.get("found") else "not found"))
        json.dump(out, open(os.path.join(HERE, "lin_ref.json"), "w"), indent=1)
print("   %.0f s" % (time.time() - t0), flush=True)

# ---- threshold: at the drift J a wave exp(i w t) keeps itself up if Zin(i w) = - Zs, so for each J the largest contact it can bear is - Re Zin where Im Zin = 0
print("threshold: drift current at which the fundamental stops decaying, in units of the Fermi velocity (fluid speed over the unshifted part), and its frequency")


def bears(c, w0):
    """- Re Zin at the frequency next to w0 where Im Zin = 0 (the fundamental); returns (contact in model units, w)"""
    g = lambda w: c.Zin(1j * w).imag
    ws = np.linspace(0.25 * W0, 1.35 * W0, 45)
    v = np.array([c.Zin(1j * w) for w in ws])
    best = None
    for a, b, va, vb in zip(ws[:-1], ws[1:], v[:-1], v[1:]):
        if va.imag * vb.imag < 0 and abs(va.imag) + abs(vb.imag) < 3:
            w = brentq(g, a, b, xtol=1e-10)
            z = -c.Zin(1j * w).real
            if best is None or abs(w - w0) < abs(best[1] - w0):
                best = (z, w)
    return best


for s in LEVELS:
    tab, w = [], W0
    for q in np.arange(0.20, 0.981, 0.02):
        J = q * 1 / (SU / VF)                                        # fluid speed q vF over the unshifted part (h_s = 1)
        b = bears(Cell(s, J, 14), w)
        if b:
            tab.append((q, b[0], b[1]))
            w = b[1]
    tab = np.array(tab)
    th = []
    for r, z in zip(R, Zs):
        k = [i for i in range(len(tab) - 1) if tab[i, 1] < z <= tab[i + 1, 1]] or ([] if z > 0 else [i for i in range(len(tab) - 1) if tab[i, 1] < 0 <= tab[i + 1, 1]])
        if not k:
            th.append(dict(R=float(r), of_vF=None, J=None, THz=None))
            continue
        i = k[0]
        fq = lambda q: bears(Cell(s, q / (SU / VF), 14), tab[i, 2])[0] - z
        q = brentq(fq, tab[i, 0], tab[i + 1, 0], xtol=1e-7)
        th.append(dict(R=float(r), of_vF=float(q), J=float(q / (SU / VF)), THz=float(bears(Cell(s, q / (SU / VF), 14), tab[i, 2])[1] / W0)))
    out["threshold"][key(s)] = th
    out["threshold"][key(s) + "|largest contact borne"] = [dict(of_vF=float(a), ohm_um=float(b * ZU), THz=float(c_ / W0)) for a, b, c_ in tab]
    print("   level %+.2f: " % s + "; ".join("R %.1f: %s" % (x["R"], "none below 0.98 vF" if x["J"] is None else "%.4f vF (J %.5f) at %.3f THz" % (x["of_vF"], x["J"], x["THz"])) for x in th), " %.0f s" % (time.time() - t0), flush=True)
    json.dump(out, open(os.path.join(HERE, "lin_ref.json"), "w"), indent=1)
print("written, %.0f s" % (time.time() - t0))
