# -*- coding: utf-8 -*-
"""p2_row8h.py (lane physics, Part VIII): as p2_row8g.py (rows of 16 hot cells with noise on the graphics card, weights that stay, Part VII's burst, two slots), for
  "two bits" (strips held): every slot carries a digit d = -3, -1, +1 or +3 (uniform).  Size of the clock: 1 for |d| = 3 and g1 for |d| = 1, with g1 from the table of clock sizes that the kinetic program itself gives for the hot arm (p2_cell8_A_*.json: along the axis one third of a step);
  "open": the sign of the burst as input, strips not held (77 % of the free voltage), as in p2_row8g.py, with other random numbers.
Twins without noise: H and L with the four histories of two sizes; every open row once more without noise.  The engine is the one tested in p2_row8g.py (t_gpu8.json).   -> p2_row8h_<seed>.json
usage: python common/with_gpu.py physics_two <PY_VENV> -B -X utf8 p2_row8h.py <rows with two bits> <open rows with the sign> [seed]        (rows of 16 cells per friction time)"""
import json
import os
import sys
import time

for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[v] = "1"
import numpy as np
from scipy.interpolate import PchipInterpolator

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kin8g as kg
from kin8g import k8, torch

torch.set_num_threads(1)
G2, GO = int(sys.argv[1]), int(sys.argv[2])
SEED = int(sys.argv[3]) if len(sys.argv) > 3 else 12
H, L = (1.0, 0.2), (-0.2, 1.0)
T2 = {0.85: "85", 0.40: "40"}
K, NS, n = 16, 2, 32
c = lambda z: complex(*z)
now = lambda: time.strftime("%Y-%m-%d %H:%M:%S")
F = [r for r in json.load(open(os.path.join(HERE, "p7", "p2_field.json"))) if r["strip_nm"] == 46 and r["n"] == 1 and r["gap_nm"] == 0.0 and r["load_fF"] == 0.0][0]
g0, cs, LOAD = F["mV_per_unit_of_the_mean"], F["source_fF"], 1.8
SH = n * cs / (n * cs + LOAD)


def say(s):
    print(s, flush=True)


# size of the clock for a third of a step, from the hot arm's own table
g1 = {}
for tau in (0.85, 0.40):
    d = json.load(open(os.path.join(HERE, "p2_cell8_A_%s.json" % T2[tau])))
    ix = {r["name"]: i for i, r in enumerate(d["rows"])}
    z = lambda nm: c(d["S"][ix[nm]][0])
    st = z("H g 1.000") - z("L g 1.000")
    gs = [0.15, 0.25, 1 / 3, 0.5, 2 / 3, 0.8, 1.0]
    g1[tau] = float(PchipInterpolator([0.0] + [((z("H g %.3f" % g) - z("L g %.3f" % g)) / st).real for g in gs], [0.0] + gs)(1 / 3))
rng = np.random.default_rng(SEED)
rows, gate, meta, cells = [], [], [], []


def add(tau, lv, g, m, noise, group=None, weight=1.0, gam=0.0):
    rows.append(dict(lam=H if lv == "H" else L, A=k8.NOMS[tau], tau=tau, group=group or "own %05d" % len(rows), weight=weight, gam=gam, kc=0.0))
    gate.append(g)
    meta.append(dict(m, tau=tau, level=lv, gate=[float(v) for v in g], noise=noise))


for tau in (0.85, 0.40):
    for lv in "HL":
        for a_ in (1.0, g1[tau]):
            for b_ in (1.0, g1[tau]):
                add(tau, lv, (a_, b_), dict(kind="twin"), 0.0)
    for kind, GR in (("two bits", G2), ("open", GO)):
        for q in range(GR):
            t = rng.integers(-1, 2, K)
            dg = 2 * rng.integers(-2, 2, (K, NS)) + 1 if kind == "two bits" else 3 * (2 * rng.integers(0, 2, (K, NS)) - 1)       # digits -3, -1, 1, 3 ; or -3, 3
            x = np.where(np.abs(dg) == 3, 1.0, g1[tau]) * np.sign(dg)
            zz, share = 0, {}
            for j in range(K):
                if t[j] == 0:
                    lp = ln = "HL"[zz % 2]
                    zz += 1
                else:
                    lp, ln = ("H", "L") if t[j] > 0 else ("L", "H")
                for arm, lv, g in (("P", lp, x[j]), ("N", ln, -x[j])):
                    m = dict(kind=kind, row=q, cell=j, arm=arm)
                    if kind == "open":
                        add(tau, lv, g, m, 1.0, "open %s %d" % (tau, q), 1 / n, g0 * SH)
                        key = (lv, tuple(float(v) for v in g))
                        share[key] = share.get(key, 0) + 1
                    else:
                        add(tau, lv, g, m, 1.0)
            for (lv, g), k in share.items():
                add(tau, lv, g, dict(kind="open twin", row=q, arms=k), 0.0, "free %s %d" % (tau, q), k / n, g0 * SH)
            cells.append(dict(tau=tau, kind=kind, row=q, trits=t.tolist(), digits=dg.tolist(), signs=np.sign(dg).tolist(), count_thirds=(t @ dg).tolist(), count=[int(v) for v in (t @ np.sign(dg))], not_zero=int((t != 0).sum())))
say("%s ; torch %s, %s ; clock for a third of a step %.4f (0.85 ps), %.4f (0.40 ps)" % (now(), torch.__version__, torch.cuda.get_device_name(0), g1[0.85], g1[0.40]))
gate = np.array(gate, float)
a = kg.Arm8g(rows, tau=0.85, dx=7.3, dt=0.005, dp=1 / 3, noise=[m["noise"] for m in meta], seed=SEED)
say("%s ; %d arm rows, grid %d x %d x %d, noise scale 1, seed %d ; open strips follow %.1f %% of their free voltage" % (now(), a.B, a.N, a.npx, a.npy, SEED, 100 * SH))
rd = [s * k8.SLOT + 10.6 for s in range(NS)]
beg = now()
o = a.go(k8.bursts(gate), rd[-1], reads=rd, log=True, trace=False)
json.dump(dict(program="kin8g.py", label="in-model, one program (kinetic), with noise", engine="graphics card, 32 bit", torch=torch.__version__, generator="numpy default_rng (trits, digits), torch cuda generator (noise)", seed=SEED, g1={"%.2f" % k: v for k, v in g1.items()}, grid=dict(N=a.N, dx=a.dx, dt=a.dt, dp=a.dp), slots=NS, reads=rd, load_fF=LOAD, follows=SH,
               meta=meta, cells=cells, S=k8.cx(o["S"]), Vs=k8.cx(o["Vs"]), T=o["T"].tolist(), P=o["P"].tolist(), u=o["u"].tolist(), nmin=o["nmin"].tolist(), seconds=o["seconds"], steps=o["steps"], memory_GB=kg.used(), begun=beg, written=now()), open(os.path.join(HERE, "p2_row8h_%d.json" % SEED), "w"))
say("%s ; done: %d steps, %.0f s (%.0f ms per step), %.1f GB ; speed up to %.3f, density at least %.3f" % (now(), o["steps"], o["seconds"], 1e3 * o["seconds"] / o["steps"], kg.used(), o["u"].max(), o["nmin"].min()))
