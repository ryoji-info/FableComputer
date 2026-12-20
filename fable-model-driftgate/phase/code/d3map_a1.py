# D3(a) with a '1' drive: CW at A1 (from matrix_td_<cell>.json) at the carrier, viscous, J = 0.7 J_th of the unshifted cell,
# static S-gate shifts on a 0.1 grid (-0.4..0.4: 81 points; the small-signal map has 0.05). Time domain from the Newton
# steady state; phasor of the last 4 carrier periods, settling against the 4 before.
import sys, os, math, json, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np, torch
torch.set_num_threads(1)
import p6core as P
RUNS = os.path.join(HERE, "..", "runs")
cname = sys.argv[1]; TEND = float(sys.argv[2]) if len(sys.argv) > 2 else 250.0
step = float(sys.argv[3]) if len(sys.argv) > 3 else 0.1
OUT = os.path.join(RUNS, "d3map_a1_%s.json" % cname)
lin = json.load(open(os.path.join(RUNS, "matrix_lin.json")))
Jth = [r["J_th"] for r in lin if r["q"] == "Q1" and r["cell"] == cname and r["visc"] == "visc"][0]
A1 = json.load(open(os.path.join(RUNS, "matrix_td_%s.json" % cname)))["A1"]
J7 = 0.7 * Jth
c = {"G0": P.G0, "G1": P.G1}[cname]()
sv = np.round(np.arange(-0.4, 0.4001, step), 4)
rows, meta = [], []
for a in sv:
    for b in sv:
        rows.append(dict(cell=c, J=J7, visc=True, s1=float(a), s2=float(b), drive=dict(kind="cw", amp=A1, ph=0.0)))
        meta.append(dict(s1=float(a), s2=float(b)))
t0 = time.time()
eng = P.TEngine(rows, 240, sample=0.04)
P.log("rows", len(rows), "m", eng.m, "T", TEND, "A1", A1)
res = eng.run(TEND, log=P.log)
pts = []
for i, mm in enumerate(meta):
    t = res["t"][i]; y = res["dh"][i]; um = res["um"][i]
    z1, z0 = P.settle_read(t, y)
    pts.append(dict(mm, Zre=z1.real, Zim=z1.imag, G=abs(z1) / A1, settle_rel=abs(z1 - z0) / max(abs(z1), 1e-30),
                    umax_run=float(um.max()), umax_late=float(um[t > t[-1] - 50].max()), bad=bool(res["bad"][i])))
k0 = [i for i, p in enumerate(pts) if abs(p["s1"]) < 1e-9 and abs(p["s2"]) < 1e-9][0]
zr = complex(pts[k0]["Zre"], pts[k0]["Zim"])
for p in pts:
    z = complex(p["Zre"], p["Zim"])
    p["G_dB_rel"] = 20 * math.log10(max(abs(z), 1e-30) / abs(zr)); p["dphase"] = math.degrees(np.angle(z / zr))
P.save_json(OUT, dict(cell=cname, J=J7, A1=A1, m=eng.m, seconds=time.time() - t0, pts=pts))
P.log("DONE", time.time() - t0)
