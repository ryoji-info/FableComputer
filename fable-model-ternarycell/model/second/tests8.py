# -*- coding: utf-8 -*-
"""Tests of PLAN8.md, 2.7, second code.

    tests8.py hs        (i)   rows of Part VII's sets HS-85 and HS-40 again (kind P, g = 1 in every slot): noise-free, noise scale 1, noise scale 2; in double and in single precision -> raw\\hs_*.json
    tests8.py ref       cell8.Tile against cell4.py's own array version with the clock factor, over 1.3 slots, both kinds, two arm lengths, noise -> raw\\ref_*.json
    tests8.py grid      (iii) the four arm states on the normal and on the fine grid -> raw\\grid_*.json
    tests8.py read      all tests that have their rows -> tests8.json, logs\\tests8.md
(ii) is T0 (a): t0.py.  (iv): reader8.py by_hand."""
import json
import math
import os
import sys
import time

import arms8 as A
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); RAW = os.path.join(HERE, "raw"); OLD = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "part7", "model3", "second", "rows"); say = A.say
FR = {0.85: ("HS-85", 0.260), 0.40: ("HS-40", 0.375)}


def hs_old(f):
    """the stored rows that are run again: two groups (four arm rows) at each noise scale"""
    name, clk = FR[f]; out = {0: [], 1: [], 2: []}
    for r in json.load(open(os.path.join(OLD, "tune_%s_01.json" % name)))["rows"]:
        if r["clock"] == clk and r["group"] < 2:
            out[r["noise_scale"]].append(r)
    for r in json.load(open(os.path.join(OLD, "test_%s_01.json" % name)))["rows"]:
        if r["noise_scale"] == 2 and r["group"] < 2 and r["kind"] == "random":
            out[2].append(r)
    return out


def hs_jobs():
    jobs = []
    for f in FR:
        o = hs_old(f); new = lambda r: A.spec("P", "".join("H" if b else "L" for b in r["bits"]), [1.0] * 17, f, scale=r["noise_scale"], seed=r["seed"], clock=r["clock"], set=r["set"], old_kind=r["kind"], group=r["group"], arm=r["arm"])
        for d in ("f8", "f4"):
            jobs.append((os.path.join(RAW, "hs_%s_%d_noise.json" % (d, 100 * f)), [new(r) for s in (1, 2) for r in o[s]], d, dict(what="HS rows again")))
            jobs.append((os.path.join(RAW, "hs_%s_%d_free.json" % (d, 100 * f)), [new(r) for r in o[0]], d, dict(what="HS rows again"), dict(ext=1)))
    return jobs


def hs_read():
    rec = []
    for f in FR:
        o = hs_old(f)
        for d in ("f8", "f4"):
            for part, scales in (("free", (0,)), ("noise", (1, 2))):
                p = os.path.join(RAW, "hs_%s_%d_%s.json" % (d, 100 * f, part))
                if not os.path.exists(p):
                    continue
                N = A.load(p)
                for s in scales:
                    a = o[s]; b = [r for r in N["rows"] if r["noise_scale"] == s]; assert [(r["group"], r["arm"], r["seed"]) for r in a] == [(r["group"], r["arm"], r["seed"]) for r in b]; ya = np.array([A.unpack(r["y"]) for r in a]); yb = np.array([r["y"] for r in b]); q = np.abs(ya - yb)
                    rec.append(dict(friction_ps=f, precision=d, noise_scale=s, rows=len(a), values=int(q.size), largest_difference_y=float(q.max()), rms_difference_y_main=float(np.sqrt((q[:, 1:, 1] ** 2).mean())), largest_difference_speed=float(max(abs(x["umax"] - y["umax"]) for x, y in zip(a, b))), largest_difference_density=float(max(abs(x["density_min"] - y["density_min"]) for x, y in zip(a, b))), extremes_every=N["runs"][0]["extremes_every"]))
    return rec


