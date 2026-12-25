# -*- coding: utf-8 -*-
"""Part VI's second code with a real contact at the source end, put in from outside.  No file of the package is changed.

The package's engine (phase/code/r3core.py, R3Engine) and its time step (phase/code/va_h_core.py, step_RMp) are used as they are, except for
the two ends of the cell.  The step is taken from the package's own source text and three places in it are replaced in memory.

THE ENDS OF THE CELL
Source end, x = 0.  Inside state continued in a straight line to x = 0:  hi, qi, Pi.  The equations carry three waves there, with speeds that solve
      l^3 - 2 u l^2 - D l + k u = 0,     D = c^2 + k - u^2,   c^2 = K h,   k = nu0/tau_ee,   u = qi/hi:
a fast wave into the cell (speed l > 0), a fast wave out of it (g < 0) and a slow wave with the sign of u (speed s u, s = -k/(l g)).  Only waves that
enter the cell may be added to the inside state:
      (h, q, P) at x = 0  =  (hi, qi, Pi) + a (1, l, Pl) + b (1, s u, Ps),      Pl = -k (1 - u/l),   Ps = -k - l g.
Conditions:
      contact law            m K [h - H0(t)] = - Z [q - J]            (Z = 0: the density H0(t) is imposed, Part VI's ideal end)
      fluid flows in, u > 0  two waves enter:  the contact law and P = 0                        -> a and b
      fluid flows out        one wave enters:  the contact law alone (form "density"), b = 0    -> a = - [m K (hi - H0) + Z (qi - J)] / (m K + Z l)
                             or, form "pressure":  K h^2/2 - P = K H^2/2 with H = H0 - Z (q - J)/(m K)
h and q at the end are found together, so nothing is fed back from an earlier stage; m K + Z l is positive for every Z >= 0.
The state is taken at the middle of the time step: a first state from the start of the step, the step, then a second state from the first two cells
half-way through the step and from H0 half a step later; the first cell is stepped again with it.
Drain end, x = L.  q = J at x = L itself: the ghost cell beyond the end holds 2 J - q, so that the current half-way is J, the flux through x = L is J,
and the same current stands in the fluid speed that the viscous stress takes.  No condition on the stress.

SWITCHES (per row, so that rows with different ends can run in one batch)
      R        resistance of the contact in ohm um (default 0);  Z = R / 169.75
      Rlaw     0 (default): R as given;  p > 0: R times (rest density at x = 0)^(-p), e.g. 0.5 for a contact that follows the density under it
      form     "density" (default) | "pressure" | "both_end" (two conditions at all times, at x = 0; only without a contact)
      drain    "end" (default) | "published" (q = J in the ghost cell, half a grid cell outside)
      face     "mid" (default) | "start" (state at x = 0 from the start of the step, as control/source_forms.py has it)
and for a whole batch   published=True: Part VI's own step and conditions, untouched (density in the ghost cell, stress 0 at all times).
"density" with drain "published" and face "start" is control/source_forms.py's form "density"; the same for "pressure".

Subagent "second" of the contact test, 23 December 2026 (Claude Opus 5.6).
"""
import inspect
import json
import math
import os
import sys

import numpy as np
import torch

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.environ.get("DRIFTGATE") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "fable-model-driftgate")
PLAN = json.load(open(os.path.join(HERE, "..", "common", "plan_values.json"), encoding="utf-8"))
CODE = os.path.join(PKG, "phase", "code")
if CODE not in sys.path:
    sys.path.insert(0, CODE)
import p6core as P          # noqa: E402
import r3core as R3         # noqa: E402
import va_h_core as VH      # noqa: E402
from va_h_core import F0, NU0_353, TAU, TEE_353, TP, W0  # noqa: E402,F401

ZU = float(PLAN["impedance_unit_ohm_um"])           # ohm um per model unit of resistance
JTH = 0.119222                                      # threshold of the main cell with viscosity, second code
RT = [38.864, 42.864, 46.864, 50.864, 54.864]       # the five read ends
NOISE = PLAN["noise_size_part_vi"]["second"]        # Part VI's noise size, 0.00384
R23 = 2 * math.pi / 3


