# -*- coding: utf-8 -*-
"""d0_check.py (lane C, round 3): D0, the check of what I take over.  Unchanged copies of round 2's core.py, core2.py, lin2.py (same hashes) against round 2's numbers:
(a) A85 at the nominal clocks on 100 cells per half, two slots, both changes of the bit: wave 0.6248 / 0.4261, speed 0.349 / 0.350, lowest density 0.466 (0.4668) / 0.487
(b) three points (s = 0, 0.5, 0.9) of graded_response.json at both friction times (held, third slot, five read ends)
(c) the linear noise of the read at the two bits.     usage: d0_check.py <out.json>"""
import json, os, sys, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from core2 import *            # noqa
from core2 import run, arm, switch, held
from lin2 import Lin
torch.set_num_threads(int(os.environ.get("OMP_NUM_THREADS", "1")))
R2 = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "model2", "design")
A85 = arm(len_=(240.0, 60.0, 85.0), lc=160.0, gc=0.5279, Si=(-0.20, 1.00), So=(1.00, 0.20))
TA = {0.85: 3.4359, 0.40: 1.6169}
CL = {0.85: 0.185, 0.40: 0.255}
want = {0.85: (0.6248, 0.349, 0.466), 0.40: (0.4261, 0.350, 0.487)}
out = dict(made_by="d0_check.py", time=time.strftime("%Y-%m-%d %H:%M:%S"), switch=[], graded=[], noise=[])
for ps in (0.85, 0.40):
    s = switch([dict(A85, A=CL[ps])], N=100, start=0.0, tau=TA[ps])
    r = dict(friction_ps=ps, clock=CL[ps], cells=100, wave=float(s["D"][0, 1]), speed=float(s["u"][0]), density=float(s["h"][0]), round2=want[ps], seconds=s["o"]["seconds"])
    out["switch"].append(r)
    print("A85 %.2f ps clock %.3f, 100 cells: wave %.4f speed %.4f density %.4f; round 2: %s; %.0f s" % (ps, CL[ps], r["wave"], r["speed"], r["density"], want[ps], r["seconds"]), flush=True)
g = json.load(open(os.path.join(R2, "graded_response.json"), encoding="utf-8"))
for a in g["answers"]:
    if a["arm"] != "A85":
        continue
    ps, A = a["friction_ps"], a["clock"]
    P = [p for p in a["points"] if p["s"] in (0.0, 0.5, 0.9)]
    o = run([dict(A85, A=A, **p["levels"]) for p in P], law="G", N=a["cells_per_half"], nslot=3, read_slots=(2,), tau=TA[ps])
    for i, p in enumerate(P):
        z, z2 = o["Z"][i, 0], np.array([complex(*v) for v in p["y_at_the_five_read_ends"]])
        out["graded"].append(dict(friction_ps=ps, s=p["s"], y=[float(z[1].real), float(z[1].imag)], round2=p["y"], largest_difference_five_read_ends=float(np.abs(z - z2).max()), speed=float(o["umax"][i]), density=float(o["hmin"][i]), speed_round2=p["speed"], density_round2=p["density_min"]))
        print("graded %.2f ps s %.1f: y %+.6f %+.6fi, round 2 %+.6f %+.6fi, largest difference over five read ends %.1e; speed %.4f (%.4f) density %.4f (%.4f)" % (ps, p["s"], z[1].real, z[1].imag, *p["y"], np.abs(z - z2).max(), o["umax"][i], p["speed"], o["hmin"][i], p["density_min"]), flush=True)
for ps in (0.85, 0.40):
    v = [Lin(held(A85, b), 400, tau=TA[ps]).noise((15.0,), 40.0)[0] for b in (0, 1)]
    out["noise"].append(dict(friction_ps=ps, bit0=v[0], bit1=v[1]))
    print("linear noise of the read, 1 um, 400 cells: %.2f ps bit 0 %.6f bit 1 %.6f" % (ps, *v), flush=True)
json.dump(out, open(sys.argv[1], "w", encoding="utf-8"), indent=1)
print("done", time.strftime("%H:%M:%S"))
