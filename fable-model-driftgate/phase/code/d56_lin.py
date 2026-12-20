# D5 (stacks) and D6 (S-gate widths), linear parts, viscous: lengths, threshold, regen gain at 0.7 J_th, answers to
# S-gate shifts of +-0.1, speeds against the Fermi velocity. The '1' fluid speed comes from d56_td.py.
import sys, os, math, json, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np, torch
torch.set_num_threads(1)
import p6core as P
RUNS = os.path.join(HERE, "..", "runs")
OUT = os.path.join(RUNS, "d56_lin.json")
nm = 1e-9
CELLS = [
    ("D5", "2/2/2 (G0)", dict(d_top=2 * nm, d_S=2 * nm, d_back=2 * nm, frac=439 / 576.6)),
    ("D5", "3/3/3", dict(d_top=3 * nm, d_S=3 * nm, d_back=3 * nm, frac=439 / 576.6)),
    ("D5", "5/5/5", dict(d_top=5 * nm, d_S=5 * nm, d_back=5 * nm, frac=439 / 576.6)),
    ("D5", "10/2/2", dict(d_top=10 * nm, d_S=2 * nm, d_back=2 * nm, frac=439 / 576.6)),
    ("D5", "10/5/5", dict(d_top=10 * nm, d_S=5 * nm, d_back=5 * nm, frac=439 / 576.6)),
    ("D5", "GI", dict(gi=True)),
    ("D6", "50 % equal", dict(d_top=5 * nm, d_S=5 * nm, d_back=5 * nm, frac=0.50)),
    ("D6", "90 % equal", dict(d_top=5 * nm, d_S=5 * nm, d_back=5 * nm, frac=0.90)),
    ("D6", "76 % 1:2", dict(d_top=5 * nm, d_S=5 * nm, d_back=5 * nm, frac=439 / 576.6, ratio=(1.0, 2.0))),
    ("D6", "76 % 2:1", dict(d_top=5 * nm, d_S=5 * nm, d_back=5 * nm, frac=439 / 576.6, ratio=(2.0, 1.0))),
    ("D6", "one S gate, drain half", dict(d_top=5 * nm, d_S=5 * nm, d_back=5 * nm, single="drain")),
]
recs = []
for task, name, kw in CELLS:
    t0 = time.time()
    c = P.make_cell(name, **kw)
    Jt, br, _ = P.threshold(c, True)
    J7 = 0.7 * Jt
    L0 = P.Lin(c, J7, visc=True); L0.steady(); z0 = L0.resp()
    Lz = P.Lin(c, 0.0, visc=True); Lz.steady(); zp = Lz.resp()
    g = L0.g
    Hs, K, _, _ = P.profile(g, 0.0, 0.0)
    cwave = np.sqrt(K * Hs)
    r = dict(task=task, name=name, len_nm=[float(x) for x in c["st_nm"]], L_nm=c["L_nm"], K=[float(k) for k in c["K"]],
             wave_over_vF=[float(math.sqrt(k)) / P.VF_U for k in c["K"]], J_th=Jt, M_th=P.mach(c, Jt), J7=J7,
             drift_over_vF=J7 / P.VF_U, slowest_over_vF=float(np.min(cwave - J7)) / P.VF_U,
             G_passive=abs(zp), G7=abs(z0), regen_dB=20 * math.log10(abs(z0) / abs(zp)), ph7=math.degrees(np.angle(z0)),
             mV_per_0p1=(c["vS"] * 0.1 * 1e3) if c["vS"] else None, heat_rel_GI=None)
    ans = {}
    if c["vS"]:
        cases = [("both", s, s) for s in (-0.1, 0.1)] + [("src", s, 0.0) for s in (-0.1, 0.1)] + [("drn", 0.0, s) for s in (-0.1, 0.1)]
        if c["b0"] is None:
            cases = [cc_ for cc_ in cases if cc_[0] != "src"]
        for k, a, b in cases:
            Ls = P.Lin(c, J7, a, b, visc=True); Ls.steady(); z = Ls.resp(); e = Ls.eig()
            Hs2, K2, _, _ = P.profile(Ls.g, a, b)
            ans["%s %+.1f" % (k, a + b if k == "both" else (a if k == "src" else b))] = dict(
                dB=20 * math.log10(abs(z) / abs(z0)), deg=math.degrees(np.angle(z / z0)), sigma=e["sigma"], above=bool(e["sigma"] > 0),
                slowest_over_vF=float(np.min(np.sqrt(K2 * Hs2) - J7 / Hs2)) / P.VF_U)
    r["answers"] = ans
    recs.append(r)
    P.log(name, "Jth", Jt, "regen", r["regen_dB"], time.time() - t0)
    P.save_json(OUT, recs)
JGI = [r["J7"] for r in recs if r["name"] == "GI"][0]
for r in recs:
    r["heat_rel_GI"] = (r["J7"] / JGI) ** 2
P.save_json(OUT, recs)
P.log("DONE")
