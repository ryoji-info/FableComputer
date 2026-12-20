# As matrix_td.py (Q4, CW compression at 0.7 J_th, viscous), several cells in one batch: argv[1] = "GI,G0", argv[2] = T.
# Writes runs\matrix_td_<cell>.json per cell (same format as matrix_td.py).
import sys, os, math, json, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np, torch
torch.set_num_threads(1)
import p6core as P
RUNS = os.path.join(HERE, "..", "runs")
cells = sys.argv[1].split(",")
TEND = float(sys.argv[2]) if len(sys.argv) > 2 else 250.0
lin = json.load(open(os.path.join(RUNS, "matrix_lin.json")))
JT = {(r["cell"], r["visc"]): r["J_th"] for r in lin if r["q"] == "Q1"}
AS = [0.002, 0.003, 0.005, 0.007, 0.01, 0.014, 0.0197, 0.03, 0.05]
rows, meta = [], []
for cname in cells:
    cell = {"GI": P.GI, "G0": P.G0, "G1": P.G1}[cname]()
    J7 = 0.7 * JT[(cname, "visc")]
    for A in AS:
        rows.append(dict(cell=cell, J=J7, visc=True, drive=dict(kind="cw", amp=A, ph=0.0)))
        meta.append(dict(cell=cname, visc="visc", q="Q4", A=A, J=J7))
t0 = time.time()
eng = P.TEngine(rows, 240, sample=0.04)
P.log(cells, "rows", len(rows), "m", eng.m, "T", TEND)
res = eng.run(TEND, log=P.log)
for cname in cells:
    out = dict(m=eng.m, dt=eng.dt, nsteps=res["nsteps"], seconds=time.time() - t0, J=0.7 * JT[(cname, "visc")],
               Jth=JT[(cname, "visc")], T=TEND, rows=[])
    for i, mm in enumerate(meta):
        if mm["cell"] != cname:
            continue
        t = res["t"][i]; y = res["dh"][i]; um = res["um"][i]
        o = dict(mm); o["bad"] = bool(res["bad"][i]); o["umax_run"] = float(um.max())
        z1, z0 = P.settle_read(t, y)
        o.update(G=abs(z1) / mm["A"], ph=math.degrees(np.angle(z1)), settle_rel=abs(z1 - z0) / abs(z1),
                 umax_late=float(um[t > t[-1] - 50].max()))
        out["rows"].append(o)
    G = np.array([o["G"] for o in out["rows"]]); A = np.array(AS)
    dB = 20 * np.log10(G / G[0])
    k = np.where(dB < -1.0)[0]
    out["A1"] = None
    if len(k) and k[0] > 0:
        j = k[0]
        la = np.log(A[j - 1]) + (np.log(A[j]) - np.log(A[j - 1])) * (-1.0 - dB[j - 1]) / (dB[j] - dB[j - 1])
        out["A1"] = float(np.exp(la))
    out["dB_vs_small"] = dB.tolist()
    P.save_json(os.path.join(RUNS, "matrix_td_%s.json" % cname), out)
P.log("DONE", time.time() - t0)
