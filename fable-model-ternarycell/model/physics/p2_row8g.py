# -*- coding: utf-8 -*-
"""p2_row8g.py (lane physics, Part VIII): whole rows of 16 hot ternary cells with thermal noise in the kinetic program, on the graphics card (kin8g.py).
Stage 1, engine (plan, amendment A1, item 4): the 24 rows of p2_cell8_A (other levels, clock sizes 0.15 to 1, slower cooling) at both friction times and the 4 rows of p2_cell8_B (arms 1 % shorter and longer), same grid,
         against the numbers that the processor's engine has stored; the 24 rows of 0.85 ps once more with 64-bit numbers.  -> t_gpu8.json.  If a row is off by more than 1e-3 steps the program stops.
Stage 2, time per step for a few hundred rows -> how many rows of 16 cells fit into the time given.
Stage 3, rows of 16 cells = 32 arms, each with its own noise; sign of the burst as input; weights that stay; Part VII's burst in slots of 14.49 ps, two slots (the first from rest), both read (read end 10.60 ps).
         trits uniform from -1, 0, +1 ; signs uniform ; zero cells of a row alternate high, low (plan, 1.2) ; arm N = the same arm with the burst of the opposite sign.
         "held": strips at a fixed voltage ; "open": the two strips follow 77 % of their free voltage (32 arms x 0.1864 fF against 0.5 fF of reader and 1.3 fF between arms 200 nm apart, p3_field8.json) and act back on all 32 arms.
         noise-free twins: H and L held ; every open row once more without noise (arms of one level and one history taken together).
         Decoding (plan, 1.3): step and axis from the noise-free held twins of the slot; open rows: one scale and one axis for all rows of a friction time, from the noise-free twins; parity.  -> p2_row8g.json
usage: python common/with_gpu.py physics_rows <PY_VENV> -B -X utf8 p2_row8g.py [minutes for stage 3] [seed]"""
import json
import math
import os
import sys
import time

for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[v] = "1"
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kin8g as kg
from kin8g import k8, torch

torch.set_num_threads(1)
MIN = float(sys.argv[1]) if len(sys.argv) > 1 else 18.0
SEED = int(sys.argv[2]) if len(sys.argv) > 2 else 11
H, L = (1.0, 0.2), (-0.2, 1.0)
T2 = {0.85: "85", 0.40: "40"}
c = lambda z: complex(*z)
now = lambda: time.strftime("%Y-%m-%d %H:%M:%S")


def say(s):
    print(s, flush=True)


def dump(d, f):
    json.dump(d, open(os.path.join(HERE, f), "w"))


