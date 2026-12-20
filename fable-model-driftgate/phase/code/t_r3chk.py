# Round 3: short check that R3Engine with edge EH steps exactly as round 2's R2Engine (G06 arm A, noise-free, and G09 arm B
# with thermal noise), CPU, 122 units (past the edge at 112.58, the first one between unequal levels); E6 shown for contrast.
import sys, os, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np, torch
import p6core as P, r2core as R2, r3core as R3
JT = 0.119222
BITA = [0, 0, 0, 0, 1, 0, 1, 0, 0, 1, 0, 1, 1, 1, 1, 1, 0]
BITB = [0, 0, 1, 0, 0, 0, 1, 1, 1, 0, 1, 1, 0, 0, 1, 1, 0]
c = P.G1()
r1 = dict(cell=c, J=0.7 * JT, l1=[0.4 if b else 0.0 for b in BITA], l2=[0.4 if b else 0.0 for b in BITA],
          clk=dict(amp=0.040, mode="tg", win=True), noise=None)
r2 = dict(cell=c, J=0.5 * JT, l1=[0.4 if b else -0.2 for b in BITB], l2=[0.0] * 17,
          clk=dict(amp=0.060, mode="tg", win=True), noise=dict(amp=0.00384, seed=109011))
TE = 122.0
a = R2.R2Engine([r1, r2], dev="cpu", m=1751).run(TE)
b = R3.R3Engine([dict(r1, edge="EH"), dict(r2, edge="EH")], dev="cpu", m=1751).run(TE)
e = R3.R3Engine([dict(r1, edge="E6"), dict(r2, edge="E6")], dev="cpu", m=1751).run(TE)
d_eh = float(np.max(np.abs(a["y"] - b["y"]))); d_um = float(np.max(np.abs(a["um"] - b["um"])))
d_e6 = float(np.max(np.abs(a["y"] - e["y"])))
print("EH vs round 2: max |dy| %.3e, max d um %.3e ; E6 vs round 2: max |dy| %.3e (steps %d)" % (d_eh, d_um, d_e6, a["nsteps"]))
json.dump(dict(EH_vs_r2_dy=d_eh, EH_vs_r2_dum=d_um, E6_vs_r2_dy=d_e6, nsteps=a["nsteps"], t_end=TE),
          open(os.path.join(HERE, "..", "r3", "runs", "t_r3chk.json"), "w"), indent=1)