# ---------------------------------------------------------------- the array version of cell4.py with the clock factor
def ref():
    import torch
    torch.set_num_threads(2); torch.set_grad_enabled(False)
    import cell4 as C, cell8 as E
    lev = lambda s: dict(Si=[A.LEVEL[x]["Si"] for x in s], SoL=[A.LEVEL[x]["So"] for x in s], SoR=[A.LEVEL[x]["So"] for x in s]); rec = []; tend = C.SLOT + 19.0
    for f, eps in ((0.85, 0.02), (0.40, -0.02)):
        x = [("P", "HH", [1, 1], None, None), ("N", "LL", [-1, 1], None, None), ("P", "HL", [1, 0], 0.686, 6900010001), ("N", "LH", [0, -1], 0.686, 6900010002), ("N", "HH", [0.35, 1], 0.686 / 4, 6900010003), ("P", "LL", [1, -0.6], 0.686, 6900010004)]; g = [r[2] for r in x]; geo = E.geometry(eps); rows = [E.model_row(lev(s), A.CLOCK[f], k, A.TAU[f], w, sd, eps) for k, s, _, w, sd in x]
        a = E.Ref8(geo, rows, g, 2); oa = a.run(tend); sa = a.state(); y = lambda o: (lambda z: 0.5 * (z[..., 0] - z[..., 1]))(E.strip_reads(o, 2, A.ENDS + [18.0])); ya = y(oa)
        for d in ("f8", "f4"):
            b = E.Tile(geo, rows, g, 2, d, ext=1); ob = b.run(tend); sb = b.state(); q = np.abs(y(ob) - ya); rec.append(dict(friction_ps=f, eps=eps, precision=d, steps=int(oa["nsteps"]), largest_difference_state=[float(np.abs(sa[:, i] - sb[:, i]).max()) for i in range(3)], largest_difference_strip=float(max(np.abs(oa[k] - ob[k]).max() for k in ("sr", "sl"))), largest_difference_y=float(np.nanmax(q)), values=int(np.isfinite(q).sum()), largest_difference_speed=float(np.abs(oa["umax"].max(0) - ob["umax"].max(0)).max()), largest_difference_density=float(np.abs(oa["low"].min(0) - ob["low"].min(0)).max()), seconds=[round(oa["seconds"], 1), round(ob["seconds"], 1)])); say(json.dumps(rec[-1]))
    json.dump(rec, open(os.path.join(RAW, "ref.json"), "w"), indent=1)


def grid_jobs():
    row = lambda f: [A.spec(k, s * 4, [1.0] * 4, f, set="grid", state=k + s) for k in "PN" for s in "HL"]
    return [(os.path.join(RAW, "grid_%d_%d.json" % (t, 100 * f)), row(f), "f8", dict(what="four arm states, held, g = 1; grid x %d" % t), dict(times=t, m=1751 * t)) for f in FR for t in (1, 2)]


def step_of(a):
    """S, theta, step and zeros of the four mean outputs (PLAN8.md, 1.3)"""
    S = ((a["PH"] + a["NL"]) - (a["PL"] + a["NH"])) / 2; t = np.angle(S); s = abs(S); z = lambda x: x * np.exp(-1j * t) / s; return S, t, s, z(a["PH"] + a["NH"]), z(a["PL"] + a["NL"])


def grid_read():
    rec = []
    for f in FR:
        q = {}
        for t in (1, 2):
            p = os.path.join(RAW, "grid_%d_%d.json" % (t, 100 * f))
            if os.path.exists(p):
                D = A.load(p); a = {r["state"]: r["y"][1:, A.MAIN].mean() for r in D["rows"]}; S, th, s, oh, ol = step_of(a); q[t] = dict(cells=D["runs"][0]["cells"], m=D["runs"][0]["m"], step=float(s), theta_deg=float(math.degrees(th)), zero_high=[oh.real, oh.imag], zero_low=[ol.real, ol.imag], speed=max(r["umax"] for r in D["rows"]), density_min=min(r["density_min"] for r in D["rows"]))
        if len(q) == 2:
            rec.append(dict(friction_ps=f, coarse=q[1], fine=q[2], step_fine_over_coarse=q[2]["step"] / q[1]["step"], theta_difference_deg=q[2]["theta_deg"] - q[1]["theta_deg"]))
    return rec


