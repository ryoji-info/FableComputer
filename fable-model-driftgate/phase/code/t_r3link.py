# Round 3, R3 check: an output cell fed from a stored arm wave (r3core.R3Engine + the link formula of r3_links.py) against a
# direct coupled run with the round-1 engine's one-way link (p6core.TEngine, links). Noise-free, CPU, 4 slots.
# Arm: G1, 0.5 J_th, static source-side level -0.20, clamp clock 0.06 in Part V's slot window in every slot.
# Output cell: unshifted G1, 0.5 J_th, link gain g = 1.0, delay 1 carrier period.
import sys, os, json, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np, torch
torch.set_num_threads(1)
import p6core as P, r3core as R3
from va_h_core import F0
JT = 0.119222; J = 0.5 * JT; TC = 1.0 / F0; G = 1.0; A = 0.06; NS = 4
TEND = NS * P.SLOT + 1.0
c = P.G1()
# direct coupled run (round-1 engine)
from va_h_core import TP
ld = int(round(TC / (TP / 1751))) - 1
eng1 =P.TEngine([dict(cell=c, J=J, s1=-0.20, s2=0.0, drive=dict(kind="bits", amp=A, bits=[1] * NS)),
                  dict(cell=c, J=J, s1=0.0, s2=0.0, links=[(0, G, ld)])], m=1751, sample=0.02)
r1 = eng1.run(TEND)
# stored-wave route (round-3 engine)
arm = dict(cell=c, J=J, l1=[-0.20] * NS, l2=[0.0] * NS, clk=dict(amp=A, mode="clamp", win=True), noise=None)
ra = R3.R3Engine([arm], dev="cpu", m=1751).run(TEND)
tt = ra["t"][0]; y = ra["y"][0]; dts = float(tt[1] - tt[0])
tau = np.arange(0, int((TEND + 5) / dts) + 2) * dts
yu = np.concatenate([[0.0], y]); tu = np.concatenate([[0.0], tt])
dly = (ld + 1) * eng1.dt
s = tau - dly
Yc = np.concatenate([[0.0], np.cumsum(0.5 * (yu[1:] + yu[:-1]) * np.diff(tu))])
Yi = lambda x: np.interp(x, tu, Yc, left=0.0, right=Yc[-1])
tab = G * (np.interp(s, tu, yu, left=0.0, right=0.0) - (Yi(s) - Yi(s - 2 * TC)) / (2 * TC))
out = dict(cell=c, J=J, l1=[0.0] * NS, l2=[0.0] * NS, clk=dict(amp=0.0, mode="none"), noise=None, ext=0)
ro = R3.R3Engine([out], dev="cpu", m=1751, ext_tab=tab[None], ext_dt=dts).run(TEND)
RT = [38.864, 42.864, 46.864, 50.864, 54.864]
Za1 = R3.slot_phasors(r1["t"][0], r1["dh"][0], NS, RT, P.SLOT); Zo1 = R3.slot_phasors(r1["t"][1], r1["dh"][1], NS, RT, P.SLOT)
Za3 = R3.slot_phasors(tt, y, NS, RT, P.SLOT); Zo3 = R3.slot_phasors(ro["t"][0], ro["y"][0], NS, RT, P.SLOT)
res = dict(arm_max_rel=float(np.max(np.abs(Za1 - Za3)) / np.max(np.abs(Za1))), out_max_rel=float(np.max(np.abs(Zo1 - Zo3)) / np.max(np.abs(Zo1))),
           out_abs_direct=[float(abs(z)) for z in Zo1[1:, 1]], out_abs_stored=[float(abs(z)) for z in Zo3[1:, 1]],
           out_dphase_deg=[float(math.degrees(np.angle(a / b))) for a, b in zip(Zo3[1:, 1], Zo1[1:, 1])], delay=dly, ld=ld, dts=dts)
print(res)
json.dump(res, open(os.path.join(HERE, "..", "r3", "runs", "t_r3link.json"), "w"), indent=1)