# ------------------------------------------------------------------------------------------------ the state at x = 0
def speeds(u, D, k):
    """largest and smallest root of l^3 - 2 u l^2 - D l + k u = 0 (three real roots), in closed form"""
    u2 = u * u
    r = torch.sqrt((D + (4.0 / 3.0) * u2) / 3.0)
    a3 = torch.acos(u * ((2.0 / 3.0) * D + (16.0 / 27.0) * u2 - k) / (2.0 * r * r * r)) / 3.0
    c, s = torch.cos(a3), torch.sin(a3)
    m = (2.0 / 3.0) * u
    return m + 2.0 * r * c, m - r * (c + math.sqrt(3.0) * s)


class Ends:
    """The settings of the ends for the rows of one batch, and what one step needs of them."""

    def __init__(self, n, dev="cpu", R=None, Rlaw=None, form=None, drain=None, face=None):
        one = lambda v, d: list(v) if v is not None else [d] * n
        R, Rlaw, form, drain, face = one(R, 0.0), one(Rlaw, 0.0), one(form, "density"), one(drain, "end"), one(face, "mid")
        assert all(f in ("density", "pressure", "both_end") for f in form) and all(d in ("end", "published") for d in drain)
        assert all(f in ("mid", "start") for f in face) and all(r >= 0 for r in R)
        assert all(r == 0 for r, f in zip(R, form) if f == "both_end"), "two conditions at all times only without a contact: with one the two equations can become dependent while fluid flows out (t0_quick.py)"
        T = lambda a: torch.tensor(np.asarray(a, float), dtype=torch.float64, device=dev)
        B = lambda a: torch.tensor(np.asarray(a, bool), device=dev)
        self.Z = T([r / ZU for r in R]); self.p = T(Rlaw); self.any_p = any(p != 0 for p in Rlaw)
        self.pres = B([f == "pressure" for f in form]); self.any_pres = any(f == "pressure" for f in form)
        self.both = B([f == "both_end" for f in form]); self.any_both = any(f == "both_end" for f in form)
        self.w = T([1.0 if d == "end" else 0.0 for d in drain]); self.at_end = B([d == "end" for d in drain])
        self.all_end = all(d == "end" for d in drain)
        self.start = B([f == "start" for f in face]); self.any_start = any(f == "start" for f in face); self.all_start = all(f == "start" for f in face)
        self.now = None
        self.once = False                                                       # True: the wave speeds of the first state of a step serve for the second one too (contact_fast.py)

    def contact(self, hs0, K0):
        """m K and Z at x = 0 for the present rest density there"""
        return torch.sqrt(hs0) * K0, self.Z * hs0 ** (-self.p) if self.any_p else self.Z

    def solve(self, hi, qi, Pi, K0, mK, Z, H0, J, k, waves=None):
        """the state at x = 0 from the inside state and the conditions.  waves: the speeds of the waves (u, l, l g), if they are known already"""
        u = qi / hi
        inn = u > 0
        if waves is None:
            l, g = speeds(u, k + K0 * hi - u * u, k)
            lg = l * g
        else:
            u, l, lg = waves
        self.waves = (u, l, lg)
        su = -k * u / lg                                                        # speed of the slow wave
        Pl, Ps = k * (u / l - 1.0), -k - lg                                     # stress per unit of density in the fast wave into the cell, in the slow wave
        E = mK * (hi - H0) + Z * (qi - J)                                       # by how much the inside state misses the contact law
        A1, A2 = mK + Z * l, mK + Z * su
        out = -E / A1                                                           # fluid flows out: one condition
        if self.any_pres:
            p = out
            for _ in range(4):
                hh = hi + p; H = H0 - Z * (qi + l * p - J) / mK
                p = p - (0.5 * K0 * (hh * hh - H * H) - Pi - Pl * p) / (K0 * hh - Pl + K0 * H * Z * l / mK)
            out = torch.where(self.pres, p, out)
        det = A1 * Ps - A2 * Pl                                                 # fluid flows in: two conditions
        a2, b2 = (Pi * A2 - E * Ps) / det, (E * Pl - Pi * A1) / det
        if self.any_both:
            inn = inn | self.both
        a = torch.where(inn, a2, out); b = torch.where(inn, b2, torch.zeros_like(b2))
        return hi + a + b, qi + l * a + su * b, torch.where(inn, torch.zeros_like(Pi), Pi + Pl * a)

    # ---- called from inside the step
    def first(self, h, q, hs, qs, K0, H0, J, vis):
        """state at x = 0 from the start of the step, and the current through x = L; hs, qs are the values on the faces at the middle of the step"""
        Pf, nu0, tee = vis; x = self.now
        x["k"] = nu0 / tee
        hb, qb, Pb = self.solve(1.5 * h[:, 0] - 0.5 * h[:, 1], 1.5 * q[:, 0] - 0.5 * q[:, 1], 2 * Pf[:, 1] - Pf[:, 2], K0, x["mK"], x["Z"], H0, J, x["k"])
        Pf[:, 0] = Pb
        x["face"] = (hb, qb, Pb)
        qL = J if self.all_end else torch.where(self.at_end, J, qs[:, -1])
        return torch.cat([hb[:, None], hs[:, 1:]], 1), torch.cat([qb[:, None], qs[:, 1:-1], qL[:, None]], 1)

    def second(self, h, q, hn, qn, hs, qs, hrh, kh, F2s, lmh, J, Hs, K0, dx, dt, tau, vis):
        """state at x = 0 at the middle of the step; the first cell is stepped again with it (the last lines of the step once more)"""
        Pf, _, _ = vis; x = self.now; H0m = x["H0m"]
        if self.all_start:
            return hn, qn
        new = qn[:, :2] + dt[:, None] * (Pf[:, 1:3] - Pf[:, :2]) / dx[:, None]      # the step adds the stress to q at its end (_visc)
        hm, qm = 0.5 * (h[:, :2] + hn[:, :2]), 0.5 * (q[:, :2] + new)
        hb, qb, Pb = self.solve(1.5 * hm[:, 0] - 0.5 * hm[:, 1], 1.5 * qm[:, 0] - 0.5 * qm[:, 1], 2 * Pf[:, 1] - Pf[:, 2], K0, x["mK"], x["Z"], H0m, J, x["k"],
                                self.waves if self.once else None)
        if self.any_start:
            hb, qb, Pb = (torch.where(self.start, a, b) for a, b in zip(x["face"], (hb, qb, Pb)))
        Pf[:, 0] = Pb
        x["face"] = (hb, qb, Pb)
        b = hs[:, 1]; ra, rb, ka, kb = hrh[:, 0], hrh[:, 1], kh[:, 0], kh[:, 1]; r = dt / dx
        X = 0.5 * ((b * rb - 0.5 * b * b) + (hb * ra - 0.5 * hb * hb))
        hh = 0.5 * (b + hb); qh = 0.5 * (qs[:, 1] + qb)
        force = (0.5 * (kb + ka) * hh * (rb - ra) + (kb - ka) * X) / dx - 0.5 * (ka + kb) * hh * (hh - 0.5 * (ra + rb)) * (lmh[:, 1] - lmh[:, 0]) / dx
        h0 = h[:, 0] - r * (qs[:, 1] - qb)
        q0 = q[:, 0] - r * (F2s[:, 1] - (qb * qb / hb + 0.5 * ka * hb * hb)) + dt * (force - (qh - hh * J / Hs[:, 0]) / tau)
        return torch.cat([h0[:, None], hn[:, 1:]], 1), torch.cat([q0[:, None], qn[:, 1:]], 1)


