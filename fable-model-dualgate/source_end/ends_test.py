# -*- coding: utf-8 -*-
"""Three tests of ends.py, step by step on the processor (needs PyTorch, about three minutes):
1. its versions with a form for every row give the same state as forms.py with one form for the whole batch, bit for bit, in both codes;
2. with the ends at their right place the conditions hold on the grid: first code, the current's slope at x = 0 against -dh/dt of the pumped density there;
   second code, the current half-way between the last cell and its ghost cell, at x = L;
3. second code with the state at x = 0 at the middle of the time step: a form for every row gives the same state as one form for the whole batch, bit for bit, and
   the first state of a step is that of forms.py, found from the start of the step.
usage: ends_test.py [steps]        prints what it compared, form by form, and at the end how many comparisons failed"""
import math
import os
import sys
import numpy as np
import torch
HERE = os.path.dirname(os.path.abspath(__file__)); PACK = os.path.dirname(HERE)
for d in ("va", "ha"):
    sys.path.insert(0, os.path.join(PACK, d))
sys.path.insert(0, HERE)
torch.set_num_threads(1)
import ha_fa_core as FA
import va_cell
import va_h_core as VH
for k in ("SE_FORMS", "SE_STRESS"):                              # left over from another command they would change the forms here
    os.environ.pop(k, None)
import ends
steps = int(sys.argv[1]) if len(sys.argv) > 1 else 4000
E = FA.E
P0 = 0.1407
keep1 = {k: getattr(E.Sim, k) for k in ("_bc_mc", "_u_visc", "_pi_ghost")}
import va_run
keep2 = (VH._gh, VH.step_RMp, VH.PSTEPS["RM"]); keep3 = (VH.PEngine.__init__, va_run.NAMES)
bad = 0


def run1(form, right, n):
    for k, f in keep1.items():
        setattr(E.Sim, k, f)
    ends.RIGHT = right; ends.first(E, form)
    s = FA.FSim("MC", 99, 750, ["s2_2_2"] * n, C=1, p=[P0] * n, follow=1.0, gain=0.0, gated=True, nslots=1, seed=[0.05] * n, visc=True, pi_bc="odd", nu0=E.NU0, tau_ee=E.TAU_EE)
    s.set_cfg([dict(cell="s2_2_2", p=P0, nslots=1, cw=True, ramp=0.0, tcw=79 * E.TC)] * n)
    s.run(steps)
    return s


def run2(form, right, n, middle=False, steps=steps):
    VH._gh, VH.step_RMp, VH.PSTEPS["RM"] = keep2; VH.PEngine.__init__, va_run.NAMES = keep3
    ends.RIGHT, ends.MIDDLE = right, middle; ends.second(VH, form)
    row = dict(spec=va_cell.spec(pedge=10.0), J=0.0, tau=VH.TAU, p=P0, follow=1.0, vis=(VH.NU0_353, VH.TEE_353), init=0.05, sig=None, gate=None, noise=None)
    e = VH.PEngine([dict(row) for _ in range(n)], "RM", 240, "cpu", torch.float64, sample=0.04)
    from va_run import ck_run
    ck_run(e, steps * float(e.dt64[0]))
    return e


for right in (False, True):
    ends.rows[:] = ends.F3
    r1, r2 = run1("rows", right, 3), run2("rows", right, 3)
    for i, f in enumerate(ends.F3):
        a, b = run1(f, right, 1), run2(f, right, 1)
        d1 = max(float((getattr(a, k)[0] - getattr(r1, k)[i])[..., 1:-1].abs().max()) for k in ("h", "q", "Pi"))
        d2 = max(float((getattr(b, k)[0] - getattr(r2, k)[i]).abs().max()) for k in ("h", "q", "Pf"))
        bad += d1 != 0 or d2 != 0
        print("%-8s after %d steps, ends %s: a form per row against forms.py: first code %.1e, second code %.1e (values up to %.2f and %.2f)" % (
            f, steps, "right" if right else "as in out/", d1, d2, float(a.h.abs().max()), float(b.h.abs().max())))
        # first code: dq/dx at x = 0 from the two neighbours of the source node, and -dh/dt of the pumped density in closed form
        t = a.n * a.dt; w = 2 * E.W0; pump = P0 * float(a.P[0, 0, 1]); dq = float((a.q[0, 0, 2] - a.q[0, 0, 0]) / (2 * a.dx[0, 0, 0])); want = -pump * w * math.cos(w * t)
        J = 0.0; mid = float(0.5 * (VH._gh(b.h, b.q, b.Hs, b.hs0, b.Hs * 0, b.hs0 * 0, b.K, b.K0, b.J, b.hs0)[1][0, -1] + b.q[0, -1]))
        ok = (abs(dq - want) < 2e-3 * w * pump and abs(mid - J) < 1e-15) if right and f != "pressure" else None
        bad += ok is False
        print("         first code: dq/dx at x = 0 %+.4f, mass balance asks for %+.4f%s; second code: current at x = L %+.1e" % (
            dq, want, " (density held at the pumped value)" if f != "pressure" else " (while the density is held; it follows the stress during outflow)", mid))
ends.rows[:] = ends.F3; r2 = run2("rows", True, 3, True)
for i, f in enumerate(ends.F3):
    b = run2(f, True, 1, True); d = max(float((getattr(b, k)[0] - getattr(r2, k)[i]).abs().max()) for k in ("h", "q", "Pf", "face_H0")); o = run2(f, True, 1); far = max(float((getattr(b, k) - getattr(o, k)).abs().max()) for k in ("h", "q", "Pf"))
    used = {}
    for middle in (False, True):                             # one step: what the first call of the step gets and gives
        e = run2(f, True, 1, middle, 1); n = VH.step_RMp.__globals__; name = "face_start" if middle else "face"; w = n[name]
        n[name] = lambda h, *a, w=w: used.setdefault(middle, (h.clone(),) + tuple(x.clone() for x in w(h, *a)))[1:]
        from va_run import ck_run
        ck_run(e, 2 * float(e.dt64[0]))
    same = max(float((x - y).abs().max()) for x, y in zip(used[False], used[True]))
    bad += d != 0 or same != 0 or not 0 < far < 0.02
    print("%-8s second code, state at x = 0 at mid-step: a form per row against one form %.1e; its first state against that of forms.py %.1e; after %d steps the two kinds of run differ by at most %.4f" % (f, d, same, steps, far))
print("0 with a problem" if not bad else "%d WITH A PROBLEM" % bad)
sys.exit(1 if bad else 0)
