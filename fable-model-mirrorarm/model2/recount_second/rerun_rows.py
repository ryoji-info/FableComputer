# -*- coding: utf-8 -*-
"""Step 4, proof of the labels: sample rows are run again on the processor with the driver's module (second\\cell3.py, array version), but built from the plan's and the design file's numbers,
for the first three slots (arm B: bits 0, 0, 1; arm A: 0, 0, 0).  The label is proved if the stored phasors come out again to rounding, and do not come out with another law, friction time, kappa,
smoothing, edge of K, width or seed (the controls, marked with a star).
    rerun_rows.py <job> [slots]    -> rerun_<job>.json, printed log
jobs: M220M M220M0 M220MR MC2M MC2M0 MC2MR M220G MC2G A85G A85G1036 QM QG  (names ending in 0: round 1's noise; in R: round 1's model, bridge0)"""
import json, os, sys, time
import numpy as np
import torch
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "second"))
import cell3 as C
from second_reading import everything, BASE, HERE, PAIRS_AB, READ_ENDS, SLOT

torch.set_num_threads(2); torch.set_grad_enabled(False); JOB = sys.argv[1]; NS = int(sys.argv[2]) if len(sys.argv) > 2 else 3
J = lambda *p: json.load(open(os.path.join(*p), encoding="utf-8")); PV = J(BASE, "common", "plan2_values.json"); DF = J(BASE, "design", "design_choice2.json"); ARM = dict({k: PV["arms"][k] for k in ("M220", "MC2")}, A85=next(a for a in DF["arms"] if a["name"] == "A85"))
T85, T40 = 3.4359, 1.6169; D = everything("b_rows" if JOB[0] == "Q" else "rows")


def bits(arm):
    return [p["AB".index(arm)] for p in PAIRS_AB]


def mirror_row(a, law, tau, clock, arm, W=None, seed=None, kappa=0.45, carry=True, sigma=15.0, **_):
    L = ARM[a]["levels"]; return C.row({g: [L["bit%d" % b][g] for b in bits(arm)] for g in ("Si", "SoL", "SoR")}, [("TL", 1, -clock), ("TR", 1, clock)], "V", law=law, tau=tau, gc=ARM[a]["contact"]["g_c"], lc=ARM[a]["contact"]["l_c_nm"], kappa=kappa, carry=carry, W=W, seed=seed, sigma=sigma)


def quarter_row(law, clock, J_, arm, W=None, seed=None, tau=T85, sigma=15.0, **_):
    return C.row({"Ss": [(-0.20, 0.40)[b] for b in bits(arm)]}, [("T", 1, clock)], "P", law=law, tau=tau, J=J_, W=W, seed=seed, sigma=sigma)


L = []                                                                      # (label, stored row or None, the row to run, what is changed)


def add(set_, what, scale, clock, pair, arm, **change):
    """a stored row again, as the plan has it; with change: a control that must NOT give the stored phasors"""
    r = D[set_, what, float(scale), float(clock), pair, arm]; law = set_.split("-")[-2] if set_[0] != "P" else set_[-1]; tau = T40 if set_.endswith("-40") else T85
    v = dict(W=None if not scale else 0.686 / scale ** 2, seed=r["seed"], tau=tau); v.update({"kappa1": dict(kappa=1.0), "r1noise": dict(sigma=0.0), "bridge0": dict(kappa=0.0, carry=False, sigma=0.0), "bridge1": dict(kappa=0.0, carry=False), "bridge3": dict(kappa=1.0)}.get(what, {})); v.update(change); c = v.pop("clock", clock)
    a = {"M220": "M220", "MC2": "MC2", "A85": "A85", "A40": "A85"}.get(set_.split("-")[0]); jd = 0.05975 if set_.startswith("P6D") else 0.0; jd = v.pop("J_", jd); v.pop("law", None)
    L.append(("%s %s x%g %.3f pair %d %s" % (set_, what, scale, clock, pair, arm), r, mirror_row(a, LAW, clock=c, arm=arm, **v) if a else quarter_row(LAW, c, jd, arm, **v), ", ".join("%s = %s" % x for x in change.items()) + ("" if LAW == law else (", " if change else "") + "law " + LAW)))