def _build():
    """the package's step with the two ends replaced"""
    def _gh(h, q, Hs, hs0, dR, dr0, K, K0, J, H0, c):                           # as in the file, but the ghost cell beyond the drain holds 2 J - q
        H = torch.cat([H0[:, None], h, h[:, -1:]], 1)
        Q = torch.cat([(H0 * q[:, 0] / h[:, 0])[:, None], q, (J + c.w * (J - q[:, -1]))[:, None]], 1)
        Hsg = torch.cat([hs0[:, None], Hs, Hs[:, -1:]], 1)
        Hr = Hsg + torch.cat([dr0[:, None], dR, dR[:, -1:]], 1)
        Kg = torch.cat([K0[:, None], K, K[:, -1:]], 1)
        return H, Q, Hsg, Hr, Kg

    def _visc(hn, qn, J, dxc, dtc, c, Pf, nu0, tee):                             # as in the file, but the stress at x = 0 is the one of the state there
        qn = qn + dtc * (Pf[:, 1:] - Pf[:, :-1]) / dxc
        U = torch.cat([qn / hn, ((J + c.w * (J - qn[:, -1])) / hn[:, -1])[:, None]], 1)
        Hh = torch.cat([hn, hn[:, -1:]], 1)
        hf = 0.5 * (Hh[:, 1:] + Hh[:, :-1])
        dudx = (U[:, 1:] - U[:, :-1]) / dxc
        Pf[:, 1:].add_(dtc / tee[:, None] * (nu0[:, None] * hf * dudx - Pf[:, 1:]))
        return qn
    src = inspect.getsource(VH.step_RMp)
    for old, new in (
            ("def step_RMp(h, q, Hs, hs0, dR, dr0, K, K0, J, H0, dx, dt, tau, vis=None):", "def step_contact(h, q, Hs, hs0, dR, dr0, K, K0, J, H0, dx, dt, tau, vis, c):"),
            ("_gh(h, q, Hs, hs0, dR, dr0, K, K0, J, H0)", "_gh(h, q, Hs, hs0, dR, dr0, K, K0, J, H0, c)"),
            ("    F2s = qs * qs / hs + 0.5 * kh * hs * hs\n", "    hs, qs = c.first(h, q, hs, qs, K0, H0, J, vis)\n    F2s = qs * qs / hs + 0.5 * kh * hs * hs\n"),
            ("    if vis is not None:\n        qn = _visc(hn, qn, H0, J, dxc, dtc, *vis)\n",
             "    hn, qn = c.second(h, q, hn, qn, hs, qs, hrh, kh, F2s, lmh, J, Hs, K0, dx, dt, tau, vis)\n    qn = _visc(hn, qn, J, dxc, dtc, c, *vis)\n")):
        assert src.count(old) == 1, old
        src = src.replace(old, new)
    ns = dict(VH.__dict__, _gh=_gh, _visc=_visc)
    exec(compile(src, "step_RMp with the ends of contact_second.py", "exec"), ns)
    return ns["step_contact"]


