# Round 3, R3: the clamp drive of the output cells X_S and X_C from the stored drain waves of the arm rows (job A, group
# D1_R3), by Part V's link formula as BRIEF5 R3 writes it:
#   drive = sum over links of g [y_i(t - d) - mean of y_i over the two carrier periods before t - d]
#   X_S: A with d = 1 carrier period, B with d = 1.5 carrier periods, gain g_D;  X_C: A and B with d = 1 period, gain g_P.
# g_D = A_clk / max |Z_D[k]|, g_P = A_clk / max |Z_P[k]| over the counted slots of D1's noise-free tuning row (job A,
# group G09, E6) at D1's read end. The arms are not acted on by the output cells, so this is exact up to the
# interpolation of the stored waves (sampled every 32 steps = 0.0369 units, 109 samples per carrier period; linear).
# Writes r3\runs\links_R3.npz (tab: one row per output cell, dt, the index map) and r3\runs\links_R3.json.
import sys, os, json, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np
import r3_read as RR
from va_h_core import F0
RUNS = RR.RUNS
TC = 1.0 / F0
TPAD = float(sys.argv[1]) if len(sys.argv) > 1 else 1600.0
d, rows = RR.load_rows(os.path.join(RUNS, "arm_A.json"))
ax = json.load(open(os.path.join(RUNS, "axes_r3.json")))["D1"]; j = ax["j"]
nf = rows["G09"][("nf", 0)]
ZD, ZP = RR.ports(nf["A"], nf["B"], j)
A_clk = nf["A"]["A_clk"]
gD = A_clk / float(np.max(np.abs(ZD))); gP = A_clk / float(np.max(np.abs(ZP)))
z = np.load(os.path.join(RUNS, "arm_A_y.npz"))
tt = z["t"]; Y = z["y"]; idx = list(z["idx"])
dts = float(tt[1] - tt[0])
assert abs(tt[0] - dts) < 1e-9 * dts + 1e-12
tau = np.arange(0, int(TPAD / dts) + 2) * dts
meta = [d["rows"][i] for i in idx]


def link(y, dly):
    yu = np.concatenate([[0.0], y])                     # y(0) = 0: every arm row starts from its rest state
    tu = np.concatenate([[0.0], tt])
    s = tau - dly
    ys = np.interp(s, tu, yu, left=0.0, right=0.0)
    Yc = np.concatenate([[0.0], np.cumsum(0.5 * (yu[1:] + yu[:-1]) * np.diff(tu))])
    Yi = lambda x: np.interp(x, tu, Yc, left=0.0, right=Yc[-1])
    mean = (Yi(s) - Yi(s - 2 * TC)) / (2 * TC)
    return ys - mean


tab = []; imap = []
byrow = {}
for k, m in enumerate(meta):
    if m["group"] != "D1_R3": continue
    byrow.setdefault((m["kind"], m["row"]), {})[m["arm"]] = k
for key in sorted(byrow, key=lambda kk: kk[1]):
    kA = byrow[key]["A"]; kB = byrow[key]["B"]
    yA = Y[kA]; yB = Y[kB]
    xs = gD * (link(yA, TC) + link(yB, 1.5 * TC))
    xc = gP * (link(yA, TC) + link(yB, TC))
    imap.append(dict(kind=key[0], row=key[1], mult=meta[kA]["mult"], iS=len(tab), iC=len(tab) + 1))
    tab.append(xs); tab.append(xc)
tab = np.array(tab)
np.savez(os.path.join(RUNS, "links_R3.npz"), tab=tab, dt=dts)
json.dump(dict(g_D=gD, g_P=gP, A_clk=A_clk, maxZD=float(np.max(np.abs(ZD))), maxZP=float(np.max(np.abs(ZP))), t_r=ax["t_r"],
               j=j, Tc=TC, dts=dts, imap=imap, max_abs_drive_nf=[float(np.abs(tab[0]).max()), float(np.abs(tab[1]).max())]),
          open(os.path.join(RUNS, "links_R3.json"), "w"), indent=1)
print("g_D %.4f g_P %.4f rows %d max drive nf %.4f %.4f" % (gD, gP, len(imap), np.abs(tab[0]).max(), np.abs(tab[1]).max()))