LAW = "G" if JOB.rstrip("0R1036").endswith("G") or JOB.startswith(("M220G", "MC2G", "A85G")) else "M"; ce, m, ke = 1, None, 10.0
if JOB in ("M220M", "MC2M"):
    s, g, n0, o = ("M220-M-85", "M220", 0.14, 0.10) if JOB == "M220M" else ("MC2-M-85", "MC2", 0.13, 0.15); G2 = {"M220": "M220-G-85", "MC2": "MC2-G-85"}[g]; cg = {"M220": 0.14, "MC2": 0.13}[g]
    for x in (("tune", 0, n0, 0, "A"), ("tune", 0, n0, 0, "B"), ("tune", 0, o, 0, "B"), ("tune", 1, n0, 3, "B"), ("tune", 1, o, 7, "A"), ("test", 1, n0, 0, "B"), ("test", 1, n0, 63, "A"), ("test", 2, n0, 0, "B"), ("test", 2, n0, 41, "B"), ("bridge1", 0, n0, 0, "B"), ("bridge2", 0, n0, 0, "B"), ("bridge3", 0, n0, 0, "B")): add(s, *x)
    if JOB == "MC2M": add(s, "test", 1, 0.15, 5, "B"); add(s, "test", 1, 0.15, 60, "B"); add(s, "test", 2, 0.15, 33, "B")
    add(s, "tune", 0, n0, 0, "B", tau=T40); add(s, "tune", 0, n0, 0, "B", kappa=0.0); add(s, "tune", 0, n0, 0, "B", kappa=0.45, carry=False); add(s, "test", 1, n0, 0, "B", W=0.1715); add(s, "test", 1, n0, 0, "B", seed=1); add(G2, "tune", 0, cg, 0, "B")          # the last one: a row of law G run with law M
    if JOB == "MC2M": add("MC2-G-40", "tune", 0, 0.15, 0, "B")
elif JOB in ("M220M0", "MC2M0"):
    s, n0 = ("M220-M-85", 0.14) if JOB == "M220M0" else ("MC2-M-85", 0.13); add(s, "r1noise", 1, n0, 0, "B"); add(s, "r1noise", 1, n0, 63, "A"); add(s, "r1noise", 0, n0, 0, "B"); add(s, "test", 1, n0, 0, "B", sigma=0.0); add(s, "tune", 1, n0, 3, "B", sigma=0.0)
elif JOB in ("M220MR", "MC2MR"):
    s, n0 = ("M220-M-85", 0.14) if JOB == "M220MR" else ("MC2-M-85", 0.13); ke = 0.0; add(s, "bridge0", 0, n0, 0, "B"); add(s, "bridge1", 0, n0, 0, "B")
elif JOB == "M220G":
    s = "M220-G-85"
    for c in (0.10, 0.14, 0.18, 0.22, 0.26): add(s, "tune", 0, c, 0, "B")
    for x in (("tune", 1, 0.14, 2, "B"), ("tune", 1, 0.22, 3, "A"), ("tune", 1, 0.26, 0, "A"), ("tune", 1, 0.26, 6, "B"), ("test", 1, 0.14, 0, "B"), ("test", 1, 0.14, 63, "B"), ("test", 2, 0.14, 0, "B"), ("test", 2, 0.14, 63, "A")): add(s, *x)
    add(s, "tune", 0, 0.14, 0, "B", tau=T40); add(s, "tune", 0, 0.14, 0, "B", kappa=0.0); add(s, "tune", 0, 0.14, 0, "B", kappa=1.0); add("M220-M-85", "tune", 0, 0.14, 0, "B")
elif JOB == "MC2G":
    for s, n0, cc in (("MC2-G-85", 0.19, (0.13, 0.15, 0.17, 0.19, 0.21)), ("MC2-G-40", 0.27, (0.15, 0.19, 0.23, 0.27, 0.31))):
        for c in cc: add(s, "tune", 0, c, 0, "B")
        for x in (("tune", 1, n0, 1, "B"), ("test", 1, n0, 0, "B"), ("test", 1, n0, 63, "B"), ("test", 2, n0, 0, "B"), ("test", 2, n0, 63, "A")): add(s, *x)
        add(s, "tune", 0, n0, 0, "B", kappa=0.0); add(s, "tune", 0, n0, 0, "B", kappa=1.0); add(s, "tune", 0, n0, 0, "B", tau=T40 if s.endswith("85") else T85)
    add("MC2-M-85", "tune", 0, 0.13, 0, "B")
elif JOB == "A85G":
    for s, n0, cc in (("A85-G-85", 0.185, (0.125, 0.145, 0.165, 0.185, 0.2)), ("A40-G-40", 0.255, (0.165, 0.195, 0.225, 0.255, 0.275))):
        for c in cc: add(s, "tune", 0, c, 0, "B")
        for x in (("tune", 1, n0, 1, "B"), ("test", 1, n0, 0, "B"), ("test", 1, n0, 63, "B"), ("test", 2, n0, 0, "B"), ("test", 2, n0, 63, "A")): add(s, *x)
        add(s, "tune", 0, n0, 0, "B", kappa=0.0); add(s, "tune", 0, n0, 0, "B", tau=T40 if s.endswith("85") else T85)
    add("A85-G-85", "kappa1", 0, 0.185, 0, "B"); add("A85-G-85", "kappa1", 1, 0.185, 0, "B"); add("A85-G-85", "kappa1", 1, 0.185, 63, "B"); add("A85-G-85", "kappa1", 1, 0.185, 0, "B", kappa=0.45)
elif JOB == "A85G1036":
    ce, m = 2, 3502; s = "A85-G-85"; add(s, "finetune", 0, 0.185, 0, "B"); add(s, "finetune", 1, 0.185, 4, "B"); add(s, "finetest", 1, 0.185, 0, "B"); add(s, "finetest", 1, 0.185, 63, "A")
