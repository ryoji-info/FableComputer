# D3(c) direct check of a chain: 3 cells G1 (viscous, 0.7 J_th) in series with Part V's one-way link (gain g, delay one
# carrier period), CW small signal A = 0.002 at the first clamp. Each cell in setting A or B (equal gain, from d3b_G1.json,
# drop_3). Chains AAA, AAB, ABB, BBB. Prediction: product of the single-cell responses (Lin) and the link factors.
import sys, os, math, json, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np, torch
torch.set_num_threads(1)
import p6core as P
RUNS = os.path.join(HERE, "..", "runs")
OUT = os.path.join(RUNS, "d3c_chain.json")
d3b = json.load(open(os.path.join(RUNS, "d3b_G1.json")))
SA = d3b["drop_3.0"]["A"][:2]; SB = d3b["drop_3.0"]["B"][:2]
lin = json.load(open(os.path.join(RUNS, "matrix_lin.json")))
J7 = 0.7 * [r["J_th"] for r in lin if r["q"] == "Q1" and r["cell"] == "G1" and r["visc"] == "visc"][0]
c = P.G1()
T = {}
for k, s in (("A", SA), ("B", SB)):
    L = P.Lin(c, J7, s[0], s[1], visc=True); L.steady(); T[k] = L.resp()
g = 1.0 / abs(T["A"])
CH = ["AAA", "AAB", "ABB", "BBB"]
rows = []
probe = P.TEngine([dict(cell=c, J=J7, visc=True, s1=SA[0], s2=SA[1]), dict(cell=c, J=J7, visc=True, s1=SB[0], s2=SB[1])], 240)
m = probe.m; del probe
d = 2 * m        # one carrier period
for ch in CH:
    r0 = len(rows)
    for j, k in enumerate(ch):
        s = SA if k == "A" else SB
        r = dict(cell=c, J=J7, visc=True, s1=s[0], s2=s[1], drive=dict(kind="cw", amp=0.002, ph=0.0) if j == 0 else None)
        if j > 0:
            r["links"] = [(r0 + j - 1, g, d)]
        rows.append(r)
TEND = 260.0
t0 = time.time()
eng = P.TEngine(rows, 240, sample=0.04, m=m)
P.log("rows", len(rows), "m", eng.m)
res = eng.run(TEND, log=P.log)
w = P.W0; dt = eng.dt
link = g * np.exp(-1j * w * d * dt)      # one-way link: delay d steps
out = dict(SA=SA, SB=SB, TA=[abs(T["A"]), math.degrees(np.angle(T["A"]))], TB=[abs(T["B"]), math.degrees(np.angle(T["B"]))], g=g, chains=[])
for ci, ch in enumerate(CH):
    i = 3 * ci + 2
    z1, z0 = P.settle_read(res["t"][i], res["dh"][i])
    pred = 0.002 * np.prod([T[k] for k in ch]) * link ** 2
    out["chains"].append(dict(chain=ch, Z=[abs(z1), math.degrees(np.angle(z1))], pred=[abs(pred), math.degrees(np.angle(pred))],
                              settle_rel=abs(z1 - z0) / abs(z1), umax=float(res["um"][3 * ci:3 * ci + 3].max())))
zA = complex(*[out["chains"][0]["Z"][0] * math.cos(math.radians(out["chains"][0]["Z"][1])), out["chains"][0]["Z"][0] * math.sin(math.radians(out["chains"][0]["Z"][1]))])
for o in out["chains"]:
    z = o["Z"][0] * np.exp(1j * math.radians(o["Z"][1]))
    o["dphase_vs_AAA"] = math.degrees(np.angle(z / zA)); o["dG_dB_vs_AAA"] = 20 * math.log10(abs(z) / abs(zA))
P.save_json(OUT, out)
print(json.dumps(out, indent=1))
P.log("DONE", time.time() - t0)
