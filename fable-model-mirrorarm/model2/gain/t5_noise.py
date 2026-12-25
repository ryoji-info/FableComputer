# -*- coding: utf-8 -*-
"""E0, test T5: thermal noise of the read at rest (no clock), first program, law G, cells 1 um wide, against lane C's linear noise (law_reference.json and design_choice2.json, "smoothed_15nm").
Root mean square per quadrature of the odd part of the read phasor.  Seven read periods per slot (two carrier periods apart), slot 0 not counted.
usage: t5_noise.py [grid=u48] [rows=64] [slots=5]"""
import os; from e2_tools import *

opt = dict(a.split("=") for a in sys.argv[1:] if "=" in a)
grid, nr, ns = opt.get("grid", "u48"), int(opt.get("rows", 64)), int(opt.get("slots", 5))
G.PREC = torch.float32
ref = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "design", "law_reference.json"), encoding="utf-8"))["T5_linear_noise_of_the_read"]["values"]
dc = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "design", "design_choice2.json"), encoding="utf-8"))
key = "model of round 2 (kappa 0.45, 10-nm edge)"
lin = {r["case"]: r[key]["smoothed_15nm"] for r in ref if key in r}
lin.update({"A85, bit 0": 0.005387, "A85, bit 1": 0.004934})                            # design_choice2.json, arm A85, expected noise of the read, 1 um (typed in; the json is printed below)
print("design's linear noise at rest, smoothed:", lin)
cases = [("M220, level 0", dict(ARMS["M220"], lev={}, lev1={}), 0.0), ("M220, bit 0", ARMS["M220"], 0.0), ("M220, bit 1", ARMS["M220"], 1.0), ("A85, bit 0", ARMS["A85"], 0.0), ("A85, bit 1", ARMS["A85"], 1.0), ("MC2, bit 0", ARMS["MC2"], 0.0), ("MC2, bit 1", ARMS["MC2"], 1.0)]
reads = [8.0 * k for k in range(1, 8)]
t0, out = time.time(), []
for arm in ("M220", "A85", "MC2"):                                                     # one batch per arm: the smoothed noise needs the same lengths in all rows
    cs = [c for c in cases if c[0].startswith(arm)]
    rows = [dict(stack=a["stack"], len=a["len"], lc=a["lc"], gc=a["gc"], lev=a["lev"], lev1=a["lev1"], lam=[l] * ns, form="V", tau=TAU, kappa=0.45, theta=G.THETA1, dr=[("TR", 1, 0.0, 0.0, "clk"), ("TL", 1, 0.0, 0.0, "clk")]) for _, a, l in cs for _ in range(nr)]
    c = G.Slots("mirror", rows, grid, envs={"clk": window}, dt_factor=1.4, theta=G.THETA1, seed=3, law="G")
    r = c.run(ns, reads=reads)
    y = r["y"][1:]                                                                     # [slot, read, row]
    for k, (n, _, _) in enumerate(cs):
        z = y[:, :, k * nr:(k + 1) * nr].ravel()
        s = math.sqrt((np.abs(z) ** 2).mean() / 2)
        err = s / math.sqrt(2 * 2 * z.size)
        want = lin.get({"M220, level 0": "M220 (M0 with c220), level 0"}.get(n, n))
        out.append(dict(case=n, here=s, statistical_error=err, design=want, samples=int(z.size), grid=grid))
        print("%-14s %.6f +- %.6f (%d reads)   design's linear value %s   ratio %s | %.0f s, %d steps per period, lost rows %d" % (n, s, err, z.size, want, "%.3f" % (s / want) if want else "-", time.time() - t0, r["npp"], int((~np.isnan(r["dead"])).sum())), flush=True)
    dump(out, "t5_noise_%s.json" % grid)