elif JOB in ("QM", "QG"):
    x = JOB[1]; y = "G" if x == "M" else "M"
    for d, c in (("N", 0.12), ("D", 0.06)):
        s = "P6%s-%s" % (d, x)
        for q in (("tune", 0, c, 0, "A"), ("tune", 0, c, 0, "B"), ("tune", 1, c, 4, "B"), ("test", 1, c, 0, "B"), ("test", 1, c, 63, "B")): add(s, *q)
        add(s, "tune", 0, c, 0, "B", tau=T40); add("P6%s-%s" % (d, y), "tune", 0, c, 0, "B")
    add("P6D-" + x, "tune", 0, 0.06, 0, "B", J_=0.0); add("P6D-" + x, "tune", 0, 0.06, 0, "B", J_=0.0596)
lengths = None
if JOB[0] == "Q":
    g = C.quarter(240, (136.056, 85.290, 136.056), k_edge=ke)
else:
    a = JOB[:4] if JOB[:4] == "M220" else JOB[:3]; l = ARM[a]["lengths_nm"]; lengths = (l["inner_S"], l["gap"], l["outer_S"]); g = C.mirror({"M220": 480, "MC2": 558, "A85": 518}[a] * ce, lengths, k_edge=ke)
t0 = time.time(); k = C.Cell3(g, [r for _, _, r, _ in L], m=m); print("%s  %s: %d rows, %d cells, law %s, m %d (needed %d), %d slots" % (time.strftime("%H:%M:%S"), JOB, len(L), g.n, LAW, k.T.m, k.T.m_need, NS), flush=True)
o = k.run(NS * SLOT - 0.5, lambda *a: print(*a, flush=True)); z = C.reads(o, k.T, 17, names=("y",), slots=range(NS))["y"]; tl = C.lost_at(o); um, lo = C.extremes(o, tl); rep = []
np.savez_compressed(os.path.join(HERE, "rerun_%s_record.npz" % JOB), t=o["t"], dt=o["dt"], ar=o["ar"], br=o["br"], al=o["al"], bl=o["bl"], hw=k.T.hw, kw=k.T.kw, sw=k.T.sw, use=k.T.use, y_module=z, labels=[x[0] + " | " + x[3] for x in L])
c = lambda v: np.array([[[np.nan if q is None else q for q in p] for p in s] for s in v], float) @ np.array([1, 1j]); ends = np.arange(NS)[:, None] * SLOT + np.array(READ_ENDS)[None]
for i, (lab, r, _, ch) in enumerate(L):
    R, Q = c(r["Z_ends"]["right"])[:NS], c(r["Z_ends"]["left"])[:NS]; stop = min(tl[i], r["lost_at"] if r["lost"] else np.inf); use = ends < stop; dr = np.abs(z[i, :NS, :, 0] - R)[use]; dl = np.abs(z[i, :NS, :, 1] - Q)[use] if JOB[0] != "Q" else dr
    x = dict(row=lab, control=ch, phasors=int(use.sum()) * (1 if JOB[0] == "Q" else 2), largest=float(max(dr.max(), dl.max())) if use.any() else None, typical=float(np.sqrt(np.mean(np.concatenate([dr, dl]) ** 2))) if use.any() else None, lost_here=None if not np.isfinite(tl[i]) else float(tl[i]), lost_stored=r["lost_at"])
    us = [v for v in r["umax_slots"][:NS - 1]]; sl = np.minimum(((o["t"] - 0.5 * C.BLK * o["dt"]) // SLOT).astype(int), NS); v_ = [abs(np.nanmax(o["umax"][sl == s, i]) - us[s]) for s in range(NS - 1) if us[s] is not None and (s + 1) * SLOT < stop]; x["speed"] = float(max(v_)) if v_ else None
    rep.append(x); print("%s %-44s %-28s %3d phasors, largest difference %s, root mean square %s; largest speed per slot differs by %s%s" % ("*" if ch else " ", lab, ch, x["phasors"], "-" if x["largest"] is None else "%.1e" % x["largest"], "-" if x["typical"] is None else "%.1e" % x["typical"], "-" if x["speed"] is None else "%.1e" % x["speed"], "" if x["lost_here"] is None and x["lost_stored"] is None else "; lost here at %s, stored %s" % (x["lost_here"], x["lost_stored"])))
json.dump(dict(job=JOB, slots=NS, cells=g.n, law=LAW, rows=rep, finished=time.strftime("%Y-%m-%d %H:%M:%S")), open(os.path.join(HERE, "rerun_%s.json" % JOB), "w", encoding="utf-8"), indent=1); a = [x["largest"] for x in rep if not x["control"] and x["largest"] is not None]; b = [x["largest"] for x in rep if x["control"] and x["largest"] is not None]
print("%s  %s: largest difference of the rows run as labelled %.1e; smallest of the controls %s; %.0f s" % (time.strftime("%H:%M:%S"), JOB, max(a), "%.1e" % min(b) if b else "-", time.time() - t0))
