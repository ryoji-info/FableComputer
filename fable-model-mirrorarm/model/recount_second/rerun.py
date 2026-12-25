# -*- coding: utf-8 -*-
"""Step 4, third part: some rows run once more on the PROCESSOR (first three slots only) with the driver's module cell2b.py, but built here from the numbers of PLAN.md, plan_values.json and
mirror\\design_choice.json, not from the driver's list of sets.  If a stored row used another contact, form, level, electrode, width or seed, its phasors cannot come out again.
usage: rerun.py quarter | M0 | MC1 | MC2      writes rerun_<job>.json and prints the comparison with the stored rows.  Beside it "other" rows: the same cell with one thing changed, without noise,
to see how far away the nearest wrong cell would be.  Nothing is written outside this folder."""
import json, math, os, sys, time

import numpy as np
import torch

torch.set_num_threads(2); torch.set_grad_enabled(False)
H = os.path.dirname(os.path.abspath(__file__)); MOD = os.path.join(H, "..")
sys.path.insert(0, os.path.join(MOD, "second")); sys.path.insert(0, H)
import cell2b as B                                                          # the driver's module, imported only for this step
import rowsio as IO

M = B.M; JOB = sys.argv[1]; NS = 3; t0 = time.time()
PV = json.load(open(os.path.join(MOD, "common", "plan_values.json"), encoding="utf-8")); DC = {d["name"]: d for d in json.load(open(os.path.join(MOD, "mirror", "design_choice.json"), encoding="utf-8"))["designs"]}
BITS = dict(A=[0, 0, 0], B=[0, 0, 1])                                       # Part VI, Section 6.1, slots 0 to 2 of arm A and arm B
b0, b1 = PV["bit_levels"]["bit0"], PV["bit_levels"]["bit1"]; Wth = 0.686
ROWS = {(r["set"], r["what"], r["scale"], r["clock"], r["pair"], r["arm"]): r for r in IO.load_all()}


def plan_row(s, clock, arm, W=None, seed=None, **ch):
    """a row of set s from the plan's numbers; ch: one thing changed"""
    bits = BITS[arm]; form = ch.get("form")
    if s[0] == "Q":
        R = dict(QB0=0.0, QB150=150.0, QV150=150.0)[s.rstrip("p")]; f = "V" if s.startswith("QV") else "P"
        return M.row({"Ss": [(b0, b1)[b] for b in bits]}, [("T", 1, clock)], form or f, R=ch.get("R", R), W=W, seed=seed, end=ch.get("end", "pressure" if s.endswith("p") else "density"))
    if s in ("M50", "M220"):
        v = PV["contact_mirror"]["variants"][ch.get("contact", "c50" if s == "M50" else "c220")]; lev = {"Si": [(b0, b1)[b] for b in bits]}
        gc, lc = v["g_c"], float(v["l_c_nm"]); own = 169.75 * 2 * lc / 1000 / (150 * 0.686); assert abs(gc - own) < 1e-4, (gc, own)
    else:
        d = DC[s]; lev = {g: [d["levels"]["bit%d" % b][g] for b in bits] for g in ("Si", "SoL", "SoR")}; gc, lc = d["contact"]["g_c"], d["contact"]["l_c_nm"]; assert abs(gc - 169.75 * 2 * lc / 1000 / (150 * 0.686)) < 1e-4
        if ch.get("contact") == "none":
            gc, lc = 0.0, 0.0
    el = ch.get("electrodes", {"TL": -1.0, "TR": 1.0})
    if "levels" in ch:
        lev = ch["levels"]
    return M.row(lev, [(e, 1, a * clock) for e, a in el.items()], form or "V", gc=gc, lc=lc, W=W, seed=seed)


def early(s, n):
    """keys of rows at twice the noise that failed inside the first three slots, the first n of them"""
    return [k for k, r in sorted(ROWS.items(), key=str) if k[0] == s and k[2] == 2 and r["failed"] and r["failed_at"] < NS * IO.SLOT][:n]


if JOB == "quarter":
    geo = M.quarter(240); want = []
    for s in ("QB0", "QB150", "QV150", "QB0p", "QB150p", "QV150p"):
        c = 0.12 if s.startswith("QB0") else 0.40
        want += [(s, "tune", 0, c, 0, "A"), (s, "tune", 0, c, 0, "B"), (s, "tune", 1, c, 3, "A"), (s, "test", 1, c, 17, "B"), (s, "test", 2, c, 40, "A"), (s, "test", 2, c, 41, "B")] + ([] if c == 0.12 else [(s, "less", 0.5, c, 9, "B")]) + (early(s, 2) if c == 0.12 else [])
    other = [("QB0", 0.12, "B", dict(end="pressure")), ("QB0", 0.12, "B", dict(form="V")), ("QB0", 0.12, "B", dict(R=10.0)), ("QB150", 0.40, "B", dict(form="V")), ("QB150", 0.40, "B", dict(end="pressure")), ("QB150", 0.40, "B", dict(R=140.0)), ("QV150", 0.40, "B", dict(R=140.0))]
