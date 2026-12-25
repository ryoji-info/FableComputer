# -*- coding: utf-8 -*-
"""E2(i): the arm's answer to a graded level, noise-free, law G.  Rows held at lam = 0, 0.1 ... 1 (4 slots, the last two are compared), and one row that switches through the bits of Part VI's order (inputs a and b of the 17 slots, one row each) to get axis, threshold and M under switching.
As e2_graded.py, for the early read ends of e2_reads.py (14.864 to 42.864).
usage: e2_graded_reads.py <arm> <friction ps> <grid> <out name> <clock> [<clock> ...]"""
from e2_tools import *

arm, tps, grid, name = sys.argv[1], float(sys.argv[2]), sys.argv[3], sys.argv[4]
CL = [float(v) for v in sys.argv[5:]]
RR = [14.864 + 4.0 * k for k in range(8)]
t0, out = time.time(), []
L = np.linspace(0, 1, 11)
f8 = torch.float64
lam = np.repeat(np.tile(L, len(CL))[:, None], 4, 1)
r = run_arm(arm, np.repeat(CL, 11), lam, m=grid, prec=f8, tps=tps, reads=RR)
sw = np.array([[b[0] for b in SEQ], [b[1] for b in SEQ]], float)
q = run_arm(arm, np.repeat(CL, 2), np.tile(sw, (len(CL), 1)), m=grid, prec=f8, tps=tps, reads=RR)
for i, c in enumerate(CL):
    Y = r["y"][3, :, 11 * i:11 * i + 11]                                               # [read, lam] last slot
    settle = np.abs(r["y"][3, :, 11 * i:11 * i + 11] - r["y"][2, :, 11 * i:11 * i + 11]).max()
    S = q["y"][1:, :, 2 * i:2 * i + 2]                                                 # [slot, read, row]
    bits = sw.T[1:].astype(bool)
    for j, te in enumerate(RR):
        a, th, M = axis_of(S[:, j][~bits], S[:, j][bits])
        x = proj(Y[j], a, th)
        s = np.gradient(x, L) / (2 * M)
        out.append(dict(arm=arm, tau_ps=tps, grid=grid, clock=c, read_end=te, axis=[a.real, a.imag], threshold=float(th), M=float(M), wave=float(abs(Y[j][10] - Y[j][0])), x_over_M=(x / M).tolist(), across=(np.imag(Y[j] * np.conj(a)) / M).tolist(), slope=s.tolist(), slope_mid=float((x[6] - x[4]) / 0.2 / (2 * M)),
                        slope_max=float(s.max()), slope_min=float(s.min()), umax=float(max(r["umax"][11 * i:11 * i + 11].max(), q["umax"][2 * i:2 * i + 2].max())), hmin=float(min(r["hmin"][11 * i:11 * i + 11].min(), q["hmin"][2 * i:2 * i + 2].min())), settled=float(settle),
                        Y=[[float(z.real), float(z.imag)] for z in Y[j]], switching=[[float(z.real), float(z.imag)] for z in S[:, j].ravel()]))
        o = out[-1]
        print("%s clock %.3f read end %.3f: M %.4f, |Z1-Z0| held %.4f, speed %.3f, density %.2f | x/M %s | slope at 0.5: %.2f, largest %.2f, smallest %.2f" % (arm, c, te, M, o["wave"], o["umax"], o["hmin"], np.round(x / M, 2), o["slope_mid"], o["slope_max"], o["slope_min"]), flush=True)
print("%.0f s, %d steps per period" % (time.time() - t0, r["npp"]))
dump(out, "e2_graded_reads_%s.json" % name)
