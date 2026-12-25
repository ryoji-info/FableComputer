# -*- coding: utf-8 -*-
"""d4_graded.py (lane C, round 2): answer of an arm to a graded level.  s = 0 ... 1 in 11 steps, every S gate at its bit-0 level + s x (its bit-1 level - its bit-0 level); held, third slot, all five read ends, nominal clock, no noise, law G.
usage: d4_graded.py <out.json> <cells> <arm:friction:clock> [<arm:friction:clock> ...]"""
import json, os, sys, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from core2 import *            # noqa
from core2 import run
from opt2_eval import tau_of
from lin2 import Lin
torch.set_num_threads(int(os.environ.get("OMP_NUM_THREADS", "1")))
sv, argv = np.linspace(0, 1, 11), sys.argv
sys.argv = [argv[0], "M220", "0.85", "0.1", "-"]
from d4_robust import arm_of
N, out, t0 = int(argv[2]), [], time.time()
for spec in argv[3:]:
    name, ps, A = spec.split(":")
    ps, A = float(ps), float(A)
    B = dict(arm_of(name), A=A)
    rows = [dict(B, **{k: float(B[k][0] + s * (B[k][1] - B[k][0])) for k in ("Si", "SoL", "SoR")}) for s in sv]
    o = run(rows, law="G", N=N, nslot=3, read_slots=(2,), tau=tau_of(ps))
    z = o["Z"][:, 0]
    d = z[-1, 1] - z[0, 1]
    pr = ((z[:, 1] - z[0, 1]) * np.exp(-1j * np.angle(d))) / abs(d)
    nz = [Lin(r, 200, tau=tau_of(ps)).noise((15.0,), 20.0)[0] for r in rows]
    e = dict(arm=name, friction_ps=ps, clock=A, cells_per_half=N, read_end=READS[1], wave_unequal=float(abs(d)), points=[])
    for i, s in enumerate(sv):
        e["points"].append(dict(s=round(float(s), 3), levels={k: round(rows[i][k], 6) for k in ("Si", "SoL", "SoR")}, y=[float(z[i, 1].real), float(z[i, 1].imag)], size=float(abs(z[i, 1])), phase_deg=float(np.degrees(np.angle(z[i, 1]))),
                                along_the_axis_of_the_bits=float(pr[i].real), across_it=float(pr[i].imag), y_at_the_five_read_ends=[[float(v.real), float(v.imag)] for v in z[i]], speed=float(o["umax"][i]), density_min=float(o["hmin"][i]), linear_noise_1um=float(nz[i])))
        p = e["points"][-1]
        print("%s %.2f ps clock %.3f s %.1f: y %+.4f %+.4fi size %.4f phase %7.2f deg | along the axis of the bits %.4f, across %+.4f | speed %.4f density %.4f noise %.5f" % (name, ps, A, s, *p["y"], p["size"], p["phase_deg"], p["along_the_axis_of_the_bits"], p["across_it"], p["speed"], p["density_min"], p["linear_noise_1um"]), flush=True)
    a = np.array([p["along_the_axis_of_the_bits"] for p in e["points"]])
    fit = np.polyfit(sv, a, 1)
    e["straight_line"] = dict(slope=float(fit[0]), offset=float(fit[1]), largest_departure=float(np.abs(a - np.polyval(fit, sv)).max()), largest_departure_from_s=float(np.abs(a - sv).max()), local_slopes=[float(v) for v in np.diff(a) / np.diff(sv)], largest_across=float(np.abs([p["across_it"] for p in e["points"]]).max()))
    print("   straight line: slope %.3f, largest departure %.3f of the step; from the diagonal %.3f; local slopes %s; largest value across %.3f; %.0f s" % (fit[0], e["straight_line"]["largest_departure"], e["straight_line"]["largest_departure_from_s"], " ".join("%.2f" % v for v in e["straight_line"]["local_slopes"]), e["straight_line"]["largest_across"], time.time() - t0), flush=True)
    out.append(e)
J = dict(made=time.strftime("%Y-%m-%d %H:%M:%S"), what=__doc__.split("usage")[0].strip(), definition="y as in PLAN2 1.5 (odd part of the two ends), phasor with the carrier sin(w0 (t + 150)), t from the start of slot 0; along_the_axis_of_the_bits: (y(s) - y(0)) projected on y(1) - y(0), over its size, so 0 for bit 0 and 1 for bit 1", law="G", kappa=0.45, answers=out)
tmp = argv[1] + ".tmp"
json.dump(J, open(tmp, "w", encoding="utf-8"), indent=1, allow_nan=False)
os.replace(tmp, argv[1])
print("written", argv[1], J["made"])
