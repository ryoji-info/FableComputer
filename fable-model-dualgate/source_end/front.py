# -*- coding: utf-8 -*-
"""The fluid speed at the source end while a steep front leaves the cell there: second code, OR gate of the noise-free half adder at depth 0.1407, first slot.

With the density kept the speed at x = 0 rises here to 0.4064, close to its largest value in the whole run (0.4074).  The script runs the four cells that the
gate needs (the inputs a and b, the constant T and the gate) from the start to a little after that moment, as stored in ../va/cfg_va_A_n0_p0.1407.json, and
keeps every time step from 45.90 to 46.40.
The source end is that of forms.py, as in out/, with the state at x = 0 from the start of each time step.  With the word middle it is the state at the middle of the
step (ends.py), and everything else stays as in out/.
usage: front.py <both_end|density|pressure> <grid cells> [middle]        needs PyTorch; a few minutes on the processor
Result: front_<form>_RM<cells>[_middle].json in the folder named by the environment variable SE_RESULTS; without it in ends/ beside this script.  With middle the
time of a row is that of the state at x = 0, and the speeds in the grid cells are those half a step before."""
import json
import os
import sys
import torch
HERE = os.path.dirname(os.path.abspath(__file__)); PACK = os.path.dirname(HERE)
for d in (os.path.join(PACK, "va"), HERE):
    sys.path.insert(0, d)
torch.set_num_threads(1)
import va_cell
import va_h_core as VH
os.environ["SE_ENDS"] = "as_out"; os.environ.pop("SE_STRESS", None)      # left over from another command it would change the source end here
import ends
if len(sys.argv) < 3 or sys.argv[3:] not in ([], ["middle"]):
    sys.exit(__doc__)
form, nc, middle = sys.argv[1], int(sys.argv[2]), sys.argv[3:] == ["middle"]; T0, T1 = 45.90, 46.40
cfg = json.load(open(os.path.join(PACK, "va", "cfg_va_A_n0_p0.1407.json")))
S = 14.49 / VH.UT_PS                                             # one slot, as in ../va/va_circ.py
ends.MIDDLE = middle; ends.second(VH, form)
base = lambda p: dict(spec=va_cell.spec(pedge=10.0), J=0.0, tau=VH.TAU, p=p, follow=1.0, vis=(VH.NU0_353, VH.TEE_353))
m = int(VH.PEngine([base(0.1)], "RM", nc, "cpu", torch.float64).m[0])      # time steps in half a carrier period: the unit of the links' delay
C = [c for c in cfg["circuits"] if c["kind"] == "HA"][0]; keep = ["a", "b", "T", "OR"]; at = {n: i for i, n in enumerate(keep)}
rows = []
for c in (x for n in keep for x in C["cells"] if x["name"] == n):
    r = dict(base(C["p"]), gate=dict(slot=S, duty=0.8, edge=4.0, off=c["level"] * S / 3))
    if "bits" in c:
        r["sig"] = dict(kind="bits", amp=c.get("a_in", cfg["a_in"]), ph=cfg["axis"], bits=c["bits"], gated=True)
    if "ins" in c:
        r["links"] = [(at[s], 10 ** (-loss / 20) / cfg["P0"], int(round(ph / 360 * 2 * m))) for s, loss, ph in c["ins"]]
    rows.append(r)
e = VH.PEngine(rows, "RM", nc, "cpu", torch.float64, sample=0.04); dt = float(e.dt64[0])
ns = VH.step_RMp.__globals__; face_used, start_used = ns["face"], ns["face_start"]; n = [0]; steps = []; u_max = [0.0, 0.0]; cells = []


def start(h, q, *a):
    cells[:] = [q[at["OR"], :6] / h[at["OR"], :6]]
    return start_used(h, q, *a)


def face(h, q, *a):
    i = at["OR"]
    if not middle:
        cells[:] = [q[i, :6] / h[i, :6]]
    hf, qf, Pb = face_used(h, q, *a); t = (n[0] + 0.5 * middle) * dt; n[0] += 1; u = float(qf[i] / hf[i])
    if abs(u) > abs(u_max[0]):
        u_max[:] = [u, t]
    if T0 <= t <= T1:
        steps.append([t, float(hf[i]), u] + [float(x) for x in cells[0]])
    return hf, qf, Pb


ns["face"], ns["face_start"] = face, start
e.run(T1 + 0.01, graph=False)
out = dict(source_end=form, state="middle of the step" if middle else "start of the step", cells=nc, dt=dt, half_period_steps=m, cell="OR", job="A_n0_p0.1407", largest_speed_at_source=u_max[0], at_time=u_max[1],
           columns=["time", "density at x = 0", "speed at x = 0"] + ["speed in grid cell %d" % i for i in range(1, 7)], steps=steps)
O = os.environ.get("SE_RESULTS") or os.path.join(HERE, "ends"); os.makedirs(O, exist_ok=True)
json.dump(out, open(os.path.join(O, "front_%s_RM%d%s.json" % (form, nc, "_middle" * middle)), "w"))
print("%s RM%d: largest speed at x = 0 of the OR gate up to %.2f: %+.4f at %.3f; %d steps kept" % (form, nc, T1, u_max[0], u_max[1], len(steps)))