step_contact = _build()


def step_at_rest(h, q, Hs, hs0, dR, dr0, K, K0, J, H0, dx, dt, tau, vis=None, drain="end"):
    """the same step for the search of the steady state (nothing moves in time; q = J there, so the contact plays no part)"""
    c = Ends(h.shape[0], drain=[drain] * h.shape[0]); mK, Z = c.contact(hs0, K0)
    c.now = dict(H0m=H0, mK=mK, Z=Z)
    if vis is None:
        z = torch.zeros_like(J); vis = (torch.zeros(h.shape[0], h.shape[1] + 1, dtype=h.dtype), z, z + TEE_353)
    return step_contact(h, q, Hs, hs0, dR, dr0, K, K0, J, H0, dx, dt, tau, vis, c)


# ------------------------------------------------------------------------------------------------ the engine
class Engine(R3.R3Engine):
    """R3Engine with the ends above.  Rows as in R3Engine, with the keys R, Rlaw, form, drain, face of this file.
    published=True: Part VI's own engine, step and conditions (the keys of this file must then be absent)."""

    def __init__(self, rows, dev="cpu", ncell=240, published=False, **kw):
        self.published = published
        if published:
            assert not any(k in r for r in rows for k in ("R", "Rlaw", "form", "drain", "face"))
            super().__init__(rows, dev=dev, ncell=ncell, **kw)
            return
        used = VH.step_RMp
        VH.step_RMp = step_at_rest                                              # Newton's search for the steady state (p6core.Lin) takes the step from the module
        try:
            super().__init__(rows, dev=dev, ncell=ncell, **kw)
            VH.step_RMp = lambda *a: step_at_rest(*a, drain="published")        # rows with the published drain start from the steady state of that drain
            for key in sorted({(r["J"], r["l1"][0], r["l2"][0]) for r in rows if r.get("drain") == "published"}):
                mine = [i for i, r in enumerate(rows) if r.get("drain") == "published" and (r["J"], r["l1"][0], r["l2"][0]) == key]
                assert all(rows[i]["cell"]["st_nm"] == rows[mine[0]]["cell"]["st_nm"] for i in mine)
                Ln = P.Lin(rows[mine[0]]["cell"], *key, True, ncell, m=self.m); U = Ln.steady()[0].to(dev); n = self.n; self.newton_res.append(Ln.res)
                for i in mine:
                    self.h[i], self.q[i], self.Pf[i] = U[:n], U[n:2 * n], U[2 * n:]
        finally:
            VH.step_RMp = used
        col = lambda k, d: [r.get(k, d) for r in rows]
        self.ends = Ends(self.B, dev, col("R", 0.0), col("Rlaw", 0.0), col("form", "density"), col("drain", "end"), col("face", "mid"))
        self.uf = torch.zeros(self.B, dtype=torch.float64, device=dev)          # largest fluid speed at x = 0 itself, over the whole run

    def step(self, j):
        if self.published:
            return super().step(j)
        t = self.t; c = self.ends
        if j % R3.PK == 0:
            Hs, K, hs0, K0 = self.prof_t(t + 0.5 * self.dt)
            self._prof = (Hs, K, hs0, K0) + c.contact(hs0, K0)
        Hs, K, hs0, K0, mK, Z = self._prof
        i = j % R3.NZK
        if i == 0:
            self._n0 = self.noise(t); self._n1 = self.noise(t + R3.NZK * self.dt)
        f, fm = i / R3.NZK, (i + 0.5) / R3.NZK
        a, ah = self.clock(t), self.clock(t + 0.5 * self.dt)
        H0 = hs0 + a + ((1 - f) * self._n0 + f * self._n1)                      # density that the lead asks for: at the start of the step
        H0m = hs0 + ah + ((1 - fm) * self._n0 + fm * self._n1)                  # and at its middle
        if self.ext is not None:
            H0 = H0 + self.extdrive(t); H0m = H0m + self.extdrive(t + 0.5 * self.dt)
        atg = ah * self.c_tg
        c.now = dict(H0m=H0m, mK=mK, Z=Z)
        hn, qn = step_contact(self.h, self.q, Hs, hs0, atg[:, None] + self.zn, atg, K, K0, self.J, H0, self.dxt, self.dtt, self.tau,
                              (self.Pf, self.nu, self.tee), c)
        self.h.copy_(hn); self.q.copy_(qn); self.t.add_(self.dt)
        u = (qn / hn).abs(); us = u.amax(1); ul = u.argmax(1)
        big = us > self.um
        self.uloc.copy_(torch.where(big, ul, self.uloc)); self.utim.copy_(torch.where(big, self.t, self.utim))
        self.um.copy_(torch.maximum(self.um, us))
        self.uf.copy_(torch.maximum(self.uf, (c.now["face"][1] / c.now["face"][0]).abs()))
        return Hs


