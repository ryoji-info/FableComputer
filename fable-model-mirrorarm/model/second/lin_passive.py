# -*- coding: utf-8 -*-
"""Why is my linear noise of a mirrored arm at rest 1 to 4 % below lane C's where the rest density has steps?  (second sitting, 20:00 JST)
Lane C's file says (definition, line 6): its main value uses the passive form of the viscous force at the density steps, (1/m) d(m P)/dx; the model's own force is dP/dx, and that is what my time
step has.  Here the one line of the step that adds the stress to the momentum is changed in memory to the passive form, with m on the faces as the random stress has it, sqrt of the mean rest density;
everything else stays: sources, strengths, read of part A.  Then the linear noise is computed as in lin2.py.  Nothing is written into cell2.py.  Processor.  Writes lin_passive.json"""
import inspect, json, math, os, sys, textwrap
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import lin2 as L, cell2 as M, kwide as KW

OLD = "q.add_(Pf[:, up] - Pf[:, lo], alpha=r)"
NEW = "mP = Pf * torch.sqrt(c['hh']); q.add_((mP[:, up] - mP[:, lo]) / c['m'], alpha=r)"
src = textwrap.dedent(inspect.getsource(M.Cell2.step)); assert src.count(OLD) == 1; ns = {}; exec(compile(src.replace(OLD, NEW), "step_passive", "exec"), M.__dict__, ns); own_step = M.Cell2.step
done = json.load(open(os.path.join(HERE, "lin_port.json"))); DES = json.load(open(os.path.join(HERE, "designs_C.json")))
st = [("M0 c220 level 0", M.MAIN, dict(Si=[0.0]), 0.7258, 220.0), ("M0 c220 bit 0", M.MAIN, dict(Si=[-0.2]), 0.7258, 220.0), ("M0 c220 bit 1", M.MAIN, dict(Si=[0.4]), 0.7258, 220.0)]
st += [("%s bit %d" % (d["name"], b), tuple(d["lengths"]), {g: [v[b]] for g, v in d["bit"].items()}, d["gc"], d["lc"]) for d in DES for b in (0, 1)]; out = []
P = ["| arm at rest, W = 1 um | model's own force dP/dx (this code) | passive form (1/m) d(mP)/dx in this code | lane C's value (passive form, its own program) | passive form here over lane C's | own form over passive form, this code |", "|---|---|---|---|---|---|"]; print("\n".join(P), flush=True)
for (name, lens, lev, gc, lc), old in zip(st, done):
    assert old["state"] == name; r = M.row(lev, gc=gc, lc=lc, W=1.0, seed=1); g = M.mirror(480, lens); KW.widen(g, [{k: x[0] for k, x in lev.items()}])
    M.Cell2.step = ns["step"]
    try:
        v = math.sqrt(L.LinStep(g, r).noise()[3, 2].sum())
    finally:
        M.Cell2.step = own_step
    out.append(dict(state=name, own=old["sources"], passive=v, lane_C=old["lane_C"])); P.append("| %s | %.6f | %.6f | %.6f | %.4f | %.4f |" % (name, old["sources"], v, old["lane_C"], v / old["lane_C"], old["sources"] / v)); print(P[-1], flush=True)
M.save(os.path.join(HERE, "lin_passive.json"), out); open(os.path.join(HERE, "logs", "lin_passive.md"), "w", encoding="utf-8").write("\n".join(P) + "\n")
