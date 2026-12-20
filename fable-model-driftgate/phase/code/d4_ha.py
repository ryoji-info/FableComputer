# D4: half adder by phase control on the main cell (G1), interferometer for SUM, one gain/phase cell for CARRY.
# usage: d4_ha.py cfg.json   (cfg: see d4_mk.py). Writes runs\d4_<tag>.json with the drain phasor of every cell in every
# slot at several read times (the read rule is applied afterwards by d4_read.py, fixed in NOTES.md before noisy runs).
# Per circuit (4 rows):
#   A   arm cell, S gates (s1, s2) = arm levels[bit a], clock burst A_clk at its clamp in every slot (Part V's window)
#   B   arm cell, S gates = arm levels[bit b], the same clock burst
#   S   SUM cell, S gates at rest, fed by links from A (delay dA) and B (delay dA + half a carrier period): A - B
#   Ca  chain cell 1, S gates = arm levels[bit a], clock burst A_C at its clamp
#   Cb  chain cell 2, S gates = arm levels[bit b], fed by a link from Ca (gain gC, delay dC): phases add -> SUM and CARRY
# S-gate levels switch between slots with a raised-cosine edge of width te centred at tc after each slot start.
import sys, os, math, json, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np, torch
torch.set_num_threads(1)
import p6core as P
cfg = json.load(open(sys.argv[1]))
RUNS = os.path.join(HERE, "..", "runs")
OUT = os.path.join(RUNS, "d4_%s.json" % cfg["tag"])
S = P.SLOT
lin = json.load(open(os.path.join(RUNS, "matrix_lin.json")))
JT = {(r["cell"], r["visc"]): r["J_th"] for r in lin if r["q"] == "Q1"}
cell = P.G1()
J7 = 0.7 * JT[("G1", "visc")]
PAT = [(1, 1), (1, 0), (0, 1), (0, 0), (1, 0), (0, 1), (0, 0), (1, 1)]
NS = cfg.get("nslots", 16)
bits = [PAT[k % 8] for k in range(NS)]
arm = cfg["arm"]            # [[s1, s2] for bit 0, [s1, s2] for bit 1]
tc, te = cfg.get("tc", 0.9 * S), cfg.get("te", 8.0)
rows, meta = [], []
SHARE = bool(cfg.get("share", False))    # True: no separate Ca; Cb is fed from arm A (A = Ca in the noise-free design)
NAMES = ["A", "B", "S", "Cb"] if SHARE else ["A", "B", "S", "Ca", "Cb"]
for ci, C in enumerate(cfg["circuits"]):
    r0 = len(rows)
    A_clk = C["A_clk"]; A_C = C.get("A_C", A_clk)
    nz = C.get("noise", 0.0); seed0 = C.get("seed0", 1000 + 13 * ci)
    clk = lambda amp: dict(kind="bits", amp=amp, ph=0.0, bits=[1] * NS, slot=S, duty=0.8, edge=4.0, off=0.0)
    noise = lambda j: (dict(amp=nz, seed=seed0 + 97 * j) if nz > 0 else None)
    armc = C.get("arm", arm)
    la = [armc[b[0]] for b in bits]; lb = [armc[b[1]] for b in bits]
    sch = lambda L: dict(l1=[x[0] for x in L], l2=[x[1] for x in L], slot=S, tc=tc, te=te)
    rows.append(dict(cell=cell, J=J7, visc=True, s1=la[0][0], s2=la[0][1], sched=sch(la), drive=clk(A_clk), noise=noise(0)))
    rows.append(dict(cell=cell, J=J7, visc=True, s1=lb[0][0], s2=lb[0][1], sched=sch(lb), drive=clk(A_clk), noise=noise(1)))
    rows.append(dict(cell=cell, J=J7, visc=True, s1=0.0, s2=0.0, drive=None, noise=noise(2), links=None))
    if not SHARE:
        rows.append(dict(cell=cell, J=J7, visc=True, s1=la[0][0], s2=la[0][1], sched=sch(la), drive=clk(A_C), noise=noise(3)))
    rows.append(dict(cell=cell, J=J7, visc=True, s1=lb[0][0], s2=lb[0][1], sched=sch(lb), drive=None, noise=noise(4)))
    meta.append(dict(ci=ci, r0=r0, A_clk=A_clk, A_C=A_C, noise=nz, seed0=seed0, arm=armc, gS=C.get("gS", cfg.get("gS")), gC=C.get("gC", cfg.get("gC"))))
# links need m: build once without links to get m, then set them
eng0_m = None
tmp = P.TEngine([dict(r, links=[]) for r in rows[:4]], 240, sample=0.04, m=None) if False else None
# time step: the largest m over all levels (TEngine computes it); links set with that m
eng = None
for r in rows:
    r.setdefault("links", [])
probe = P.TEngine([r for r in rows if r.get("sched")], 240, sample=0.04)
m = probe.m
del probe
dA = int(round(cfg.get("phA_deg", 360.0) / 360.0 * 2 * m)); dB = dA + m          # m steps = half a carrier period
dC = int(round(cfg.get("phC_deg", 360.0) / 360.0 * 2 * m))
for mm in meta:
    r0 = mm["r0"]
    rows[r0 + 2]["links"] = [(r0, mm["gS"], dA), (r0 + 1, mm["gS"], dB)]
    if SHARE:
        rows[r0 + 3]["links"] = [(r0, mm["gC"], dC)]
    else:
        rows[r0 + 4]["links"] = [(r0 + 3, mm["gC"], dC)]
TEND = NS * S + cfg.get("tail", 20.0)
t0 = time.time()
eng = P.TEngine(rows, 240, sample=0.04, m=m)
eng.pk = cfg.get("pk", 8); eng.nzk = cfg.get("nzk", 16)
P.log(cfg["tag"], "rows", len(rows), "m", eng.m, "T", TEND, "steps", int(TEND / eng.dt))
res = eng.run(TEND, log=P.log)
per = 1 / P.F0
RT = cfg.get("read_ends", [0.8 * S - 8.0 + d for d in (0.0, 4.0, 8.0, 12.0, 16.0)])
out = dict(cfg=cfg, m=eng.m, dt=eng.dt, J=J7, seconds=time.time() - t0, bits=bits, read_ends=RT, circuits=[])
names = NAMES
for mm in meta:
    o = dict(mm); o["cells"] = {}
    for j, nm in enumerate(names):
        i = mm["r0"] + j
        t = res["t"][i]; y = res["dh"][i]; um = res["um"][i]
        sl = []
        for k in range(NS):
            zz = []
            for e in RT:
                b = k * S + e
                if b > t[-1]:
                    zz.append(None); continue
                z = P.fitZ(t, y, b - per, b); zz.append([z.real, z.imag])
            msk = (t >= k * S) & (t < (k + 1) * S)
            sl.append(dict(Z=zz, um=float(um[msk].max())))
        o["cells"][nm] = dict(slots=sl, umax=float(um.max()), bad=bool(res["bad"][i]))
    out["circuits"].append(o)
P.save_json(OUT, out)
if cfg.get("traces"):
    np.savez_compressed(OUT.replace(".json", "_traces.npz"), t=res["t"], dh=res["dh"], um=res["um"], sig=res["sig"])
P.log("DONE", time.time() - t0)