say("%s ; torch %s, %s" % (now(), torch.__version__, torch.cuda.get_device_name(0)))
# ---------------------------------------------------------------- stage 1
eng = dict(torch=torch.__version__, card=torch.cuda.get_device_name(0), numbers="32 bit (occupation), 64 bit (moments, temperature, potential)", cases=[], begun=now())
worst = 0.0
for tau in (0.85, 0.40):
    ref = json.load(open(os.path.join(HERE, "p2_cell8_A_%s.json" % T2[tau])))
    nm = [r["name"] for r in ref["rows"]]
    S0 = np.array([[c(z) for z in r] for r in ref["S"]])
    st = S0[nm.index("H g 1.000"), 0] - S0[nm.index("L g 1.000"), 0]
    for bits in ((32, 64) if tau == 0.85 else (32,)):
        t0 = time.time()
        a = kg.Arm8g([dict(lam=tuple(r["lam"]), A=k8.NOMS[tau] * r["g"], tc=r["tc"]) for r in ref["rows"]], tau=tau, dx=4.9, dt=0.005, dp=0.25, **(dict(dtype=torch.float64) if bits == 64 else {}))
        o = a.go(k8.bursts(np.ones((len(nm), 1))), 10.6, reads=ref["reads"], trace=False)
        d = np.abs(o["S"] - S0) / abs(st)
        dT = np.abs(o["T"] - np.array(ref["T"])).max()
        dP = np.abs(o["P"] / np.array(ref["P"]) - 1).max()
        i = np.unravel_index(d.argmax(), d.shape)
        eng["cases"].append(dict(tau=tau, set="p2_cell8_A", bits=bits, rows=len(nm), largest_difference_steps=float(d.max()), where=nm[i[0]], rms_steps=float(np.sqrt((d ** 2).mean())), temperature_K=float(dT), power_relative=float(dP), seconds=time.time() - t0))
        say("engine %.2f ps, %d bit, 24 rows x 3 reads: largest difference from the processor's rows %.2e steps (%s), rms %.2e ; temperature %.3f K ; power %.1e ; %.0f s" % (tau, bits, d.max(), nm[i[0]], np.sqrt((d ** 2).mean()), dT, dP, time.time() - t0))
        if bits == 32:
            worst = max(worst, d.max())
        del a, o
        kg.free()
    b = json.load(open(os.path.join(HERE, "p2_cell8_B_%s.json" % T2[tau])))
    for eps in (-0.01, 0.01):
        a = kg.Arm8g([dict(lam=H, A=k8.NOMS[tau]), dict(lam=L, A=k8.NOMS[tau])], scale=0.76 * (1 + eps), tau=tau, dx=4.9, dt=0.005, dp=0.25)
        o = a.go(k8.bursts(np.ones((2, 1))), 10.6, reads=[10.6], trace=False)
        d = np.abs(o["S"][:, 0] - np.array([c(z) for z in b["eps"][str(eps)]["S"]])) / abs(st)
        eng["cases"].append(dict(tau=tau, set="p2_cell8_B", eps=eps, bits=32, rows=2, largest_difference_steps=float(d.max())))
        say("engine %.2f ps, arms %+.0f %% long: largest difference %.2e steps" % (tau, 100 * eps, d.max()))
        worst = max(worst, d.max())
        del a, o
        kg.free()
eng.update(largest_difference_steps=float(worst), written=now())
dump(eng, "t_gpu8.json")
if worst > 1e-3:
    say("the engine on the card is off by %.1e steps: stopped" % worst)
    sys.exit(1)

# ---------------------------------------------------------------- stage 3 as a function of the number of rows of cells
F = [r for r in json.load(open(os.path.join(HERE, "p7", "p2_field.json"))) if r["strip_nm"] == 46 and r["n"] == 1 and r["gap_nm"] == 0.0 and r["load_fF"] == 0.0][0]
g0, cs = F["mV_per_unit_of_the_mean"], F["source_fF"]
K, n = 16, 32
LOAD = 1.8
SH = n * cs / (n * cs + LOAD)
NS = 2


def build(GR, seed):
    """rows for GR held and GR open rows of 16 cells at each friction time"""
    rng = np.random.default_rng(seed)
    rows, gate, meta, cells = [], [], [], []
    k = 0

    def add(tau, lv, g, group, weight, gam, m, noise):
        rows.append(dict(lam=H if lv == "H" else L, A=k8.NOMS[tau], tau=tau, group=group, weight=weight, gam=gam, kc=0.0))
        gate.append(g)
        meta.append(dict(m, tau=tau, level=lv, gate=list(g), noise=noise))
    for tau in (0.85, 0.40):
        for lv in "HL":
            add(tau, lv, (1,) * NS, "twin %s %s" % (tau, lv), 1.0, 0.0, dict(kind="twin"), 0.0)
        for kind in ("held", "open"):
            for q in range(GR):
                t = rng.integers(-1, 2, K)
                x = 2 * rng.integers(0, 2, (K, NS)) - 1
                z, z0 = 0, []
                share = {}
                for j in range(K):
                    if t[j] == 0:
                        lp = ln = "HL"[z % 2]
                        z += 1
                    else:
                        lp, ln = ("H", "L") if t[j] > 0 else ("L", "H")
                    for arm, lv, sg in (("P", lp, 1), ("N", ln, -1)):
                        g = tuple(int(v) for v in sg * x[j])
                        nm = "%s %s %d" % (kind, tau, q)
                        if kind == "held":
                            add(tau, lv, g, "%s %d %s" % (nm, j, arm), 1.0, 0.0, dict(kind=kind, row=q, cell=j, arm=arm), 1.0)
                        else:
                            add(tau, lv, g, nm, 1 / n, g0 * SH, dict(kind=kind, row=q, cell=j, arm=arm), 1.0)
                        share[lv, g] = share.get((lv, g), 0) + 1
                if kind == "open":
                    for (lv, g), m in share.items():
                        add(tau, lv, g, "free %s %d" % (tau, q), m / n, g0 * SH, dict(kind="open twin", row=q, arms=m), 0.0)
                cells.append(dict(tau=tau, kind=kind, row=q, trits=t.tolist(), signs=x.tolist(), count=(t @ x).tolist(), not_zero=int((t != 0).sum())))
    return rows, np.array(gate, float), meta, cells


