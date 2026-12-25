# -*- coding: utf-8 -*-
"""d4_robust.py (lane C, round 2): the chosen arm with one change at a time, no noise (as robust.py of round 1, now with law G, the contact of PLAN2 1.2, kappa 0.45, the 10-nm edge of the stiffness).
Four rows of two slots per variant (bits 0 0, 1 0, 0 1, 1 1): wave for unequal bits after a change of the bit, memory = distance between the second slot after a change and after no change, over the wave.
Beside it the linear noise of the read (smoothed, 1 um) and the wave over it.   usage: d4_robust.py <arm name in design_choice2.json> <friction ps> <clock> <out.json> [cells]"""
import json, os, sys, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from core2 import *            # noqa
from core2 import run, arm, held
from opt2_eval import noise, tau_of
torch.set_num_threads(int(os.environ.get("OMP_NUM_THREADS", "1")))
HERE = os.path.dirname(os.path.abspath(__file__))
name, ps, A, N = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), int(sys.argv[5]) if len(sys.argv) > 5 else 100


def arm_of(name):
    """the arm of design_choice2.json, or M220, MC2"""
    if name in ("M220", "MC2"):
        return dict(dict(M220=M220, MC2=MC2)[name])
    x = [q for q in json.load(open(os.path.join(HERE, "design_choice2.json")))["arms"] if q["name"] == name][0]
    l, b0, b1 = x["lengths_nm"], x["levels"]["bit0"], x["levels"]["bit1"]
    return dict(A=0.1, form="V", clock=dict(x["clock"]["electrodes"]), len=(l["inner_S"], l["gap"], l["outer_S"]), lc=x["contact"]["l_c_nm"], gc=x["contact"]["g_c"], **{k: (b0[k], b1[k]) for k in ("Si", "SoL", "SoR")})


if __name__ == "__main__":
    B = dict(arm_of(name), A=A)
    V = [("as chosen", {}, ps, {})]
    for R in (100.0, 200.0, 300.0):
        V.append(("contact resistance %g ohm um" % R, dict(gc=B["gc"] * 150 / R), ps, {}))
    V.append(("kappa 1", dict(kappa=1.0), ps, {}))
    V.append(("kappa 0", dict(kappa=0.0), ps, {}))
    for k, n in ((0, "inner S"), (1, "gap"), (2, "outer S")):
        for s in (-5.0, 5.0):
            q = list(B["len"]); q[k] += s
            V.append(("%s %+g nm (both halves)" % (n, s), dict(len=tuple(q)), ps, {}))
    for s in (0.95, 1.05):
        V.append(("all levels x %.2f" % s, {k: tuple(v * s for v in B[k]) for k in ("Si", "SoL", "SoR")}, ps, {}))
        V.append(("clock x %.2f" % s, dict(A=A * s), ps, {}))
        V.append(("clock on the right half x %.2f" % s, dict(clock=dict(TL=-1.0, TR=s)), ps, {}))
        V.append(("clock halves x %.3f and x %.3f" % ((3 - s) / 2, (1 + s) / 2), dict(clock=dict(TL=-(3 - s) / 2, TR=(1 + s) / 2)), ps, {}))
    V.append(("friction time 0.60 ps", {}, 0.60, {}))
    V.append(("friction time %.2f ps" % (0.40 if ps > 0.6 else 0.85), {}, 0.40 if ps > 0.6 else 0.85, {}))
    V.append(("law M in place of law G", {}, ps, dict(law="M")))
    V.append(("round 1's model (law M, sharp edge, kappa 0, round 1's contact rule)", dict(kappa=0.0), ps, dict(law="M", kedge="sharp", mom=False)))
    out, t0 = [None] * len(V), time.time()
    groups = {}
    for i, v in enumerate(V):
        groups.setdefault((v[2], json.dumps(v[3], sort_keys=True)), []).append(i)
    for (tps, kw), idx in groups.items():
        rows = []
        for i in idx:
            r = dict(B, **V[i][1])
            for p, s in ((0, 0), (1, 0), (0, 1), (1, 1)):
                rows.append(dict(r, **{k: [r[k][p], r[k][s]] for k in ("Si", "SoL", "SoR")}))
        o = run(rows, N=N, nslot=2, read_slots=(1,), reads=(38.864, 42.864), tau=tau_of(tps), **dict(dict(law="G"), **json.loads(kw)))
        z = o["Z"][:, 0, 1]
        for j, i in enumerate(idx):
            a = z[4 * j:4 * j + 4]
            D = abs(a[2] - a[1])
            e = [abs(q[0] + q[1]) / 2 for q in o["Zend"][4 * j:4 * j + 4, 0, 1]]
            ax = np.exp(-1j * np.angle(a[3] - a[0]))
            g = min((a[2] * ax).real, (a[3] * ax).real) - max((a[0] * ax).real, (a[1] * ax).real)
            r = dict(B, **V[i][1])
            s = noise(r, tps, kappa=V[i][1].get("kappa", 0.45))
            out[i] = dict(name=V[i][0], friction_ps=tps, D_after_change=float(D), D_held=float(abs(a[3] - a[0])), smallest_gap=float(g), memory=[float(abs(a[1] - a[0]) / D), float(abs(a[2] - a[3]) / D)], size=[float(abs(a[0])), float(abs(a[3]))], angle=float(np.degrees(np.angle(a[3] / a[0]))),
                          umax=float(o["umax"][4 * j:4 * j + 4].max()), density_min=float(o["hmin"][4 * j:4 * j + 4].min()), even_part_of_the_ends=[float(v) for v in e], lost=int(np.isfinite(o["dead"][4 * j:4 * j + 4]).sum()), noise_read_1um=s, D_over_noise=float(D / s))
        print("   %s %.2f ps %s: %d rows, %.0f s" % (name, tps, kw, len(rows), o["seconds"]), flush=True)
    ref = out[0]
    for q in out:
        print("%s at %.2f ps, %-60s D %.4f (%.3f of the chosen) held %.4f smallest gap %.4f memory %.4f %.4f sizes %.3f %.3f angle %.1f speed %.4f density %.4f even part %.4f %.4f noise %.5f D/noise %.1f (%.3f) lost %d" % (
            name, ps, q["name"], q["D_after_change"], q["D_after_change"] / ref["D_after_change"], q["D_held"], q["smallest_gap"], *q["memory"], *q["size"], q["angle"], q["umax"], q["density_min"], q["even_part_of_the_ends"][0], q["even_part_of_the_ends"][3], q["noise_read_1um"], q["D_over_noise"], q["D_over_noise"] / ref["D_over_noise"], q["lost"]), flush=True)
    json.dump(dict(arm=name, friction_ps=ps, clock=A, cells=N, made=time.strftime("%Y-%m-%d %H:%M:%S"), what=__doc__, rows=out), open(sys.argv[4], "w"), indent=1)
    print("%d cells per half, %.0f s, done %s" % (N, time.time() - t0, time.strftime("%H:%M:%S")))
