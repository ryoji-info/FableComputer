# -*- coding: utf-8 -*-
"""Held states without noise beside stage 2's list, array version (cell2b.Cell2B) on the processor, K of the time step from kwide.widen (right for all rest densities used).
  held_more.py C <cells>     lane C's arms MC1 and MC2, all clocks of the design, both bits, 480 or 960 cells
  held_more.py M0 960        design M0 with the contacts c50 and c220, form V, clocks 0.100, 0.140, 0.240, both bits, on twice the plan's cells
Three slots, the third one read (as in stage 2).  Writes raw2\\held_more_<what>_<cells>.json;  held_more.py read: tables -> logs\\held_more.md"""
import json, os, sys
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); torch.set_grad_enabled(False); torch.set_num_threads(2)
import cell2 as M, cell2b as B, kwide as KW
DES = {d["name"]: d for d in json.load(open(os.path.join(HERE, "designs_C.json")))}; CON = dict(c50=(0.1662, 50.0), c220=(0.7258, 220.0)); RAW = os.path.join(HERE, "raw2")
CON = {k: (v["g_c"], v["l_c_nm"]) for k, v in json.load(open(os.path.join(os.path.dirname(HERE), "common", "plan_values.json"), encoding="utf-8"))["contact_mirror"]["variants"].items()}


def run(what, cells):
    m = 1751 if cells <= 480 else 3502; on = lambda A: [("TL", 1, -A), ("TR", 1, A)]
    if what == "C":
        lens = {tuple(d["lengths"]) for d in DES.values()}; assert len(lens) == 1; g = M.mirror(cells, lens.pop())
        S = [(n, A, b, {k: v[b] for k, v in d["bit"].items()}, d["gc"], d["lc"]) for n, d in DES.items() for A in d["clocks"] for b in (0, 1)]
    else:
        g = M.mirror(cells); S = [("M0 " + c, A, b, dict(Si=(-0.2, 0.4)[b]), *CON[c]) for c in ("c50", "c220") for A in (0.1, 0.14, 0.24) for b in (0, 1)]
    KW.widen(g, [s[3] for s in S], M.log); e = B.Cell2B(g, [M.row({k: [v] * 3 for k, v in s[3].items()}, on(s[1]), "V", gc=s[4], lc=s[5]) for s in S], dev="cpu", m=m, nslot=3); M.log("%s on %d cells: %d rows, m %d (needed %d)" % (what, cells, len(S), m, e.T.m_need))
    o = e.run(3 * M.SLOT + 1.0, M.log); z = B.reads(o, e.T, 3, ("plan", "plan_y", "part6"), slots=(2,)); h2 = B.harmonic2(o, 2 * M.SLOT + 42.864 - M.T0, 2 * M.SLOT + 42.864); us, u40, low = B.speeds(o, 3); out = []
    for i, s in enumerate(S):
        out.append(dict(arm=s[0], clock=s[1], bit=s[2], cells=cells, umax=float(us[i].max()), umax_third=float(us[i][2]), umax_40fs=float(u40[i].max()), density_min=float(low[i]), second_harmonic=[float(x[i]) for x in h2], **{k: [[float(x.real), float(x.imag)] for x in B.output(z[k][i], g)[2]] for k in z}))
    M.save(os.path.join(RAW, "held_more_%s_%d.json" % (what, cells)), out); M.log("done, %.0f s" % o["seconds"])


def read():
    ch = {d["name"]: d["expected"] for d in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "mirror", "design_choice.json")))["designs"]}; R = {}
    for w, c in (("C", 480), ("C", 960), ("M0", 960)):
        f = os.path.join(RAW, "held_more_%s_%d.json" % (w, c))
        if os.path.exists(f):
            for r in json.load(open(f)):
                R[r["arm"], r["clock"], r["bit"], c] = r
    for r in json.load(open(os.path.join(HERE, "held_second.json")))["rows"]:
        if r["geometry"] == "mirror" and r["form"] == "V":
            R["M0 " + r["contact"], r["clock"], r["bit"], 480] = dict(plan=r["Z"], plan_y=r["Z_plan_y"], part6=r["Z_part6"], umax=r["umax"], density_min=r["density_min"], second_harmonic=[r["second_harmonic"][k] for k in ("centre", "right_end", "left_end")])
    q = lambda r, k="plan": complex(*r[k][1]); P = ["| arm, clock | cells | sizes bit 0, bit 1 | angle (deg) | wave for unequal bits, read of part A | the same, Part VI's y | largest fluid speed bit 0, bit 1 | smallest density | 2-THz part at x = 0, bit 0, bit 1 | lane C's own program: wave (y), largest speed | wave (y) over lane C's |", "|---|---|---|---|---|---|---|---|---|---|---|"]
    for a, c in sorted({(k[0], k[1]) for k in R if k[3] == 960 or k[0].startswith("MC")}):
        ex = None
        if a in ch:
            ex = expected(ch[a], c)
        for n in (480, 960):
            x, y = R.get((a, c, 0, n)), R.get((a, c, 1, n))
            if x and y:
                u, u6 = abs(q(y) - q(x)), abs(q(y, "part6") - q(x, "part6"))
                P.append("| %s, %.3f | %d | %.4f, %.4f | %.2f | %.4f | %.4f | %.4f, %.4f | %.3f | %.3f, %.3f | %s | %s |" % (a, c, n, abs(q(x)), abs(q(y)), np.degrees(np.angle(q(y) / q(x))), u, u6, x["umax"], y["umax"], min(x["density_min"], y["density_min"]), x["second_harmonic"][0], y["second_harmonic"][0], "-" if not ex else "%.4f, %.4f" % ex, "-" if not ex else "%.4f" % (u6 / ex[0])))
    t = "\n".join(P); print(t); open(os.path.join(HERE, "logs", "held_more.md"), "w", encoding="utf-8").write(t + "\n")


def expected(e, c):
    """(wave for unequal bits, largest speed) that lane C's file gives for the clock c"""
    for v in (e.get("clocks") or e.get("per_clock") or []):
        if isinstance(v, dict) and abs(v.get("clock", -1) - c) < 1e-9:
            w = [v[k] for k in v if "unequal" in k]; s = [v[k] for k in v if "speed" in k]; return (float(w[0]), float(s[0])) if w and s else None
    return EXP.get(c)


# lane C's expected values as noted at 19:09 JST from mirror/design_choice.json (read y at 42.864): clock: (wave for unequal bits, largest speed); the clocks of MC1 and MC2 are all different
EXP = {0.1: (0.3251, 0.2248), 0.12: (0.3688, 0.2698), 0.14: (0.4059, 0.3148), 0.155: (0.4301, 0.3481), 0.175: (0.4579, 0.3901), 0.11: (0.2320, 0.2407), 0.13: (0.2542, 0.2823), 0.15: (0.2714, 0.3195), 0.165: (0.2812, 0.3448), 0.185: (0.2909, 0.3768)}

if __name__ == "__main__":
    read() if sys.argv[1] == "read" else run(sys.argv[1], int(sys.argv[2]))