elif JOB == "M0":
    geo = M.mirror(480); want = []
    for s, c, c2 in (("M50", 0.10, 0.18), ("M220", 0.14, 0.06)):
        want += [(s, "tune", 0, c, 0, "A"), (s, "tune", 0, c, 0, "B"), (s, "tune", 1, c, 3, "A"), (s, "test", 1, c, 17, "B"), (s, "test", 2, c, 40, "A"), (s, "test", 2, c, 41, "B"), (s, "tune", 0, c2, 0, "B"), (s, "tune", 1, c2, 5, "A")] + early(s, 2)
    anti = {"SoL": -1.0, "SoR": 1.0}
    other = [(s, c, "B", ch) for s, c in (("M50", 0.10), ("M220", 0.14)) for ch in (dict(form="P"), dict(contact="none"), dict(contact="c220" if s == "M50" else "c50"), dict(electrodes={"TR": 1.0}), dict(electrodes={"TL": 1.0, "TR": -1.0}), dict(electrodes=anti))]
else:
    d = DC[JOB]; L = d["lengths_nm"]; geo = M.mirror(480, (L["inner_S"], L["gap"], L["outer_S"])); c = dict(MC1=0.14, MC2=0.13)[JOB]; c2 = 0.155 if JOB == "MC1" else 0.15; want = []
    if JOB == "MC1":
        import kwide as KW
        print("K of the time step (driver's kwide.py):", KW.widen(geo, [d["levels"]["bit0"], d["levels"]["bit1"]]))
    want += [(JOB, "tune", 0, c, 0, "A"), (JOB, "tune", 0, c, 0, "B"), (JOB, "tune", 1, c, 3, "A"), (JOB, "test", 1, c, 17, "B"), (JOB, "test", 2, c, 40, "A"), (JOB, "test", 2, c, 41, "B"), (JOB, "tune", 0, c2, 0, "B"), (JOB, "tune", 1, c2, 5, "A")]
    low = {g: [d["levels"]["bit%d" % b][g] for b in BITS["B"]] for g in ("Si",)}
    other = [(JOB, c, "B", dict(form="P")), (JOB, c, "B", dict(contact="none")), (JOB, c, "B", dict(electrodes={"TR": 1.0})), (JOB, c, "B", dict(electrodes={"TL": -1.0, "TR": 1.0, "SoL": -1.0, "SoR": 1.0})), (JOB, c, "B", dict(levels=low))]
want = [k for k in want if k in ROWS]
seed = lambda k: ROWS[k]["seed"]                                            # the seed is the stored one; it is shown to follow the plan of ROWS.md in check_rows.py; the width is taken from the noise scale here
rows = [plan_row(k[0], k[3], k[5], None if k[2] == 0 else Wth / k[2] ** 2, None if k[2] == 0 else seed(k)) for k in want] + [plan_row(s, c, a, **ch) for s, c, a, ch in other]
k = B.Cell2B(geo, rows, "cpu", m=1751, nslot=NS); print("%s: %d rows on %d cells, m needed %d" % (JOB, len(rows), geo.n, k.T.m_need), flush=True)
o = k.run(NS * M.SLOT + 1.0, M.log); Z = B.output(B.reads(o, k.T, NS, ("plan",))["plan"], geo); Zy = B.output(B.reads(o, k.T, NS, ("part6",))["part6"], geo); t = o["t"]; bad = ~(o["low"] > 0) | ~np.isfinite(o["ar"]); out = []; ends = np.arange(NS)[:, None] * IO.SLOT + np.array(IO.ENDS)[None, :]
pk = lambda z: [[[float(v.real), float(v.imag)] if np.isfinite(v) else None for v in s] for s in z]
for i, key in enumerate(want):
    r = ROWS[key]; z0 = IO.arm_output(r)[:NS]; tf = float(t[int(np.argmax(bad[:, i]))]) if bad[:, i].any() else None; ok = np.isfinite(z0) & np.isfinite(Z[i]) & (ends <= (tf if tf is not None else 1e9)); d = np.abs(Z[i] - z0)[ok]; st = r["failed_at"] if r["failed"] and r["failed_at"] < t[-1] else None
    w = (o["umax"][: (int(np.argmax(bad[:, i])) if tf else None) or None, i]).max(); out.append(dict(row=list(key), seed=r["seed"], compared=int(ok.sum()), largest_difference=float(d.max()) if d.size else None, failed_at=tf, failed_at_stored=st, Z=pk(Z[i])))
    print("   %-48s %2d phasors compared, largest difference %s; failed at %s (stored %s)" % (key, ok.sum(), "%.1e" % d.max() if d.size else "-", tf and "%.4f" % tf, st and "%.4f" % st), flush=True)
for i, (s, c, a, ch) in enumerate(other):
    z0 = IO.arm_output(ROWS[(s, "tune", 0, c, 0, a)])[:NS]; d = Z[len(want) + i] - z0; e = [float(np.sqrt(np.mean(np.abs(d[q]) ** 2))) for q in range(NS)]; out.append(dict(other=[s, c, a, {k: v for k, v in ch.items()}], distance_per_slot=e, Z=pk(Z[len(want) + i])))
    print("   other cell %-10s %.3f arm %s with %-60s: distance from the stored noise-free row in slots 0, 1 (bit 0), 2 (bit 1): %.4f %.4f %.4f" % (s, c, a, ch, *e), flush=True)
json.dump(dict(job=JOB, cells=geo.n, slots=NS, seconds=time.time() - t0, rows=out), open(os.path.join(H, "rerun_%s.json" % JOB), "w"), indent=1); print("%.0f s" % (time.time() - t0))
