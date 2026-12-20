# Common matrix Q5: Part V's slot window at 0.7 J_th (viscous), a burst of A1 in the slots with bits 1,0,0,1,1,0;
# |Z| per slot by read rule R1 (the carrier period ending 8 units before the window closes), what is left at the end of
# each slot, and the largest fluid speed per slot. Cells given on the command line (A1 from matrix_td_<cell>.json).
import sys, os, math, json, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np, torch
torch.set_num_threads(1)
import p6core as P
RUNS = os.path.join(HERE, "..", "runs")
cells = sys.argv[1:]
OUT = os.path.join(RUNS, "matrix_q5_%s.json" % "_".join(cells))
lin = json.load(open(os.path.join(RUNS, "matrix_lin.json")))
JT = {(r["cell"], r["visc"]): r["J_th"] for r in lin if r["q"] == "Q1"}
S = P.SLOT
BITS = [1, 0, 0, 1, 1, 0]
rows, meta = [], []
for cname in cells:
    td = json.load(open(os.path.join(RUNS, "matrix_td_%s.json" % cname)))
    A1 = td["A1"]
    cell = {"GI": P.GI, "G0": P.G0, "G1": P.G1}[cname]()
    J7 = 0.7 * JT[(cname, "visc")]
    rows.append(dict(cell=cell, J=J7, visc=True, drive=dict(kind="bits", amp=A1, ph=0.0, bits=BITS, slot=S, duty=0.8, edge=4.0, off=0.0)))
    meta.append(dict(cell=cname, visc="visc", q="Q5", A1=A1, J=J7, bits=BITS))
TEND = len(BITS) * S + 1.0
t0 = time.time()
eng = P.TEngine(rows, 240, sample=0.04)
res = eng.run(TEND, log=P.log)
per = 1 / P.F0
out = dict(m=eng.m, dt=eng.dt, seconds=time.time() - t0, rows=[])
for i, mm in enumerate(meta):
    t = res["t"][i]; y = res["dh"][i]; um = res["um"][i]
    o = dict(mm); o["bad"] = bool(res["bad"][i]); o["umax_run"] = float(um.max())
    sl = []
    for k in range(len(BITS)):
        b = k * S + 0.8 * S - 8.0
        z = P.fitZ(t, y, b - per, b)
        tb = (k + 1) * S - per; zo = P.fitZ(t, y, tb, tb + per)
        msk = (t >= k * S) & (t < (k + 1) * S)
        sl.append(dict(bit=BITS[k], Z=abs(z), G=abs(z) / mm["A1"], ph=math.degrees(np.angle(z)), Z_slot_end=abs(zo),
                       um=float(um[msk].max())))
    o["slots"] = sl
    out["rows"].append(o)
P.save_json(OUT, out)
np.savez_compressed(OUT.replace(".json", "_traces.npz"), t=res["t"], dh=res["dh"], um=res["um"])
P.log("DONE", time.time() - t0)
