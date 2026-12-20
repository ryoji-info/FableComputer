# Linear tolerances of the two bit states with and without the drift current.
# Same functions, cells and cases as phase/code/r3_b2.py (round 3, item B2, second code); the drift is a list here.
# T = clock through the top gate -> y = h(L) - h_ref(L) at the carrier (p6core.Lin, linearised full step about the static state).
# For each error in one arm: what it leaves on the difference port for equal bits, as a share of the SUM level |T(s1) - T(s0)|, and
# the size of the error at which that share reaches 10 % (linear scaling).  For the drift of 0.5 the values are those of
# phase/r3/runs/b2.json.  Orchestrating session, 20 December 2026; processor only.
# usage: python lintol.py <out.json> 0,0.5
import sys, os, json, math
HERE = os.path.dirname(os.path.abspath(__file__)); TOP = os.environ.get("DRIFTGATE") or os.path.join(HERE, "..")
sys.path.insert(0, os.path.join(TOP, "phase", "code"))
import numpy as np, torch
torch.set_num_threads(1)
import p6core as P
JT = 0.119222; ST = (136.056, 85.290, 136.056); S0, S1 = -0.20, 0.40
mk = lambda nm, st: P.make_cell(nm, d_top=5e-9, d_S=5e-9, d_back=5e-9, frac=P.FRAC0, st_fixed=st)
nom, lon, src = mk("G1", ST), mk("G1L", tuple(1.01 * x for x in ST)), mk("G1S", (1.01 * ST[0], ST[1], ST[2]))


def T(cell, J, s1, s2=0.0):
    L = P.Lin(cell, J, s1, s2, visc=True); L.steady()
    return L.resp(P.F0, kind="href", W=np.ones(L.g["n"]), W0v=1.0) - 1.0


out = dict(levels=[S0, S1], biases=[])
for f in [float(x) for x in sys.argv[2].split(",")]:
    J = f * JT
    Tn = [T(nom, J, S0), T(nom, J, S1)]; lev = abs(Tn[1] - Tn[0])
    cases = [("source-side level +0.02", 0.02, lambda s: T(nom, J, s + 0.02)), ("drain-side level +0.02", 0.02, lambda s: T(nom, J, s, 0.02)),
             ("whole cell 1 % longer", 0.01, lambda s: T(lon, J, s)), ("source-side S stretch 1 % longer", 0.01, lambda s: T(src, J, s))]
    if f > 0:
        cases.append(("bias +2 %", 0.02, lambda s: T(nom, 1.02 * J, s)))
    rec = dict(bias=f, size=[abs(z) for z in Tn], phase=[math.degrees(np.angle(z)) for z in Tn], sum_level=lev, cases=[])
    print("bias %.1f: answers %.3f and %.3f per unit of clock, %.1f degrees apart, SUM level %.3f" % (f, abs(Tn[0]), abs(Tn[1]), math.degrees(np.angle(Tn[1] / Tn[0])), lev), flush=True)
    for nm, size, fn in cases:
        z = [fn(S0), fn(S1)]; sh = [abs(a - b) / lev for a, b in zip(z, Tn)]
        turn = [math.degrees(np.angle(a / b)) for a, b in zip(z, Tn)]; db = [20 * math.log10(abs(a) / abs(b)) for a, b in zip(z, Tn)]
        rec["cases"].append(dict(case=nm, size=size, share=sh, turn=turn, dB=db, allowed_for_10pc=size * 0.10 / max(sh)))
        print("   %-34s bit 0 %+.2f deg %+.2f dB, bit 1 %+.2f deg %+.2f dB; share of the SUM level %.4f, %.4f; 10 %% at %.4f" % (
            nm, turn[0], db[0], turn[1], db[1], sh[0], sh[1], size * 0.10 / max(sh)), flush=True)
    out["biases"].append(rec)
    json.dump(out, open(sys.argv[1], "w"), indent=1)
