# -*- coding: utf-8 -*-
"""rerun_row.py -- runs stored rows of the final arm again, on the processor, and sets the new outputs beside the stored ones.

usage:   python recount/rerun_row.py <code> [<arm>] [<friction time>] [<slots>]
    code           first | second
    arm            wall  (default) the two arms of the half adder, read at the end walls, clock 0.185 at 0.85 ps or 0.255 at 0.40 ps:
                         the pair without noise of round 2, model2/<code>/rows/tune_A85-G-85*.json or tune_A40-G-40*.json
                   strip the two arms of the half adder of the scale drawings, read by strips, clock 0.260 or 0.375:
                         group 0 without noise of the tuning rows of round 3, model3/<code>/rows/tune_HS-85*.json or tune_HS-40*.json
    friction time  0.85 (default) | 0.40, in ps
    slots          1 to 17 (default 17): only the first slots of the rows are run and compared; a slot does not know what comes after it

The rows are built from their stored descriptions with the modules of round 3 (model3/first/cell4.py, sim4.py, arms4.py;
model3/second/cell4.py, arms4.py).  First code: numpy and scipy.  Second code: numpy and PyTorch, and the code files of Part
VI's package fable-model-driftgate (phase/code), looked for beside this package or in the environment variable DRIFTGATE; its
stored results are not needed.  Nothing is written.

It prints, for each row, the largest difference between a new and a stored output (a complex number for every slot and read
end) and the wave for unequal bits of the new run.  The stored rows ran on a graphics processor and keep 12 digits.
"""
import glob
import json
import os
import sys
import time

TOP = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault("OMP_NUM_THREADS", "2")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "2")
import numpy as np                                                         # noqa: E402

args = sys.argv[1:]
if not args or args[0] not in ("first", "second"):
    sys.exit(__doc__)
code = args[0]
arm = "strip" if "strip" in args else "wall"
fr = "0.40" if "0.40" in args or "0.4" in args else "0.85"
slots = next((int(a) for a in args[1:] if a.isdigit()), 17)
assert 1 <= slots <= 17
clock = {("wall", "0.85"): 0.185, ("wall", "0.40"): 0.255, ("strip", "0.85"): 0.260, ("strip", "0.40"): 0.375}[arm, fr]
name = {("wall", "0.85"): "A85-G-85", ("wall", "0.40"): "A40-G-40", ("strip", "0.85"): "HS-85", ("strip", "0.40"): "HS-40"}[arm, fr]
kind = {"wall": "A85", "strip": "A85S"}[arm]                                # the study's names of the two arms
INPUTS = "00 00 01 00 10 00 11 01 01 10 01 11 10 10 11 11 00".split()     # the bits of round 2's pair, slot by slot
pairs = lambda x: (lambda a: a[..., 0] + 1j * a[..., 1])(np.array(x, float))

# ---- the stored rows: levels of every slot (0 = bit 0, 1 = bit 1) and outputs [slot][read end]
path = sorted(glob.glob(os.path.join(TOP, "model2" if arm == "wall" else "model3", code, "rows", "tune_%s%s.json" % (name, "" if code == "first" else "_*"))))
if not path:
    sys.exit("the row file is not here as plain .json: make a working copy with unpack.py first")
d = json.load(open(path[0], encoding="utf-8"))
stored = []
if code == "first":
    rows = d["rows"] if arm == "strip" else d["job"]["rows"]
    y = np.array(d["y_re" if arm == "strip" else "Z_re"], float) + 1j * np.array(d["y_im" if arm == "strip" else "Z_im"], float)
    for i, r in enumerate(rows):
        if r["clock"] == clock and r["noise_scale"] == 0 and r.get("group", 0) == 0:
            stored.append(dict(name=r["tag"], levels=[float(b) for b in (r["levels"] if arm == "strip" else r["bits"])], y=y[i, :3].T, speed=d["umax"][i], density=d["hmin"][i]))
else:
    for r in d["rows"]:
        if r["clock"] == clock and r.get("noise_scale", r.get("scale")) == 0 and r.get("group", 0) == 0:
            levels = r["lam"] if arm == "strip" else [float(x["AB".index(r["arm"])]) for x in INPUTS]
            stored.append(dict(name="%s, clock %.3f, arm %s" % (name, clock, r["arm"]), levels=levels, y=pairs(r["y"] if arm == "strip" else r["Z"])[:, :3], speed=r["umax"], density=r["density_min"]))
assert len(stored) == 2, "two rows are expected, %d found" % len(stored)
print("%s code, %s-read arm, friction time %s ps, clock %.3f, %d of 17 slots; stored rows: %s" % (code, arm, fr, clock, slots, os.path.relpath(path[0], TOP).replace("\\", "/")), flush=True)

# ---- the same rows again
start = time.time()
sys.path.insert(0, os.path.join(TOP, "model3", code))
import arms4 as A                                                          # noqa: E402
if code == "first":
    import cell4 as M
    import sim4
    a = A.ARM[kind]
    r = sim4.run(M.Job(a.cell(), [a.row(clock, lam=s["levels"][:slots], fr=fr) for s in stored], "G", nslots=slots))
    new, speed, density = [r[a.out][i, :3].T for i in range(2)], r["umax"], r["hmin"]
else:
    import torch
    torch.set_num_threads(int(os.environ["OMP_NUM_THREADS"]))
    torch.set_grad_enabled(False)
    import cell4 as C
    g = A.geometry(kind)
    k = C.Cell3(g, [A.model_row(A.spec(kind, s["levels"][:slots], float(fr), clock)) for s in stored])
    o = k.run(slots * C.SLOT + 1.0)
    new = A.outputs(o, k.T, g, kind, slots)["y"]
    speed, density = C.extremes(o, C.lost_at(o))

worst = 0.0
for i, s in enumerate(stored):
    e = float(np.abs(new[i] - s["y"][:slots]).max())
    worst = max(worst, e)
    print("  %s: %d outputs of a size up to %.3f, largest difference %.1e%s" % (
        s["name"], new[i].size, float(np.abs(s["y"][:slots]).max()), e,
        "; largest speed %.4f, stored %.4f; lowest density %.4f, stored %.4f" % (speed[i], s["speed"], density[i], s["density"]) if slots == 17 else ""))
z, bit = np.concatenate([n[1:, 1] for n in new]), np.concatenate([s["levels"][1:slots] for s in stored]) if slots > 1 else np.zeros(0)
if len(set(bit)) == 2:
    print("  wave for unequal bits at the read end 42.864, mean of both arms over the counted slots: %.4f" % abs(z[bit == 1].mean() - z[bit == 0].mean()))
print("  largest difference of all: %.1e; %.0f s" % (worst, time.time() - start))
sys.exit(0 if worst < 1e-9 else 1)
