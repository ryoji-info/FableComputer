# -*- coding: utf-8 -*-
"""VA: table of a circuit file under VA's READ RULE (READ_RULE.txt, fixed 06:20:10 UTC before any circuit output).
usage: va_tab.py va_circ_<tag>.json [-v]
 - if the file holds a noise-free plain row (kind 'ref') and its tag starts with A_n0 / D_n0, the axis phi and L1 are
   computed from it (first 8 slots: phi = arg sum b_k Z_s,k ; L1 = median |L| of c1) and saved to
   va_axis_<cell>_p<depth>_<sch><nc>.json (never overwritten);
 - every circuit is read with the axis file of its depth (the circuit's p; gated cells' depth) on the same grid.
Writes va_circ_<tag>_tab.json."""
import sys, os, json, math
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
UC = 0.429
d = json.load(open(sys.argv[1]))
verbose = "-v" in sys.argv
cfg = d["cfg"]; S = d["S"]; ns = cfg["nslots"]
cellk = cfg.get("cell", "222"); grid = "%s%d" % (cfg.get("sch", "RM"), cfg.get("nc", 240))
axf = lambda p: os.path.join(HERE, "va_axis_%s_p%.6f_%s.json" % (cellk, p, grid))
rows = d["rows"]


def Zs(r):
    return np.array([complex(*s["zh"]) if s else complex("nan") for s in r["slots"]])


# ---- axis from the plain row (designated runs only)
for ci, C in enumerate(cfg["circuits"]):
    if C.get("kind") == "ref" and not C.get("noise") and (cfg["tag"].startswith("A_n0") or cfg["tag"].startswith("D_n0")):
        by = {r["name"]: r for r in rows if r["ci"] == ci}
        b = np.array(by["s"]["bits"][:8], float)
        z = Zs(by["s"])[:8]
        phi = float(np.angle(np.sum(b * z)))
        L1 = float(np.median(np.abs((Zs(by["c1"])[:8] * np.exp(-1j * phi)).real)))
        f = axf(C["p"])
        if not os.path.exists(f):
            json.dump(dict(phi_rad=phi, phi_deg=math.degrees(phi), L1=L1, p=C["p"], cell=cellk, grid=grid, src=sys.argv[1]),
                      open(f, "w"), indent=1)
            print("AXIS saved", f, "phi %.2f deg L1 %.4f" % (math.degrees(phi), L1))


def lev(r, phi):
    z = Zs(r)
    L = (z * np.exp(-1j * phi)).real
    if r["bad"]:
        L[:] = np.nan
    return L


