# -*- coding: utf-8 -*-
"""Stage B, part B3, last cell: gain\\cells_law_G.json, "law_G_loaded" (law G, mirrored, a wire with one capacitor at each end of the sheet).  Array version on the processor.

At a wall (file's text): X dU/dt = I, the current that flows from the sheet into the wire;  B(p = 0) - U = Z I;  no viscous stress at the wall.  B(p = 0) = v_F^2 (sqrt(h) - m_s) + E_s (h - h_s) - V(t) at
the wall (the file's constant is another one; it only shifts the rest value of U).  With q' the current into the sheet, I = -q'.
Scheme: the state at the wall is found as at the source end of a quarter cell (cell3.py, head: the inside state plus the waves that enter, both conditions at all times), at the start and at the middle of the
step, with   m K (h - H0) = - Z q',   m K H0 = m K h_s + V + U - d,   d = v_F^2 (sqrt(h) - m_s - (h - h_s)/(2 m_s))   (d: what the straight line m K (h - h_s) lacks of B; value of the state before).
U advances with the current of the middle of the step, so sheet + capacitors keep their charge exactly.

usage:  b_loaded.py test          the wall against the quarter cell's control end (X so large that U stays), and the charge
        b_loaded.py run [cells]   the slot of the file at its scales, a = 0.002 and 0.01    -> b_raw\\b3_law_G_loaded_<cells>.npz
        b_loaded.py show [cells]"""
import json, math, os, sys, time

import numpy as np
import torch

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); torch.set_num_threads(2); torch.set_grad_enabled(False)
import cell3 as C

RAWB = os.path.join(HERE, "b_raw"); FG = os.path.join(os.path.dirname(HERE), "gain", "cells_law_G.json"); OUT_F = 1.1979


class Loaded(C.Cell3):
    """mirrored cell under law G with a load at both walls; no contact, no noise, no level that changes"""

    def __init__(self, geo, rows, X, Z, **k):
        super().__init__(geo, rows, branch="in", **k); assert self.G_ and geo.mirror and not self.T.shunt and not self.T.noise and self.T.nl == 1
        n = self.n; c = self.c; self.X_, self.Z = torch.full((self.B,), float(X), dtype=torch.float64), torch.full((self.B,), float(Z), dtype=torch.float64); assert all(float((c[k][:, 0] - c[k][:, n - 1]).abs().max()) < 1e-9 for k in ("Hs", "K", "m"))
        self.U = [torch.zeros(self.B, dtype=torch.float64) for _ in (0, 1)]; self.d = [torch.zeros(self.B, dtype=torch.float64) for _ in (0, 1)]; self.Us = []; self.Pf[:, 0] = 0.0; self.Pf[:, n] = 0.0; self.now = 0

    def wall(self, e, hi, qi, Pi, a):
        """(h, q', waves) at the wall e (0 left, 1 right) for the time functions a"""
        c = self.c; i = 0 if e == 0 else self.n - 1; w = self._waves(hi, qi); H0 = c["hs0"] + sum(a[k] * c["F"][k][:, i] for k in range(self.T.NB)) + (self.Un[e] - self.d[e]) / c["mK0"]; h, q, _ = self._end(H0, hi, qi, Pi, w)
        self.d[e] = C.VF2 * (torch.sqrt(h) - c["m0"] - (h - c["hs0"]) / (2 * c["m0"])); return h, q, w

    def step(self, a0, a1, noise):
        c, r, n = self.c, self.r, self.n; h, w, Hx, Wx, Qx, Pf, A = self.h, self.w, self.Hx, self.Wx, self.Qx, self.Pf, self.Hsum; up, lo = slice(1, None), slice(None, -1); NB = range(self.T.NB); In = []
        for e in (0, 1):                                                    # walls at the start of the step
            i, j, s = (0, 1, 1.0) if e == 0 else (n - 1, n - 2, -1.0); q = Qx[:, 1:n + 1]; hi, qi = 1.5 * h[:, i] - 0.5 * h[:, j], s * (1.5 * q[:, i] - 0.5 * q[:, j]); p1, p2 = (Pf[:, 1], Pf[:, 2]) if e == 0 else (Pf[:, n - 1], Pf[:, n - 2]); Pi = 2 * p1 - p2; self.Un = self.U; hb, qb, wv = self.wall(e, hi, qi, Pi, a0); In.append((hi, qi, Pi, hb, qb, wv, p1.clone()))
        self.Un = [self.U[e] - 0.5 * self.dt * In[e][4] / self.X_ for e in (0, 1)]                      # wires at the middle of the step
        Fh = 0.5 * (A - r * (Qx[:, up] - Qx[:, lo])) + c["ch"]; Bx = self.Bx - sum(a1[k] * c["Vx"][k] for k in NB); Fp = (0.5 - 0.25 * c["frf"]) * (Wx[:, up] + Wx[:, lo]) - 0.5 * r * (Bx[:, up] - Bx[:, lo])
        for e in (0, 1):
            f, s = (0, 1.0) if e == 0 else (n, -1.0); Fh[:, f] = In[e][3]; Fp[:, f] = s * C.p_of(In[e][3], In[e][4] / In[e][3])
        R, u = C.closure(Fh, Fp); Fq = Fh * u; Fq[:, 0] = In[0][4]; Fq[:, n] = -In[1][4]; FB = C.VF2 * R + c["Ef"] * Fh + c["Bf"] - sum(a1[k] * c["Vf"][k] for k in NB); S, sp = Fh[:, up] + Fh[:, lo], Fp[:, up] + Fp[:, lo]
        w.add_(-r * (FB[:, up] - FB[:, lo]) - 0.5 * c["fr"] * sp); fac = 2 * c["m"] / S; h.sub_(r * (Fq[:, up] - Fq[:, lo]))
        for e in (0, 1):                                                    # walls at the middle of the step; the wall cells are corrected for them
            i, j, s, f = (0, 1, 1.0, 0) if e == 0 else (n - 1, n - 2, -1.0, n); hi, qi, Pi, hb, qb, wv, p1 = In[e]; q0, q1 = (s * h[:, k] * C.closure(h[:, k], w[:, k])[1] for k in (i, j))
            hm = 0.5 * (hi + 1.5 * h[:, i] - 0.5 * h[:, j]); qm = 0.5 * (qi + 1.5 * q0 - 0.5 * q1) + 0.5 * r * wv[6] * (p1 + 0.5 * Pi); h2, q2, _ = self.wall(e, hm, qm, Pi, a1); p2 = s * C.p_of(h2, q2 / h2)
            h[:, i].add_(q2 - qb, alpha=r); w[:, i].add_(s * r * (C.VF2 * (C.closure(h2, p2)[0] - R[:, f]) + c["E0"] * (h2 - hb)) - 0.5 * c["fr0"] * (p2 - Fp[:, f])); self.U[e] = self.U[e] - self.dt * q2 / self.X_
        w.add_(r * fac * (Pf[:, up] - Pf[:, lo])); self._ghosts(); Pf.mul_(self.cm).add_(self.kk * self.Hsum * (self.Ux[:, up] - self.Ux[:, lo])); Pf[:, 0] = 0.0; Pf[:, n] = 0.0
        self.um = torch.maximum(self.um, self.Ux[:, 1:n + 1].abs().amax(1)); self.low = torch.minimum(self.low, h.amin(1)); self.now += 1
        if self.now % C.PK == 0:
            self.Us.append(torch.stack([self.U[1], self.U[0], h.sum(1) * self.geo.dx]).numpy().copy())


