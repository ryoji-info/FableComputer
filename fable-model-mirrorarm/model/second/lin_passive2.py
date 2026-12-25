# -*- coding: utf-8 -*-
"""Second half of lin_passive.py (20:04 JST).  Lane C's value differs from mine in two definitions, not in one: (1) the passive form of the viscous force, (1/m) d(m P)/dx, in place of the model's dP/dx;
(2) the read V/(m K + nu^ s/m), that is the exact divisor K + nu^ s/h_s, in place of the plan's K + nu^ s.  Here the linear noise with the exact divisor inside the integral over the frequencies, for both
forms of the force.  In lin2.noise the divisor is made from the K that end() returns, k/(k + nu^ s); with k h_s in place of k this is k/(k + nu^ s/h_s).  In memory only.  Processor.
Writes lin_passive2.json and logs\\lin_passive2.md"""
import inspect, json, math, os, sys, textwrap
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import lin2 as L, cell2 as M, kwide as KW

OLD = "q.add_(Pf[:, up] - Pf[:, lo], alpha=r)"; NEW = "mP = Pf * torch.sqrt(c['hh']); q.add_((mP[:, up] - mP[:, lo]) / c['m'], alpha=r)"
src = textwrap.dedent(inspect.getsource(M.Cell2.step)); assert src.count(OLD) == 1; ns = {}; exec(compile(src.replace(OLD, NEW), "step_passive", "exec"), M.__dict__, ns); own_step = M.Cell2.step
one = json.load(open(os.path.join(HERE, "lin_passive.json"))); DES = json.load(open(os.path.join(HERE, "designs_C.json")))
st = [("M0 c220 level 0", M.MAIN, dict(Si=[0.0]), 0.7258, 220.0), ("M0 c220 bit 0", M.MAIN, dict(Si=[-0.2]), 0.7258, 220.0), ("M0 c220 bit 1", M.MAIN, dict(Si=[0.4]), 0.7258, 220.0)]
st += [("%s bit %d" % (d["name"], b), tuple(d["lengths"]), {g: [v[b]] for g, v in d["bit"].items()}, d["gc"], d["lc"]) for d in DES for b in (0, 1)]; out = []


class Exact(L.LinStep):
    def end(self, right):
        c, k = super().end(right); return c, k * float(self.Hs[self.n - 1 if right else 0])


P = ["| arm at rest, W = 1 um | this code: model's own force, plan's divisor (what the rows with noise and the read of part A have) | own force, exact divisor | passive force, plan's divisor | passive force, exact divisor (lane C's definition) | lane C's value | first column over lane C's | lane C's definition here over lane C's |", "|---|---|---|---|---|---|---|---|"]; print("\n".join(P), flush=True)
for (name, lens, lev, gc, lc), o in zip(st, one):
    assert o["state"] == name; r = M.row(lev, gc=gc, lc=lc, W=1.0, seed=1); g = M.mirror(480, lens); KW.widen(g, [{k: x[0] for k, x in lev.items()}]); v = []
    for f in (own_step, ns["step"]):
        M.Cell2.step = f
        try:
            v.append(math.sqrt(Exact(g, r).noise()[3, 2].sum()))
        finally:
            M.Cell2.step = own_step
    out.append(dict(o, own_exact=v[0], passive_exact=v[1])); P.append("| %s | %.6f | %.6f | %.6f | %.6f | %.6f | %.4f | %.4f |" % (name, o["own"], v[0], o["passive"], v[1], o["lane_C"], o["own"] / o["lane_C"], v[1] / o["lane_C"])); print(P[-1], flush=True)
M.save(os.path.join(HERE, "lin_passive2.json"), out); open(os.path.join(HERE, "logs", "lin_passive2.md"), "w", encoding="utf-8").write("\n".join(P) + "\n")
