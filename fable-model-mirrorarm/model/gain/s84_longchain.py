# -*- coding: utf-8 -*-
"""Second sitting: the chain found by s82_chain.py with more cells and real sizes of the input.  First a run with a very small input at 0 and 90 degrees gives the input phase that is best for the last cell;
then inputs of that phase: sizes given in units of the shift on the outer S gates of cell 0, both signs.  Output of every cell: odd wire voltage (as the shift that it makes on the next input gate, U (1 - tS)/K_S) in its own read period, projected on its own amplified phase (sign), and its size.
usage: s84_longchain.py <s82 file> <n> <cells: n1,n2,n3 or m> [sm=0.2] [scale=1.0] [tau=0.85] [Rc=57.2] [noise=rows]"""
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from s82_chain import *

torch.set_num_threads(2)
fn, n = sys.argv[1], int(sys.argv[2])
m = tuple(int(v) for v in sys.argv[3].split(",")) if "," in sys.argv[3] else int(sys.argv[3])
opt = dict(a.split("=") for a in sys.argv[4:] if "=" in a)
c = json.load(open(os.path.join(HERE, fn)))["best"]["cand"]
c = dict(c, stack=tuple(c["stack"]), len=tuple(c["len"]), pump=[tuple(p) for p in c["pump"]], tau=TAU * float(opt.get("tau", 0.85)) / 0.85, Rc=float(opt.get("Rc", c.get("Rc", 57.2))))
scale, sm, noise = float(opt.get("scale", 1.0)), float(opt.get("sm", 0.2)), int(opt.get("noise", 0))
t0 = time.time()
o = run_chains([c], n, m, scale=scale, sm=sm)[0]
print("%s: stack %s nm, lengths %s nm, density %.3f, pump %s %.4f, theta %.0f, delta %.2f, zeta %.2f; %d cells in the chain, grid %s, smoothing %.2f, voltages x %.2f, friction %.2f ps, Rc %.1f" % (fn, "/".join("%.1f" % v for v in c["stack"]), "/".join("%.1f" % v for v in c["len"]), 1 + c["lev"]["T"], c["pump"][0][0],
      c["pump"][0][1], c["theta"] % 360, c["delta"], c.get("zeta", 1.0), n, m, sm, scale, float(opt.get("tau", 0.85)), c["Rc"]), flush=True)
if o["dead"]:
    print("rows fail")
    sys.exit()
print("very small input: voltage per input along the chain " + " / ".join("%.2f" % a for a in o["along"]) + "; stage gains " + " ".join("%.2f" % (o["along"][k + 1] / o["along"][k]) for k in range(n - 1)) + "; speeds " + " ".join("%.2f" % max(o["speed"][0][k], o["speed"][1][k]) for k in range(n)) + " | %.0f s" % (time.time() - t0), flush=True)
sf, ph = shift_factor(c["stack"]), o["phase_in"]
cs, sn = math.cos(math.radians(ph)), math.sin(math.radians(ph))
ref = [cs * a + sn * b for a, b in zip(o["Z"][0], o["Z"][1])]                          # wire phasor of every cell for the best input phase
res = dict(file=fn, cand=c, n=n, m=m, sm=sm, scale=scale, small=dict(along=o["along"], speed=o["speed"], phase_in=ph), rows=[])
dl = c["delta"]
env = {"w%d" % k: (lambda t, k=k: window(t - k * dl * SLOT, 1)) for k in range(n)}
IN = [0.01, -0.01, 0.03, -0.03, 0.1, -0.1] if not noise else [0.01, 0.03]
if noise:
    R = []
    for v in IN:
        for b in range(noise):
            R += chain_rows(c, n, v, ph, len(R), scale)
else:
    R = []
    for v in IN:
        R += chain_rows(c, n, v, ph, len(R), scale)
cell.SMOOTH = sm
k_ = ChainRun("mirror", R, m, envs=env, theta=THETA1 / 0.686 if noise else None, seed=5)
r = k_.go(int(math.ceil((38.864 + (n - 1) * dl * SLOT) * F0)), log=20 if noise else None)
t, y = k_.odd()
Z = np.stack([phasor_at(t, y, 38.864 + k * dl * SLOT) for k in range(n)])               # [read, row]
dead = ~np.isnan(r["dead"])
um = r["umax"].max(0)
L = len(R) // n
for i in range(L):
    a = [float((Z[k, i * n + k] * np.conj(ref[k]) / abs(ref[k])).real) * sf for k in range(n)]
    res["rows"].append(dict(v=IN[i // (noise or 1)], along=a, size=[float(abs(Z[k, i * n + k])) * sf for k in range(n)], speed=[float(um[i * n + k]) for k in range(n)], dead=bool(dead[i * n:i * n + n].any())))
if not noise:
    for q in res["rows"]:
        print("input %+.3f: shift on the next gate by cells 1..%d: %s (size %s); speed %s%s" % (q["v"], n, " ".join("%+.4f" % a for a in q["along"]), " ".join("%.4f" % a for a in q["size"]), " ".join("%.2f" % a for a in q["speed"]), "  DEAD" if q["dead"] else ""), flush=True)
else:
    for j, v in enumerate(IN):
        A = np.array([q["along"] for q in res["rows"][j * noise:(j + 1) * noise] if not q["dead"]])
        print("input %+.3f with thermal noise, %d rows (%d failed): mean along the chain %s; spread %s; wrong sign %s" % (v, noise, noise - len(A), " ".join("%+.4f" % a for a in A.mean(0)), " ".join("%.4f" % a for a in A.std(0)), " ".join("%d" % a for a in (A < 0).sum(0))), flush=True)
json.dump(res, open(os.path.join(HERE, "s84_%s_n%d_m%s_sm%s_x%.2f_tau%s_Rc%.0f%s.json" % (os.path.basename(fn).replace(".json", "").replace("s82_", ""), n, str(sys.argv[3]).replace(",", "-"), opt.get("sm", "0.2"), scale, opt.get("tau", "0.85"), c["Rc"], "_noise" if noise else "")), "w"), indent=0)
print("%.0f s" % (time.time() - t0))
