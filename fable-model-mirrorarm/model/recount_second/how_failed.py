# -*- coding: utf-8 -*-
"""Step 4, rows that failed: HOW do they fail?  The driver says: the density of a grid cell reached zero.  Rows that fail early (stored failed_at) are run again on the processor with the driver's module; every
single step is watched.  Kept for each row: the last 60 steps before the first step in which a density is zero, negative or not a number: smallest density and its place, largest |q/h| and its place.
usage: how_failed.py quarter | quarter2 | M220 | M50 | MC     writes how_failed_<job>.json"""
import json, math, os, sys, time
import numpy as np
import torch
torch.set_num_threads(2); torch.set_grad_enabled(False)
H = os.path.dirname(os.path.abspath(__file__)); MOD = os.path.join(H, ".."); sys.path.insert(0, os.path.join(MOD, "second")); sys.path.insert(0, H)
import cell2b as B, kwide as KW, rowsio as IO
M = B.M; JOB = sys.argv[1]; t0 = time.time(); PV = json.load(open(os.path.join(MOD, "common", "plan_values.json"), encoding="utf-8")); DC = {d["name"]: d for d in json.load(open(os.path.join(MOD, "mirror", "design_choice.json"), encoding="utf-8"))["designs"]}
b0 = PV["bit_levels"]["bit0"]; b1 = PV["bit_levels"]["bit1"]; BITS = dict(A=[0, 0, 0, 0], B=[0, 0, 1, 0]); W = 0.1715; first = 0.0
F = sorted((r for r in IO.load_all() if r["failed"]), key=lambda r: r["failed_at"])
if JOB == "quarter":
    lim, sets, geo = 112.0, ("QB0", "QB0p", "QV150"), M.quarter(240)
elif JOB == "quarter2":
    first, lim, sets, geo = 112.0, 210.0, ("QB0", "QB0p"), M.quarter(240)
elif JOB in ("M220", "M50"):
    lim, sets, geo = dict(M220=58.0, M50=141.0)[JOB], (JOB,), M.mirror(480)
else:
    assert JOB == "MC"
    lim, sets = 58.0, ("MC1", "MC2"); L = DC["MC1"]["lengths_nm"]; geo = M.mirror(480, (L["inner_S"], L["gap"], L["outer_S"])); KW.widen(geo, [DC["MC1"]["levels"]["bit0"], DC["MC1"]["levels"]["bit1"]])
R = []
for s in sets:
    R += [r for r in F if r["set"] == s and first <= r["failed_at"] < lim][:6]


def make(r):
    s, c, bits = r["set"], r["clock"], BITS[r["arm"]]
    if s[0] == "Q":
        return M.row({"Ss": [(b0, b1)[b] for b in bits]}, [("T", 1, c)], "V" if s.startswith("QV") else "P", R=0.0 if s.startswith("QB0") else 150.0, W=W, seed=r["seed"], end="pressure" if s.endswith("p") else "density")
    if s in ("M220", "M50"):
        v = PV["contact_mirror"]["variants"][dict(M220="c220", M50="c50")[s]]; return M.row({"Si": [(b0, b1)[b] for b in bits]}, [("TL", 1, -c), ("TR", 1, c)], "V", gc=v["g_c"], lc=float(v["l_c_nm"]), W=W, seed=r["seed"])
    d = DC[s]; return M.row({g: [d["levels"]["bit%d" % b][g] for b in bits] for g in ("Si", "SoL", "SoR")}, [("TL", 1, -c), ("TR", 1, c)], "V", gc=d["contact"]["g_c"], lc=d["contact"]["l_c_nm"], W=W, seed=r["seed"])


k = B.Cell2B(geo, [make(r) for r in R], "cpu", m=1751, nslot=4); PK, BLK = M.PK, M.BLK; last = max(r["failed_at"] for r in R) + 0.5; nb = int(math.ceil(last / (BLK * k.dt))); s1, s2, (kp, ki, ee) = k.T.times(nb); k.noise = True
print("%s: %d rows, %d steps" % (JOB, len(R), nb * BLK), flush=True); n = geo.n; dx = geo.length / n; x0 = -geo.length / 2 if geo.mirror else 0.0; ring = []; done = {}; now = None
for i in range(nb * BLK // PK):
    c = (int(kp[i]), int(ki[i]), float(ee[i]))
    if c != now:
        k._coef(*c); now = c
    k._draw(i % (BLK // PK) == 0)
    for s in range(i * PK, (i + 1) * PK):
        k.step(float(s1[2 * s]), float(s1[2 * s + 1]), True, float(s2[2 * s]), float(s2[2 * s + 1])); h = k.h; u = (k.q / h).abs(); lo, il = h.min(1); up, iu = u.max(1); ring.append((s + 1, lo.numpy().copy(), il.numpy().copy(), up.numpy().copy(), iu.numpy().copy())); ring = ring[-60:]
        bad = ~(lo > 0) | ~torch.isfinite(k.h).all(1) | ~torch.isfinite(k.q).all(1)
        if bad.any():
            for j in np.where(bad.numpy())[0]:
                if j not in done:
                    nan = bool((~torch.isfinite(k.h[j])).any()); done[j] = dict(step=s + 1, t=(s + 1) * k.dt, nan=nan, cells_nan=int((~torch.isfinite(k.h[j])).sum()), first_bad=int(np.argmax(~(k.h[j].numpy() > 0))), trail=[(a, float(b[j]), int(c_[j]), float(d[j]), int(e[j])) for a, b, c_, d, e in ring[:-1]])
    if len(done) == len(R):
        break
out = []
for j, r in enumerate(R):
    if j not in done:
        print("%-6s pair %2d arm %s: did not fail here by %.2f (stored %.4f)" % (r["set"], r["pair"], r["arm"], last, r["failed_at"])); continue
    d = done[j]; tr = d["trail"]; place = lambda q: "%.0f nm" % (x0 + (q + 0.5) * dx); g = lambda b: next((t for t in tr if t[0] == d["step"] - b), None); a = [g(b) for b in (40, 20, 10, 5, 3, 2, 1)]
    kind = "ran out of density" if tr[-1][1] < 0.1 and not (tr[-1][2] <= 1 and not geo.mirror) else ("broke down at the source end" if not geo.mirror and (d["first_bad"] <= 2 or tr[-1][4] <= 2) else "other")
    print("%-6s pair %2d arm %s: failed at %.4f (stored, end of the record %.4f); first bad cell at %s, %s; %s" % (r["set"], r["pair"], r["arm"], d["t"], r["failed_at"], place(d["first_bad"]), "not a number in %d cells" % d["cells_nan"] if d["nan"] else "density at or below zero", kind.upper()))
    print("        steps before:         40       20       10        5        3        2        1"); print("        smallest density  " + " ".join("%8.3f" % t[1] for t in a if t) + "   at " + place(tr[-1][2])); print("        largest |q/h|     " + " ".join("%8.3f" % t[3] for t in a if t) + "   at " + place(tr[-1][4]), flush=True)
    out.append(dict(set=r["set"], pair=r["pair"], arm=r["arm"], stored=r["failed_at"], t=d["t"], nan=d["nan"], first_bad_nm=x0 + (d["first_bad"] + 0.5) * dx, kind=kind, trail=tr[-41:]))
json.dump(dict(job=JOB, rows=out, seconds=time.time() - t0), open(os.path.join(H, "how_failed_%s.json" % JOB), "w"), indent=1); print("%.0f s" % (time.time() - t0))
