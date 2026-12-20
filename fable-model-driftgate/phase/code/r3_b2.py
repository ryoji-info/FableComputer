# Round 3, B2 (one code): tolerances of D1, linear. T = top-gate clock -> y = h(L) - h_ref(L) at the carrier (p6core.Lin,
# linearised full step about each static state). D1: G1, J = 0.5 J_th, source-side gate -0.20 / +0.40, drain-side gate 0.
# For each error in one arm: change of T at s0 and s1 (dB, deg); left on the difference port for equal bits as a share of
# the SUM level |T(s1) - T(s0)|; the error size at which that share reaches 10 % (linear scaling of the share).
import sys, os, json, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np, torch
torch.set_num_threads(1)
import p6core as P
OUT = os.path.join(HERE, "..", "r3", "runs", "b2.json")
JT = 0.119222; J = 0.5 * JT
ST = (136.056, 85.290, 136.056)
mk = lambda nm, st: P.make_cell(nm, d_top=5e-9, d_S=5e-9, d_back=5e-9, frac=P.FRAC0, st_fixed=st)
nom = mk("G1", ST); lon = mk("G1L", tuple(1.01 * x for x in ST)); srcS = mk("G1S", (1.01 * ST[0], ST[1], ST[2]))


def T(cell, J, s1, s2=0.0):
    L = P.Lin(cell, J, s1, s2, visc=True); L.steady()
    return L.resp(P.F0, kind="href", W=np.ones(L.g["n"]), W0v=1.0) - 1.0


S0, S1 = -0.20, 0.40
Tn = {"s0": T(nom, J, S0), "s1": T(nom, J, S1)}
sumlev = abs(Tn["s1"] - Tn["s0"])
cases = [("src_level+0.02", 0.02, "level", lambda s: T(nom, J, s + 0.02)),
         ("drain_level+0.02", 0.02, "level", lambda s: T(nom, J, s, 0.02)),
         ("bias+2%", 0.02, "fraction", lambda s: T(nom, 1.02 * J, s)),
         ("cell+1%", 0.01, "fraction", lambda s: T(lon, J, s)),
         ("srcS+1%", 0.01, "fraction", lambda s: T(srcS, J, s))]
out = dict(J=J, T_nom={k: [v.real, v.imag] for k, v in Tn.items()}, G_nom={k: abs(v) for k, v in Tn.items()},
           ph_nom={k: math.degrees(np.angle(v)) for k, v in Tn.items()}, sum_level=sumlev, cases=[])
for nm, size, unit, fn in cases:
    rec = dict(case=nm, size=size, unit=unit)
    sh = []
    for lab, s in (("s0", S0), ("s1", S1)):
        z = fn(s)
        rec[lab] = dict(dB=20 * math.log10(abs(z) / abs(Tn[lab])), ddeg=math.degrees(np.angle(z / Tn[lab])),
                        share=abs(z - Tn[lab]) / sumlev)
        sh.append(rec[lab]["share"])
    rec["share_max"] = max(sh)
    rec["allowed_for_10pc"] = size * 0.10 / max(sh)
    out["cases"].append(rec)
    P.log(nm, rec)
    P.save_json(OUT, out)
P.log("DONE")