# ------------------------------------------------------------------------------------------------ rows and reading
def row(level, clock, bias=0.0, nslot=3, win=True, mode="tg", noise=None, seed=None, levels=None, **ends):
    """one row of the main cell.  level: the held source-side level, or levels = one per slot; bias in units of the threshold"""
    l1 = list(levels) if levels is not None else [level] * nslot
    return dict(cell=P.G1(), J=bias * JTH, l1=l1, l2=[0.0] * len(l1), clk=dict(amp=clock, mode=mode if clock else "none", win=win),
                noise=None if not noise else dict(amp=noise, seed=int(seed)), edge="E6", x=1.0, **ends)


def read_rows(eng, res, nslot, ends=RT):
    """drain phasors [row][slot][read end], largest fluid speed in the grid cells and at x = 0"""
    Z = np.array([R3.slot_phasors(res["t"][i], res["y"][i], nslot, ends, P.SLOT) for i in range(eng.B)])
    um = np.array([res["um"][i][res["t"][i] <= nslot * P.SLOT + 1e-9].max() for i in range(eng.B)])
    uf = eng.uf.cpu().numpy() if hasattr(eng, "uf") else np.full(eng.B, np.nan)
    return Z, um, uf


def save(path, obj):
    P.save_json(path, obj)


log = P.log