def read():
    out = dict(written=time.strftime("%Y-%m-%d %H:%M:%S")); P = []; p = P.append; h = hs_read(); out["i_hs_rows"] = h
    p("### (i) Rows of Part VII's sets HS-85 and HS-40 again (kind P, g = 1 in every slot)\n\n| friction (ps) | precision | noise scale | arm rows | largest difference of an output y (all slots, three read ends) | root mean square difference, read end 42.864 | largest speed, lowest density |\n|---|---|---|---|---|---|---|")
    for r in h:
        p("| %.2f | %s | %g | %d | %.1e | %.1e | %.1e, %.1e%s |" % (r["friction_ps"], {"f8": "double", "f4": "single"}[r["precision"]], r["noise_scale"], r["rows"], r["largest_difference_y"], r["rms_difference_y_main"], r["largest_difference_speed"], r["largest_difference_density"], "" if r["extremes_every"] == 1 else " (looked at every 8th step only)"))
    f = os.path.join(RAW, "ref.json")
    if os.path.exists(f):
        out["reference"] = json.load(open(f)); p("\n### The fast program against cell4.py's own array version with the clock factor (six rows: both kinds, held and changing levels, g = 1, -1, 0, 0.35, -0.6, noise scales 0, 1, 2; 1.3 slots)\n\n| friction (ps) | arm length | precision | steps | largest difference of h, p, P at the end | of the strip record | of the outputs y | speed, density | seconds: cell4, cell8 |\n|---|---|---|---|---|---|---|---|---|")
        for r in out["reference"]:
            p("| %.2f | %+.0f %% | %s | %d | %s | %.1e | %.1e | %.1e, %.1e | %.0f, %.0f |" % (r["friction_ps"], 100 * r["eps"], {"f8": "double", "f4": "single"}[r["precision"]], r["steps"], ", ".join("%.1e" % x for x in r["largest_difference_state"]), r["largest_difference_strip"], r["largest_difference_y"], r["largest_difference_speed"], r["largest_difference_density"], *r["seconds"]))
    g = grid_read(); out["iii_grid"] = g
    if g:
        p("\n### (iii) The step on the normal and on the fine grid (four arm states held, g = 1, mean of three counted slots, no noise)\n\n| friction (ps) | cells, steps per half period | step | angle (deg) | zero-high: along, across | zero-low: along, across | largest speed, lowest density |\n|---|---|---|---|---|---|---|")
        for r in g:
            for k in ("coarse", "fine"):
                x = r[k]; p("| %.2f | %d, %d | %.5f | %.3f | %+.1e, %+.1e | %+.1e, %+.1e | %.4f, %.4f |" % (r["friction_ps"], x["cells"], x["m"], x["step"], x["theta_deg"], *x["zero_high"], *x["zero_low"], x["speed"], x["density_min"]))
            p("| | fine over coarse | %.5f | %+.3f | | | |" % (r["step_fine_over_coarse"], r["theta_difference_deg"]))
    json.dump(out, open(os.path.join(HERE, "tests8.json"), "w"), indent=1, allow_nan=False); t = "\n".join(P); open(os.path.join(HERE, "logs", "tests8.md"), "w", encoding="utf-8").write(t + "\n"); print(t)


if __name__ == "__main__":
    w = sys.argv[1]
    if w in ("hs", "grid"):
        A.pool(dict(hs=hs_jobs, grid=grid_jobs)[w](), int(sys.argv[2]) if len(sys.argv) > 2 else 3)
    else:
        dict(ref=ref, read=read)[w]()
