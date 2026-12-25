# -*- coding: utf-8 -*-
"""Full test of one candidate cell of a search file.  usage: candidate.py <search tag> <island> <name of the output>
1. grid: rate of the odd wave on 126, 168 and 210 cells (the search used 84)
2. all pump voltages times s: rate, speed, lowest density; onset s0; largest s inside the design limit and inside the ceiling
3. contacts c50 and c220, friction time 0.40 ps, form P, at the search's voltages
4. slot: pump in the window of the plan, odd input of +v and of -v on SoR/SoL (form V), eight phases of the input: wave at the read ends, gain = |wave| / v, sum of the two outputs / difference"""
import os
import sys

import torch

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from onset import *

torch.set_num_threads(1)


def scaled(row, s):
    return dict(row, dr=[(e, k, a * s, ph, env) for e, k, a, ph, env in row["dr"]])


def read(ts, y, tend):
    T0, w0 = 1 / F0, 2 * math.pi * F0
    k = (ts >= tend - T0) & (ts < tend)
    return 2j * (y[k] * np.exp(-1j * w0 * ts[k])[:, None]).mean(0)


def slot_run(row, vs, phs, m, reads=(38.864, 42.864), dt_factor=1.2):
    """one slot from rest; pump and input inside the same window.  returns [read, v, phase] complex odd waves, largest speed, lowest density"""
    rows = []
    for v in vs:
        for ph in phs:
            rows.append(dict(row, dr=[(e, k, a, p, "win") for e, k, a, p, _ in row["dr"]] + [("SoR", 1, v, ph, "win"), ("SoL", 1, -v, ph, "win")]))
    c = Run("mirror", rows, m, envs={"win": lambda t: window(t, 1)}, dt_factor=dt_factor)
    r = c.go(12, keep=True)
    y = 0.5 * (r["raw"]["R"] - r["raw"]["L"])
    Z = np.array([read(r["ts"], y, e).reshape(len(vs), len(phs)) for e in reads])
    return Z, float(r["umax"].max()), float(r["hmin"].min())


if __name__ == "__main__":
    tag, isl, name = sys.argv[1:4]
    S = json.load(open(os.path.join(HERE, "search_%s.json" % tag)))["best"][isl]
    row = S["row"]
    row["dr"] = [tuple(d) for d in row["dr"]]
    row["stack"], row["len"] = tuple(row["stack"]), tuple(row["len"])
    row.pop("island", None)
    out = dict(source="search_%s.json, %s" % (tag, isl), row=row, search=S["result"])
    print("cell: stack %s nm, lengths %s nm, voltages %s" % ("/".join("%.2f" % v for v in row["stack"]), "/".join("%.1f" % v for v in row["len"]), "; ".join("%s %d THz %.4f at %.1f deg" % (e, k, a, ph) for e, k, a, ph, _ in row["dr"])))
    out["free"] = free_waves("mirror", row, 3)
    print("free waves:", "  ".join("%s%.3f (%.3f)" % (x["parity"], x["f"], x["decay"]) for x in out["free"]))
    out["grid"] = []
    for m in (2, 3, 4, 5):
        r = grow([row], m, nper=18, dt_factor=1.2)[0]
        out["grid"].append(dict(m=m, **r))
        print("grid %3d cells: rate %+.4f (spread %.4f), speed %.4f, hmin %.3f" % (42 * m, r["rate"], r["spread"], r["urun"], r["hmin"]), flush=True)
    ss = [0.0, 0.2, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0, 1.1, 1.2, 1.35]
    variants = [("none 0.85 V", {}), ("c50 0.85 V", CON["c50"]), ("c220 0.85 V", CON["c220"]), ("none 0.40 V", dict(tau=TAU * 0.40 / 0.85)), ("none 0.85 P", dict(form="P"))]
    rows = [dict(scaled(row, s), s=s, var=k, **v) if k != "none 0.85 P" else dict(scaled(row, s), s=s, var=k, form="P") for k, v in variants for s in ss] if False else []
    for k, v in variants:
        for s in ss:
            w = scaled(row, s)
            w.update(v)
            w.update(s=s, var=k)
            rows.append(w)
    o = grow(rows, 3, nper=18, dt_factor=1.2)
    out["scan"] = [dict(var=w["var"], s=w["s"], **r) for w, r in zip(rows, o)]
    for k, _ in variants:
        q = [r for r in out["scan"] if r["var"] == k and not r["dead"]]
        x = zero([r["s"] for r in q], [r["rate"] for r in q])
        ins = max(q, key=lambda r: r["rate"] if r["urun"] <= CEIL else -9)
        print("%-12s onset at %s x the voltages%s; best inside the ceiling %+.3f at %.2f x (speed %.3f) | %s" % (k, "%.3f" % x if x else "no", " (speed %.3f)" % at([r["s"] for r in q], [r["urun"] for r in q], x) if x else "",
              ins["rate"], ins["s"], ins["urun"], " ".join("%.1f:%+.2f" % (r["s"], r["rate"]) for r in q)), flush=True)
    vs, phs = [0.01, -0.01], list(range(0, 180, 22)) if False else [22.5 * i for i in range(8)]
    out["slot"] = []
    for s in (0.0, 1.0):
        Z, u, h = slot_run(scaled(row, s), vs, phs, 3)
        for j, e in enumerate((38.864, 42.864)):
            g = np.abs(Z[j, 0]) / 0.01
            asym = np.abs(Z[j, 0] + Z[j, 1]) / np.abs(Z[j, 0] - Z[j, 1])
            out["slot"].append(dict(s=s, read=e, gain=[float(v) for v in g], asym=float(asym.max()), u=u, hmin=h))
            print("slot, voltages x %.1f, read end %.1f: |wave|/input against the phase of the input: %s; largest |Z(+)+Z(-)|/|Z(+)-Z(-)| %.3f; speed %.3f" % (s, e, " ".join("%.2f" % v for v in g), asym.max(), u), flush=True)
    json.dump(out, open(os.path.join(HERE, name + ".json"), "w"), indent=1)