def cell():
    c = json.load(open(FG, encoding="utf-8"))["law_G_loaded"]; l = c["half_lengths_nm"]; return tuple(float(l[k]) for k in ("Si", "gap", "So")), tuple(c["stack_nm"]), c


def test():
    st, stack, c = cell(); lev = c["levels"]["T"]; out = []
    for R in (0.0, 57.2):                                                   # the same half cell seen as a quarter cell from the wall: source = wall, drain = middle; even voltages at 2 THz and at 1 THz
        n = 143; q = C.quarter(n, st[::-1], stack=stack); m = C.mirror(2 * n, st, stack=stack); fq = [("Ss", 1, 0.03, 20.0), ("Sd", 2, 0.15, 0.0)]; fm = [("So", 1, 0.03, 20.0), ("Si", 2, 0.15, 0.0)]; M = max(1751, C.Tables(q, [C.row(dict(T=[lev]), fq, "V")]).m_need)
        a = C.Cell3(q, [C.row(dict(T=[lev]), fq, "V", R=R, env=("steady", "steady"))], m=M, branch="in"); oa = a.run(2 * C.T0); b = Loaded(m, [C.row(dict(T=[lev]), fm, "V", env=("steady", "steady"))], 1e12, R / C.ZU, m=M); b.wall = _plain(b); ob = b.run(2 * C.T0)
        w = max(float(np.abs(oa["yr"] - ob["mid"] + (1 + lev)).max()), float(np.abs(a.h.numpy()[0] - b.h.numpy()[0, n:][::-1]).max()), float(np.abs(a.h.numpy()[0] - b.h.numpy()[0, :n]).max())) if False else max(float(np.abs(a.h.numpy()[0] - b.h.numpy()[0, n:][::-1]).max()), float(np.abs(a.h.numpy()[0] - b.h.numpy()[0, :n]).max()))
        out.append(dict(test="wall against the quarter cell's control end, X = 1e12, straight contact law, R %g" % R, largest_difference_of_the_density_after_two_periods=w, swing=float(np.abs(a.h.numpy()[0] - 1 - lev).max()), passed=w < 1e-9)); print(out[-1], flush=True)
    X, Z = c["load"]["capacitance_in_model_units_X"], c["load"]["series_resistance_ohm_um"] / C.ZU; m = C.mirror(286, st, stack=stack); b = Loaded(m, [C.row(dict(T=[lev]), [("Si", 2, 0.172, 0.0), ("SoR", 1, 0.01, 0.0), ("SoL", 1, -0.01, 0.0)], "V", env=("steady", "steady"))], X, Z); q0 = float(b.h.sum() * m.dx); b.run(2 * C.T0); u = np.array(b.Us); t = u[:, 2, 0] + X * (u[:, 0, 0] + u[:, 1, 0]); out.append(dict(test="charge of the sheet and of both capacitors", largest_change=float(np.abs(t - q0).max()), charge_moved=float(np.abs(u[:, 2, 0] - q0).max()), passed=bool(np.abs(t - q0).max() < 1e-11))); print(out[-1]); C.save(os.path.join(HERE, "b_loaded_test.json"), out)