B01 = lambda x: np.where(np.asarray(x) > 0, 1, 0)
SG = lambda x: np.where(np.asarray(x) > 0, 1.0, -1.0)
res = {}
for ci, C in enumerate(cfg["circuits"]):
    rr = [r for r in rows if r["ci"] == ci]
    by = {r["name"]: r for r in rr}
    ax = json.load(open(axf(C["p"])))
    phi, L1 = ax["phi_rad"], ax["L1"]
    kind = C["kind"]
    Lv = {n: lev(by[n], phi) for n in by}
    bits = {n: np.array(by[n]["bits"], float) for n in by if by[n]["bits"] is not None}
    exp = {}
    inp = {}
    if kind == "ref":
        for n in by:
            exp[n] = bits["s"]
        inp = dict(s=B01(bits["s"]))
    elif kind == "HA":
        a = B01(bits["a"]); b = B01(bits["b"])
        inp = dict(a=a, b=b)
        A = SG(a & b); X = SG(a ^ b); O = SG(a | b)
        exp = dict(a=bits["a"], b=bits["b"], T=bits["T"], F=bits["F"], F2=bits["F2"], AND=A, OR=O, XOR=X, c2=A, c3=A, s3=X, s4=X)
    elif kind == "PG":
        a = B01(bits["a"]); b = B01(bits["b"]); P = B01(bits["P"])
        inp = dict(a=a, b=b, P=P)
        G = SG(np.where(P == 1, a | b, a & b))
        exp = dict(a=bits["a"], b=bits["b"], P=bits["P"], G=G, f2=G, f3=G)
    elif kind == "ACC":
        bq = np.array(C["bseq"], int); a0 = C["a0"]
        ak = [a0]
        for k in range(ns):
            ak.append(ak[-1] ^ bq[k])
        ak = np.array(ak)
        inp = dict(b=bq, a=ak[:ns])
        exp = dict(L=SG(ak[:ns]), b=bits["b"], T=bits["T"], F=bits["F"], F2=bits["F2"], AND=SG(ak[:ns] & bq), OR=SG(ak[:ns] | bq),
                   XOR=SG(ak[1:]), x3=SG(ak[1:]))
    elif kind == "LATCH":
        inp = dict(a=np.full(ns, C["a0"]))
        exp = dict(L=SG(np.full(ns, C["a0"])))
    o = dict(label=C["label"], kind=kind, p=C["p"], noise=C.get("noise", 0), phi_deg=math.degrees(phi), L1=L1, cells={}, wrong_list=[])
    umx = -1; where = None
    for r in rr:
        n = r["name"]; L = Lv[n]; e = exp[n]
        okv = np.isfinite(L) & (L != 0) & (np.sign(L) == e)
        wrong = int(np.sum(~okv))
        cl = L * e
        c = dict(level=r["level"], L=L.tolist(), Lu=(L / L1).tolist(), exp=e.tolist(), wrong=wrong, n=ns, umax=r["umax_run"], bad=r["bad"],
                 min_correct_u=float(np.nanmin(cl) / L1) if np.any(np.isfinite(cl)) else None,
                 med_abs_u=float(np.nanmedian(np.abs(L)) / L1) if np.any(np.isfinite(L)) else None)
        for k in np.where(~okv)[0]:
            o["wrong_list"].append(dict(cell=n, level=r["level"], slot=int(k), L_u=float(L[k] / L1) if np.isfinite(L[k]) else None,
                                        inputs={m_: int(v[k]) for m_, v in inp.items()},
                                        inputs_before={m_: int(v[k - 1]) for m_, v in inp.items()} if k > 0 else None))
        if kind == "ACC" and n == "L":
            # wrong updates: from the ACTUAL read of L in slot k and b_k, the read in slot k+1 must be L_k XOR b_k
            rd = B01(np.nan_to_num(L) > 0)
            upd = [int(rd[k + 1] != (rd[k] ^ bq[k])) for k in range(ns - 1)]
            c["wrong_updates"] = int(sum(upd)); c["upd_bad_slots"] = [k for k, u in enumerate(upd) if u]
        if kind in ("ACC", "LATCH") and n == "L":
            bad = np.where(~okv)[0]
            c["held_slots"] = int(bad[0]) if len(bad) else ns          # slots read correctly before the first wrong read
        o["cells"][n] = c
        if r["umax_run"] > umx:
            umx = r["umax_run"]
            k = int(math.floor((r["t_umax"] - r["off"]) / S))
            where = dict(cell=n, level=r["level"], t=r["t_umax"], slot=k)
    o.update(umax=umx, margin=UC - umx, margin_pct=100 * (UC - umx) / UC, where=where, bad=any(r["bad"] for r in rr))
    res[C["label"]] = o
    print("CIRCUIT %s (%s) p %.6f noise %.5f phi %.2f L1 %.4f | largest |u| %.4f margin %.4f (%.1f %%) cell %s lev %d slot %s%s" % (
        C["label"], kind, C["p"], C.get("noise", 0), math.degrees(phi), L1, umx, UC - umx, o["margin_pct"], where["cell"], where["level"],
        where["slot"], " BAD(non-finite)" if o["bad"] else ""))
    for n, c in o["cells"].items():
        ex = ""
        if "wrong_updates" in c:
            ex = " | wrong updates %d %s" % (c["wrong_updates"], c["upd_bad_slots"])
        if "held_slots" in c:
            ex += " | held %d slots" % c["held_slots"]
        print("   %-4s lev %d wrong %2d of %d | umax %.4f | lowest correct level %s L1 | median |L| %s L1%s" % (
            n, c["level"], c["wrong"], c["n"], c["umax"], "%+.3f" % c["min_correct_u"] if c["min_correct_u"] is not None else "-",
            "%.3f" % c["med_abs_u"] if c["med_abs_u"] is not None else "-", ex))
        if verbose:
            print("        L/L1: %s" % " ".join("%+.2f" % x for x in c["Lu"]))
            print("        exp : %s" % " ".join("%+d" % x for x in c["exp"]))
    for w in o["wrong_list"]:
        print("   WRONG %s" % json.dumps(w))
json.dump(res, open(sys.argv[1].replace(".json", "_tab.json"), "w"), indent=1)
