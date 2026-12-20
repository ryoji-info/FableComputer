# D5: largest fluid speed for a CW of A = 0.0197 at the carrier, 0.7 J_th (viscous), for each stack of d56_lin.py (D5 rows).
import sys, os, math, json, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np, torch
torch.set_num_threads(1)
import p6core as P
RUNS = os.path.join(HERE, "..", "runs")
OUT = os.path.join(RUNS, "d56_td.json")
TEND = float(sys.argv[1]) if len(sys.argv) > 1 else 200.0
nm = 1e-9
KW = {"2/2/2 (G0)": dict(d_top=2 * nm, d_S=2 * nm, d_back=2 * nm, frac=439 / 576.6),
      "3/3/3": dict(d_top=3 * nm, d_S=3 * nm, d_back=3 * nm, frac=439 / 576.6),
      "5/5/5": dict(d_top=5 * nm, d_S=5 * nm, d_back=5 * nm, frac=439 / 576.6),
      "10/2/2": dict(d_top=10 * nm, d_S=2 * nm, d_back=2 * nm, frac=439 / 576.6),
      "10/5/5": dict(d_top=10 * nm, d_S=5 * nm, d_back=5 * nm, frac=439 / 576.6),
      "GI": dict(gi=True)}
lin = {r["name"]: r for r in json.load(open(os.path.join(RUNS, "d56_lin.json")))}
rows, meta = [], []
for name, kw in KW.items():
    c = P.make_cell(name, **kw)
    rows.append(dict(cell=c, J=lin[name]["J7"], visc=True, drive=dict(kind="cw", amp=0.0197, ph=0.0)))
    meta.append(name)
t0 = time.time()
eng = P.TEngine(rows, 240, sample=0.04)
P.log("rows", len(rows), "m", eng.m, "T", TEND)
res = eng.run(TEND, log=P.log)
out = dict(m=eng.m, T=TEND, rows=[])
for i, name in enumerate(meta):
    t = res["t"][i]; y = res["dh"][i]; um = res["um"][i]
    z1, z0 = P.settle_read(t, y)
    out["rows"].append(dict(name=name, A=0.0197, G=abs(z1) / 0.0197, ph=math.degrees(np.angle(z1)), settle_rel=abs(z1 - z0) / abs(z1),
                            umax=float(um.max()), umax_late=float(um[t > t[-1] - 50].max()), margin=1 - float(um.max()) / 0.429,
                            G_small=lin[name]["G7"], compression_dB=20 * math.log10(abs(z1) / 0.0197 / lin[name]["G7"])))
P.save_json(OUT, out)
print(json.dumps(out, indent=1))
P.log("DONE", time.time() - t0)
