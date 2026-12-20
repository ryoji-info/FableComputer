# F1 part 2 (one code): the linear burst. For each state of each grid point, the linearised one-step map (p6core.Lin,
# m = 1751 as the grid run) driven by ONE top-gate clock burst (Part V's window, amplitude A_clk) from rest; y = x_drain -
# u(t). Phasor over the carrier period ending at each read end, against the steady linear level |T_tg| A_clk.
# Then, with the noise-free tuning rows (r2\runs\arm_tune.json): the mean and the range of |Z| per arm state at the chosen
# t_r (compression = TD mean / linear burst; memory = range over the slots of the same state).
import sys, os, json, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np, torch
torch.set_num_threads(1)
import p6core as P, r2core as R2
import r2_mkcfg as MK
R2D = os.path.join(HERE, "..", "r2")
OUT = os.path.join(R2D, "runs", "f1_burst.json")
JT = 0.119222; M = 1751
cell = P.G1()
RT = [38.864, 42.864, 46.864, 50.864, 54.864]
grid = {r["point"]: r for r in json.load(open(os.path.join(R2D, "grid.json")))}
arm = json.load(open(os.path.join(R2D, "runs", "arm_tune.json")))
out = {}
for i in range(1, 11):
    n, f, gts, s0, s1, a = MK.PTS[i - 1]
    J = f * JT; rec = dict(point=n, states={})
    jr = RT.index(grid[n]["t_r"])
    nfA = [r for r in arm["rows"] if r["point"] == n and r["kind"] == "nf" and r["arm"] == "A"][0]
    nfB = [r for r in arm["rows"] if r["point"] == n and r["kind"] == "nf" and r["arm"] == "B"][0]
    for lab, s in (("s0", s0), ("s1", s1)):
        L = P.Lin(cell, J, s, s if gts == "both" else 0.0, visc=True, m=M); L.steady()
        A = L.A; bR, bC = L.bvec("href", np.ones(L.g["n"]), 1.0)
        dt = L.dt; nst = int(math.ceil(RT[-1] / dt)) + 2
        x = np.zeros(L.N); ys = np.zeros(nst); ts = np.zeros(nst)
        tt = np.arange(nst + 1) * dt
        k = np.floor(tt / P.SLOT)
        def u(t):
            xs = t - np.floor(t / P.SLOT) * P.SLOT
            e = np.where(xs < 4.0, 0.5 * (1 - np.cos(math.pi * xs / 4.0)),
                         np.where(xs > 0.8 * P.SLOT - 4.0, 0.5 * (1 - np.cos(math.pi * (0.8 * P.SLOT - xs) / 4.0)), 1.0))
            e = np.where((xs >= 0) & (xs < 0.8 * P.SLOT), e, 0.0)
            return a * e * np.sin(P.W0 * t)
        uh = u(tt + 0.5 * dt); u0 = u(tt)
        for j in range(nst):
            x = A @ x + bR * uh[j] + bC * u0[j]
            ys[j] = x[L.n - 1] - u0[j + 1]; ts[j] = tt[j + 1]
        zb = [abs(R2.fitZ(ts, ys, e - 1 / P.F0, e)) for e in RT]
        T0 = L.resp(P.F0, kind="href", W=np.ones(L.g["n"]), W0v=1.0) - 1.0
        bit = 0 if lab == "s0" else 1
        zA = [abs(complex(*nfA["Z"][k_][jr])) for k_ in range(1, 17) if nfA["bits"][k_] == bit]
        zB = [abs(complex(*nfB["Z"][k_][jr])) for k_ in range(1, 17) if nfB["bits"][k_] == bit]
        zz = np.array(zA + zB)
        rec["states"][lab] = dict(s=s, steady=abs(T0) * a, burst=zb, burst_at_tr=zb[jr], burst_factor=zb[jr] / (abs(T0) * a),
                                  td_mean=float(zz.mean()), td_min=float(zz.min()), td_max=float(zz.max()),
                                  compression=float(zz.mean()) / zb[jr], memory_range=float((zz.max() - zz.min()) / zz.mean()),
                                  sigma=L.eig()["sigma"])
        P.log(n, lab, rec["states"][lab])
    out[n] = rec
    P.save_json(OUT, out)
P.log("DONE")
