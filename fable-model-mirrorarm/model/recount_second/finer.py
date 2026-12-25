# -*- coding: utf-8 -*-
"""Extra to steps 4 and 5: do rows at the thermal noise (W = 0.686 um) also survive on twice the cells?  The driver's module (cell2b.py, array version) on the processor, a few short rows, new seeds (990,2...).
The chosen clock, first two slots (both bits 0).  Recorded beside the smallest density of a single grid cell: the smallest density averaged over 50 nm (every 32 steps), which does not depend on the grid.
usage: finer.py <MC1 | M220> <cells of the whole arm> <rows> <slots>      writes finer_<set>_<cells>.json"""
import json, math, os, sys, time
import numpy as np
import torch
torch.set_num_threads(2); torch.set_grad_enabled(False)
H = os.path.dirname(os.path.abspath(__file__)); MOD = os.path.join(H, ".."); sys.path.insert(0, os.path.join(MOD, "second")); sys.path.insert(0, H)
import cell2b as B, kwide as KW                                             # the driver's modules
M = B.M; S, n, nr, ns = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]); t0 = time.time(); m = 1751 * n // 480
PV = json.load(open(os.path.join(MOD, "common", "plan_values.json"), encoding="utf-8")); DC = {d["name"]: d for d in json.load(open(os.path.join(MOD, "mirror", "design_choice.json"), encoding="utf-8"))["designs"]}
if S == "M220":
    geo = M.mirror(n); v = PV["contact_mirror"]["variants"]["c220"]; gc, lc = v["g_c"], float(v["l_c_nm"]); lev = {"Si": [PV["bit_levels"]["bit0"]] * ns}
else:
    d = DC[S]; L = d["lengths_nm"]; geo = M.mirror(n, (L["inner_S"], L["gap"], L["outer_S"])); gc, lc = d["contact"]["g_c"], d["contact"]["l_c_nm"]; lev = {g: [d["levels"]["bit0"][g]] * ns for g in ("Si", "SoL", "SoR")}; print("K:", KW.widen(geo, [d["levels"]["bit0"], d["levels"]["bit1"]]))
rows = [M.row(lev, [("TL", 1, -0.14), ("TR", 1, 0.14)], "V", gc=gc, lc=lc, W=0.686, seed=990200000 + (0 if S == "MC1" else 50000) + (0 if n == 480 else 1000) + i) for i in range(nr)]


class K50(B.Cell2B):
    def record(self):
        w = int(round(50.0 / (self.geo.length / self.geo.n))); c = torch.cat([self.zero[:, None], torch.cumsum(self.h, 1)], 1); self.l50.append(((c[:, w:] - c[:, :-w]) / w).amin(1).numpy().copy()); self.sc.append(((self.h - self.c["Hs"]) ** 2).mean(1).numpy().copy()); return super().record()


k = K50(geo, rows, "cpu", m=m, nslot=ns); k.l50, k.sc = [], []; print("%s: %d rows on %d cells of %.3f nm, %d steps per half period (needed %d), %d slots" % (S, nr, n, geo.length / n, m, k.T.m_need, ns), flush=True)
o = k.run(ns * M.SLOT + 0.5, M.log); t = o["t"]; bad = ~(o["low"] > 0) | ~np.isfinite(o["ar"]); l50 = np.array(k.l50); out = []
Z = B.output(B.reads(o, k.T, ns, ("plan",))["plan"], geo)
for i in range(nr):
    j = int(np.argmax(bad[:, i])) if bad[:, i].any() else len(t); f = float(t[j]) if j < len(t) else None
    out.append(dict(seed=rows[i]["seed"], failed_at=f, low_cell=float(o["low"][:j, i].min()) if j else None, low_50nm=float(np.nanmin(l50[:max(j, 1), i])), umax=float(o["umax"][:max(j, 1), i].max()), u40=float(o["u40"][:max(j, 1), i].max()), Z=[[[float(z.real), float(z.imag)] if np.isfinite(z) else None for z in s] for s in Z[i]]))
    print("   row %2d: %s; until then smallest density of one cell %s, averaged over 50 nm %.3f; largest speed %.2f, 40-fs average %.2f" % (i, "ran to the end" if f is None else "FAILED at %.2f (slot %d, %.1f after its start)" % (f, f // M.SLOT, f % M.SLOT), "%.3f" % out[-1]["low_cell"] if j else "-", out[-1]["low_50nm"], out[-1]["umax"], out[-1]["u40"]))
nf = sum(x["failed_at"] is not None for x in out); print("%s on %d cells: %d of %d rows failed in %d slots; smallest density averaged over 50 nm %.3f; %.0f s" % (S, n, nf, nr, ns, min(x["low_50nm"] for x in out), time.time() - t0))
json.dump(dict(set=S, cells=n, m=m, rows=out, slots=ns, failed=nf, seconds=time.time() - t0), open(os.path.join(H, "finer_%s_%d.json" % (S, n)), "w"), indent=1)
