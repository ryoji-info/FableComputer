# -*- coding: utf-8 -*-
"""Step 4, failed rows of the quarter cell: WHAT breaks down in the first grid cell?  The three earliest failed rows of QB0 and QB0p (noise x 2) are run again with the driver's module (processor, changed only in memory:
the two functions that make the state at x = 0 are wrapped, so that their input and output can be kept).  The density at the face x = 0 is extrapolated there from the first two cells: 1.5 h0 - 0.5 h1.
Beside them five complete test rows at the thermal noise: how near to zero does that density come in them?  writes source_end.json"""
import json, math, os, sys, time
import numpy as np
import torch
torch.set_num_threads(2); torch.set_grad_enabled(False)
H = os.path.dirname(os.path.abspath(__file__)); MOD = os.path.join(H, ".."); sys.path.insert(0, os.path.join(MOD, "second")); sys.path.insert(0, H)
import cell2b as B, rowsio as IO
M = B.M; t0 = time.time(); PV = json.load(open(os.path.join(MOD, "common", "plan_values.json"), encoding="utf-8")); b0 = PV["bit_levels"]["bit0"]; b1 = PV["bit_levels"]["bit1"]
BITS = dict(A=[0, 0, 0, 0], B=[0, 0, 1, 0]); ALL = IO.load_all()
bad = sorted((r for r in ALL if r["failed"] and r["set"] in ("QB0", "QB0p")), key=lambda r: r["failed_at"])[:3]
good = [next(r for r in ALL if (r["set"], r["what"], r["scale"], r["pair"], r["arm"]) == x) for x in (("QB0", "test", 1, 0, "A"), ("QB0", "test", 1, 0, "B"), ("QB0", "test", 1, 1, "A"), ("QB0p", "test", 1, 0, "A"), ("QV150", "test", 1, 0, "A"))]


def make(r):
    s = r["set"]; return M.row({"Ss": [(b0, b1)[b] for b in BITS[r["arm"]]]}, [("T", 1, r["clock"])], "V" if s.startswith("QV") else "P", R=0.0 if s.startswith("QB0") else 150.0, W=0.1715 if r["failed"] else 0.686, seed=r["seed"], end="pressure" if s.endswith("p") else "density")


R = bad + good; k = B.Cell2B(M.quarter(240), [make(r) for r in R], "cpu", m=1751, nslot=4); PK, BLK = M.PK, M.BLK; last = max(r["failed_at"] for r in bad) + 0.05; nb = int(math.ceil(last / (BLK * k.dt))); s1, s2, (kp, ki, ee) = k.T.times(nb); k.noise = True
W0, E0 = k._waves, k._end; calls = []; low = np.full(len(R), 9.0); n1 = lambda x: x.numpy().copy()


def waves(hi, qi):
    w = W0(hi, qi); u = qi / hi; D = k.k - u * u + k.c["K0"] * hi; X = D + 4 / 3 * u * u; arg = math.sqrt(3) * u * (D + 8 / 9 * u * u - 1.5 * k.k) / (X * torch.sqrt(X)); calls.append(dict(hi=n1(hi), u=n1(u), X=n1(X), arg=n1(arg), den=n1(w[5]))); return w


def end(H0_, hi, qi, Pi, w):
    r = E0(H0_, hi, qi, Pi, w); calls[-1].update(hb=n1(r[0]), qb=n1(r[1])); return r


k._waves, k._end = waves, end; now = None; done = {}; print("%d rows, %d steps" % (len(R), nb * BLK), flush=True)
for i in range(nb * BLK // PK):
    c = (int(kp[i]), int(ki[i]), float(ee[i]))
    if c != now:
        k._coef(*c); now = c
    k._draw(i % (BLK // PK) == 0)
    for s in range(i * PK, (i + 1) * PK):
        k.step(float(s1[2 * s]), float(s1[2 * s + 1]), True, float(s2[2 * s]), float(s2[2 * s + 1])); calls = calls[-16:]
        for c_, nm in ((calls[-2], "start"), (calls[-1], "middle")):
            c_["step"], c_["at"] = s + 1, nm; low = np.fmin(low, c_["hi"])
        calls[-1]["h0"], calls[-1]["h1"] = n1(k.h[:, 0]), n1(k.h[:, 1])
        b = ~torch.isfinite(k.h[:, 0]) | ~(k.h[:, 0] > 0)
        for j in np.where(b.numpy())[0]:
            if j not in done:
                done[j] = [dict((a, (float(v[j]) if isinstance(v, np.ndarray) else v)) for a, v in x.items()) for x in calls]
    if all(j in done for j in range(len(bad))):
        break
out = []
for j, r in enumerate(R):
    nm = "%-6s x %g pair %2d arm %s" % (r["set"], r["scale"], r["pair"], r["arm"])
    if j not in done:
        print("%s: ran to %.1f; smallest density at the face x = 0 (extrapolated from the first two cells): %.3f" % (nm, k.dt * (s + 1), low[j])); out.append(dict(row=nm, low=float(low[j]))); continue
    print("%s: failed at %.4f.  Its last steps (first state: start of the step, second state: middle)" % (nm, done[j][-1]["step"] * k.dt)); print("      step  state    h at the face      u     X (root of it)   argument of acos     den        h and q that come out        first two cells after the step")
    for x in done[j][-8:]:
        print("   %7d  %-6s   %8.4f   %8.3f   %9.4f   %12.4f   %10.4f   %9.4f %9.4f   %s" % (x["step"], x["at"], x["hi"], x["u"], x["X"], x["arg"], x["den"], x.get("hb", math.nan), x.get("qb", math.nan), "%8.4f %8.4f" % (x["h0"], x["h1"]) if "h0" in x else ""))
    out.append(dict(row=nm, calls=done[j]))
json.dump(dict(rows=out, seconds=time.time() - t0), open(os.path.join(H, "source_end.json"), "w"), indent=1); print("%.0f s" % (time.time() - t0))