def arm(GR, seed):
    rows, gate, meta, cells = build(GR, seed)
    # the plain set-up of the coupling matrix takes B x B steps in Python: fill it by groups
    a = kg.Arm8g(rows, tau=0.85, dx=7.3, dt=0.005, dp=1 / 3, noise=[m["noise"] for m in meta], seed=seed)
    return a, gate, meta, cells


# stage 2
a, gate, meta, cells = arm(2, 1)
a.go(k8.bursts(gate), 0.1, trace=False)
t0 = time.time()
o = a.go(k8.bursts(gate), 0.35, trace=False, start=20)
tstep = (time.time() - t0) / 50
B1 = a.B
del a, o
kg.free()
steps = int(round(((NS - 1) * k8.SLOT + 10.6) / 0.005))
say("time: %d arm rows, %.0f ms per step, %.1f GB at most ; %d steps" % (B1, 1e3 * tstep, kg.used(), steps))
per = (tstep - 0.02) / B1                                                      # s per arm row and step (20 ms fixed: a guess on the safe side is not needed, the number of rows is bounded below)
GR = int((MIN * 60 / steps - 0.02) / per / (B1 / 2))
GR = max(3, min(12, GR))
say("rows of 16 cells per friction time and kind of strip: %d" % GR)
# stage 3
a, gate, meta, cells = arm(GR, SEED)
say("%s ; %d arm rows, grid %d x %d x %d, noise scale 1, seed %d ; open strips follow %.1f %% of their free voltage" % (now(), a.B, a.N, a.npx, a.npy, SEED, 100 * SH))
rd = [s * k8.SLOT + 10.6 for s in range(NS)]
beg = now()
o = a.go(k8.bursts(gate), rd[-1], reads=rd, log=True, trace=False)
S = o["S"]
out = dict(program="kin8g.py", label="in-model, one program (kinetic), with noise", engine="graphics card, 32 bit", torch=torch.__version__, generator="numpy default_rng (trits, signs), torch cuda generator (noise)", seed=SEED, grid=dict(N=a.N, dx=a.dx, dt=a.dt, dp=a.dp), slots=NS, reads=rd, load_fF=LOAD, follows=SH,
           meta=meta, cells=cells, S=k8.cx(S), Vs=k8.cx(o["Vs"]), T=o["T"].tolist(), P=o["P"].tolist(), u=o["u"].tolist(), nmin=o["nmin"].tolist(), seconds=o["seconds"], steps=o["steps"], memory_GB=kg.used(), begun=beg, written=now())
dump(out, "p2_row8g.json")
say("%s ; done: %d steps, %.0f s (%.0f ms per step), %.1f GB ; speed up to %.3f, density at least %.3f" % (now(), o["steps"], o["seconds"], 1e3 * o["seconds"] / o["steps"], kg.used(), o["u"].max(), o["nmin"].min()))