def _plain(b):
    """the wall with the straight contact law of the quarter cell (d = 0), for the test"""
    def wall(e, hi, qi, Pi, a):
        c = b.c; i = 0 if e == 0 else b.n - 1; w = b._waves(hi, qi); h, q, _ = b._end(c["hs0"] + sum(a[k] * c["F"][k][:, i] for k in range(b.T.NB)) + b.Un[e] / c["mK0"], hi, qi, Pi, w); return h, q, w
    return wall


def run(n):
    st, stack, c = cell(); g = C.mirror(n, st, stack=stack); X, Z = c["load"]["capacitance_in_model_units_X"], c["load"]["series_resistance_ohm_um"] / C.ZU; K = [(s, a, ph) for a in (0.002, 0.01) for s in c["slot_scales"] for ph in (0.0, 90.0)]
    R = [C.row(dict(T=[c["levels"]["T"]]), [(v["electrode"], v["THz"], s * v["a"], v["phase_deg"]) for v in c["voltages_at_scale_1"]] + [("SoR", 1, a, ph), ("SoL", 1, -a, ph)], "V") for s, a, ph in K]; b = Loaded(g, R, X, Z); o = b.run(C.RT[0] + 0.1, C.log); u = np.array(b.Us); t = (np.arange(len(u)) + 1) * C.PK * b.dt; z = C.fit(t, 0.5 * (u[:, 0] - u[:, 1]), C.RT[0] - C.T0, C.RT[0])[0]; y = C.output(C.reads(o, b.T, 1, ends=C.RT[:1])["y"], g)[:, 0, 0]
    np.savez(os.path.join(RAWB, "b3_law_G_loaded_%d.npz" % n), scale=[k[0] for k in K], input=[k[1] for k in K], phase=[k[2] for k in K], U=z, y=y, t=t[::4], odd_U=0.5 * (u[::4, 0] - u[::4, 1]), umax=o["umax"].max(0), low=o["low"].min(0), cells=n, m=b.T.m, seconds=o["seconds"], finished=time.strftime("%Y-%m-%d %H:%M:%S")); show(n)


def gains(n):
    d = np.load(os.path.join(RAWB, "b3_law_G_loaded_%d.npz" % n)); out = []
    for i in range(0, len(d["scale"]), 2):
        z = d["U"][i:i + 2] * OUT_F / d["input"][i]; s = np.linalg.svd(np.stack([z.real, z.imag]), compute_uv=False); w = d["y"][i:i + 2] / d["input"][i]; s2 = np.linalg.svd(np.stack([w.real, w.imag]), compute_uv=False); out.append(dict(scale=float(d["scale"][i]), input=float(d["input"][i]), largest=float(s[0]), smallest=float(s[1]), density_largest=float(s2[0]), density_smallest=float(s2[1]), umax=float(d["umax"][i:i + 2].max()), density_min=float(d["low"][i:i + 2].min()), response=[[float(x.real), float(x.imag)] for x in z], cells=n, m=int(d["m"])))
    return out


def show(n):
    e = cell()[2]["law_G"]["one_slot_gain_with_load_largest_smallest"]; f = lambda s: "; ".join("%s" % v["%g" % s if s not in (1.0,) else "1.0"] for v in e.values()); print("\n| cells | scale | input | gains with the load: largest, smallest (odd part of the wire's voltage) | gains of the density at the wall | largest speed | lowest density | the gain lane's two programs |\n|---|---|---|---|---|---|---|---|")
    for x in gains(n):
        print("| %d | %g | %g | %.4f, %.4f | %.4f, %.4f | %.4f | %.4f | %s |" % (n, x["scale"], x["input"], x["largest"], x["smallest"], x["density_largest"], x["density_smallest"], x["umax"], x["density_min"], f(x["scale"])))


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    test() if a[0] == "test" else dict(run=run, show=show)[a[0]](int(a[1]) if len(a) > 1 else C.cells_for(cell()[0]))
