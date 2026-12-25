# -*- coding: utf-8 -*-
"""Part VI's first code without a contact: every correction of the source end on and off by itself, in every order.  No file of the package or of this morning's
folders is changed.  Subagent "gap", 23 December 2026 (Claude Opus 5.6).

The functions below are those of control/source_forms.py (first) and of first/t2_no_contact.py (zero, mirror), with a switch for every row, so that all variants run in
one batch.

THE SWITCHES
  number   how many conditions while fluid flows out
             "two"       density, and the stress mirrored with the opposite sign about x = 0, at all times (as published)
             "one"       density kept, no condition on the stress (the ghost values of speed and stress continue the inside in a straight line)
             "pressure"  K h^2/2 - P = K H0^2/2 kept instead of the density, no condition on the stress
  zero     True: the stress at x = 0 itself is set to 0 whenever two conditions are set.  False: the odd mirror alone keeps it small ("two", as published), or lets it
           decay by itself after the flow has turned inward ("one", "pressure": as control/source_forms.py has it)
  mirror   "even" (as published: q[0] = q[2]) | "mass" (q[0] = q[2] + 2 dx dh/dt, from the mass balance at x = 0)
and besides these the source end "wave" of first/contact_first.py with a contact of zero (no mirror at all), form density or pressure.

usage: gap_first.py run <N>      N = 99, 199, 399 -> raw_first_<N>.json
"""
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
os.environ["HA_DEVICE"] = "cpu"
sys.path.insert(0, os.path.join(HERE, "..", "first"))
import numpy as np                                                              # noqa: E402
import contact_first as C                                                       # noqa: E402
import held as H                                                                # noqa: E402

torch, G = C.torch, C.G
PUB = C.BASE                                                                    # the package's class, unchanged
STATES = [("N 0.140 bit 0", 0.0, 0.140, -0.20), ("N 0.140 bit 1", 0.0, 0.140, 0.40), ("N 0.120 bit 0", 0.0, 0.120, -0.20), ("N 0.120 bit 1", 0.0, 0.120, 0.40),
          ("D 0.060 bit 0", 0.5, 0.060, -0.20), ("D 0.060 bit 1", 0.5, 0.060, 0.40)]
FLAGS = []                                                                      # the variant of every row of the batch that is built next


class GapSim(PUB):
    def __init__(self, *a, **kw):
        super().__init__(*a, **kw)
        assert len(FLAGS) == self.B and self.pi_bc == "odd" and self.visc and self.links is None and self.C == 1 and self.sig is None
        m = lambda f: torch.tensor([bool(f(v)) for v in FLAGS], device=G.DEV).reshape(self.B, 1)
        self.f_one = m(lambda v: v["number"] in ("one", "pressure")); self.f_pres = m(lambda v: v["number"] == "pressure")
        self.f_zero = m(lambda v: v["zero"]); self.f_mass = m(lambda v: v["mirror"] == "mass")
        self.Ksrc = self.K_static[..., 1]; self._dh = dict(call=0, old=[])

    def _bc(self, h, q, clamp):
        clamp = torch.where(self.f_pres & (q[..., 1] < 0), torch.sqrt((clamp ** 2 + 2 * self.Pi[..., 1] / self.Ksrc).clamp(min=1e-12)), clamp)      # control/source_forms.py
        super()._bc(h, q, clamp)
        m = self._dh; now = h[..., 1].clone(); k = m["call"] % 3; m["call"] += 1                                                                       # first/t2_no_contact.py, mirror()
        if k == 0:
            m["old"] = [now] + m["old"][1:]
        old = m["old"][1:] if k == 0 else m["old"]
        if len(old) > 1:
            d = (3 * now - 4 * old[0] + old[1]) / (2 * self.dt)
            q[..., 0] = torch.where(self.f_mass, q[..., 0] + 2 * self.dx[..., 0] * d, q[..., 0])
        if k == 2:
            m["old"] = [now] + m["old"][:2]

    def _u_visc(self, q, h):
        uu = q / h
        self.out = (q[..., 1] < 0) & self.f_one
        uu[..., 0] = torch.where(self.out, 2 * uu[..., 1] - uu[..., 2], uu[..., 0])
        return uu

    def _pi_ghost(self, Pi):
        N = self.N
        Pi[..., 0] = torch.where(self.out, 2 * Pi[..., 1] - Pi[..., 2], -Pi[..., 2]); Pi[..., N + 2] = Pi[..., N]
        Pi[..., 1] = torch.where(self.f_zero & ~self.out, torch.zeros_like(Pi[..., 1]), Pi[..., 1])


VARIANTS = [dict(number=n, zero=z, mirror=m) for n in ("two", "one", "pressure") for z in (False, True) for m in ("even", "mass")]


def run(N, variants=VARIANTS, waves=True):
    torch.set_num_threads(2)
    fn = os.path.join(HERE, "raw_first_%d.json" % N)
    if os.path.exists(fn):
        sys.exit("is there already: " + fn)
    out = []; t0 = time.time()

    def keep(r, items):
        for i, (v, s) in enumerate(items):
            out.append(dict(v, state=s[0], bias=s[1], clock=s[2], level=s[3], Z=[[[r["Z"][i, e, k].real, r["Z"][i, e, k].imag] for e in range(5)] for k in range(3)], umax=float(r["umax"][i]), dead=bool(r["dead"][i])))      # Z[slot][read end]
    items = [(v, s) for v in variants for s in STATES]
    FLAGS[:] = [v for v, _ in items]
    used = C.BASE; C.BASE = GapSim
    try:
        r = H.run_held([dict(J=s[1] * C.JTH, A=s[2], s=s[3]) for _, s in items], N=N, ends="package")
    finally:
        C.BASE = used
    keep(r, items); print("switches: %d rows, %d cells, %.0f s, dead %d" % (len(items), N, r["seconds"], sum(r["dead"])), flush=True)
    if waves:
        items = [(dict(number=f, zero=True, mirror="wave"), s) for f in ("one", "pressure") for s in STATES]
        r = H.run_held([dict(J=s[1] * C.JTH, A=s[2], s=s[3], form="density" if v["number"] == "one" else "pressure") for v, s in items], N=N, ends="wave")
        keep(r, items); print("wave form: %d rows, %.0f s, dead %d" % (len(items), r["seconds"], sum(r["dead"])), flush=True)
    json.dump(dict(cells=N, npp=400 * (N + 1) // 100, read_ends=H.TR5, seconds=time.time() - t0, device="cpu", rows=out), open(fn + ".tmp", "w")); os.replace(fn + ".tmp", fn)
    print("stored", fn, flush=True)


if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] != "run":
        sys.exit(__doc__)
    run(int(sys.argv[2]))
