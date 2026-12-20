# Common matrix, time domain: Q4 (CW compression at 0.7 J_th, viscous) for one cell (argv[1]), plus a time-domain check
# of the linear Q3 (A = 0.002). Rows start from the Newton steady state with the drift on; settling is checked by
# comparing the phasor of the last 4 carrier periods with that of the 4 before.
import sys, os, math, json, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np, torch
torch.set_num_threads(1)
import p6core as P
RUNS = os.path.join(HERE, "..", "runs")
cname = sys.argv[1]
TEND = float(sys.argv[2]) if len(sys.argv) > 2 else 500.0
OUT = os.path.join(RUNS, "matrix_td_%s.json" % cname)
lin = json.load(open(os.path.join(RUNS, "matrix_lin.json")))
JT = {(r["cell"], r["visc"]): r["J_th"] for r in lin if r["q"] == "Q1"}
cell = {"GI": P.GI, "G0": P.G0, "G1": P.G1}[cname]()
J7 = 0.7 * JT[(cname, "visc")]
AS = [0.002, 0.003, 0.005, 0.007, 0.01, 0.014, 0.0197, 0.03, 0.05]
rows, meta = [], []
for A in AS:
    rows.append(dict(cell=cell, J=J7, visc=True, drive=dict(kind="cw", amp=A, ph=0.0)))
    meta.append(dict(cell=cname, visc="visc", q="Q4", A=A, J=J7))
t0 = time.time()
eng = P.TEngine(rows, 240, sample=0.04)
P.log(cname, "rows", len(rows), "m", eng.m, "T", TEND)
res = eng.run(TEND, log=P.log)
out = dict(m=eng.m, dt=eng.dt, nsteps=res["nsteps"], seconds=time.time() - t0, J=J7, Jth=JT[(cname, "visc")], rows=[])
for i, mm in enumerate(meta):
    t = res["t"][i]; y = res["dh"][i]; um = res["um"][i]
    o = dict(mm); o["bad"] = bool(res["bad"][i]); o["umax_run"] = float(um.max())
    z1, z0 = P.settle_read(t, y)
    o.update(G=abs(z1) / mm["A"], ph=math.degrees(np.angle(z1)), settle_rel=abs(z1 - z0) / abs(z1),
             umax_late=float(um[t > t[-1] - 50].max()))
    out["rows"].append(o)
G = np.array([o["G"] for o in out["rows"]]); A = np.array(AS)
dB = 20 * np.log10(G / G[0])
k = np.where(dB < -1.0)[0]
if len(k) and k[0] > 0:
    j = k[0]
    la = np.log(A[j - 1]) + (np.log(A[j]) - np.log(A[j - 1])) * (-1.0 - dB[j - 1]) / (dB[j] - dB[j - 1])
    out["A1"] = float(np.exp(la))
else:
    out["A1"] = None
out["dB_vs_small"] = dB.tolist()
P.save_json(OUT, out)
np.savez_compressed(os.path.join(RUNS, "matrix_td_%s_traces.npz" % cname), t=res["t"], dh=res["dh"], um=res["um"])
P.log("DONE A1 =", out["A1"], time.time() - t0)
