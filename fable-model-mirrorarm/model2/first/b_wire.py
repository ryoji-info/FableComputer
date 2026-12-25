# -*- coding: utf-8 -*-
"""Stage B, part B3: the loaded cell of gain\\cells_law_G.json once more with the second program (b_indep.py: staggered grid, central differences, Runge-Kutta of fourth order), now with a wire at both ends of the sheet.
Written 24 December 2026 by the third subagent.  Processor only.   writes b_wire_<what>.json
Why: with the pump this lane's code (b_load.py) gives 40 to 50 % more gain than lane D at x 0.9, without the pump the same gain.

Law G.  The momentum per carrier stands on all N + 1 faces, the two walls included.  At a wall (half a cell between the last middle and the wall, no stress at the wall, I = flow out of the sheet into the wire):
   p_t = - (B_w - B_last)/(dx/2) - p/tau + (m/h_w) (0 - P_last)/(dx/2) ,   h_w from  phi0(h_w) = U + Z I ,   phi0 = vF^2 (sqrt(h) - c) + E (h - h_s) - V ,   B_w = phi0 + vF^2 sqrt(h_w) (G - 1) ,   X dU/dt = I
c = m (plan2: zero at rest; the wires start without charge) or c = 1 (the letter of lane D's file: "- v_F^2").  With c = 1 the same constant would have to stand in B everywhere, which changes nothing in the sheet (B_x only), but the
wires then start with a voltage step of vF^2 (m - 1) = 0.0265 and take 0.7 % of the sheet's charge.
usage: b_wire.py slots | rates"""
import json
import math
import os
import sys
import time

import numpy as np

import b_indep as I
from b_indep import EPS, F0, LU, NU0, PS, TAU, TC, TEE, VF, VF2, W0
from cell3 import HERE

LOAD = I.Q.block("law_G_loaded")["load"]; X0, Z0 = float(LOAD["capacitance_in_model_units_X"]), float(LOAD["series_resistance_ohm_um"]) / 169.75


class Wire(I.Prog):
    def __init__(self, scales, N, per, filt, c="m", X=X0, Z=Z0):
        super().__init__("law_G_loaded", scales, "G", N, per, filt); d = I.Q.block("law_G_loaded"); assert list(d["levels"]) == ["T"] and [v["electrode"] for v in d["voltages_at_scale_1"]] == ["Si"]
        self.X, self.Z = X, Z; self.hw = float(self.hs[-1]); self.mw = math.sqrt(self.hw); self.Ew = float(self.E[-1]); self.c = self.mw if c == "m" else 1.0; self.Vw = self.K1                  # uniform rest density; the pump stands on Si only, the input on the outer gates reaches the walls in full
        assert abs(self.V[:, -1]).max() < 1e-12 and np.ptp(self.hs) < 1e-12
        dT, dS, dB = d["stack_nm"]; tS = (1 / dT) / (1 / dT + 1 / dS); self.out = (1 - tS) / self.K1

    def wall(self, p, U, V, h0):
        """density, speed and B at the walls (B, 2): left, right; p outward"""
        h = h0
        for _ in range(6):
            b = self.vel(p, h); Iw = h * VF * b; f = VF2 * (np.sqrt(h) - self.c) + self.Ew * (h - self.hw) - V - U - self.Z * Iw
            # derivative with the momentum fixed; the small change of u with h is left out (the steps still end at the zero of f)
            h = h - f / (VF2 / (2 * np.sqrt(h)) + self.Ew - self.Z * VF * b)
        b = self.vel(p, h); return h, b, VF2 * (np.sqrt(h) * (1 - b * b) ** -0.25 - self.c) + self.Ew * (h - self.hw) - V

    @staticmethod
    def vel(p, h):
        X2 = p * p / (VF2 * h); return p / (VF * np.sqrt(h)) * np.sqrt(2 / (X2 + np.sqrt(X2 * X2 + 4)))

    def rhs2(self, t, h, p, P, U, env, inp):
        e = env(t); a = 0 if inp is None else inp(t) * e; V = e * self.S * (self.V[0] * math.sin(2 * W0 * t) + self.V[1] * math.cos(2 * W0 * t)) + a * self.odd; dx = self.dx; hf = 0.5 * (h[:, 1:] + h[:, :-1]); q = p[:, 1:-1]; bf = self.vel(q, hf); out = np.array([-1.0, 1.0])
        hw, bw, Bw = self.wall(p[:, [0, -1]] * out, U, a * self.Vw * out, h[:, [0, -1]]); Iw = hw * VF * bw
        qa = np.concatenate([-Iw[:, :1], hf * VF * bf, Iw[:, 1:]], 1); ua = np.concatenate([-VF * bw[:, :1], VF * bf, VF * bw[:, 1:]], 1); pc = 0.5 * (p[:, 1:] + p[:, :-1]); bc = self.vel(pc, h); Bm = VF2 * (np.sqrt(h) * (1 - bc * bc) ** -0.25 - self.c) + self.E * (h - self.hs) - V
        dp = np.empty_like(p); dp[:, 1:-1] = -(Bm[:, 1:] - Bm[:, :-1]) / dx + self.mf / hf * (P[:, 1:] - P[:, :-1]) / dx; dp[:, 0] = -(Bm[:, 0] - Bw[:, 0]) / (dx / 2) + self.mw / hw[:, 0] * P[:, 0] / (dx / 2); dp[:, -1] = -(Bw[:, 1] - Bm[:, -1]) / (dx / 2) - self.mw / hw[:, 1] * P[:, -1] / (dx / 2)
        return -(qa[:, 1:] - qa[:, :-1]) / dx, dp - p / TAU, (-P + NU0 * h * (ua[:, 1:] - ua[:, :-1]) / dx) / TEE, Iw / self.X, np.abs(ua.real).max(1)

    def soft(self, a):
        b = a.copy(); b[:, 2:-2] = a[:, 2:-2] - self.f / 16 * (a[:, 4:] - 4 * a[:, 3:-1] + 6 * a[:, 2:-2] - 4 * a[:, 1:-3] + a[:, :-4]); return b

    def go(self, s, n0, n, env, inp=None, look=False):
        dt = self.dt; um = np.zeros(self.B); hm = np.full(self.B, 9.0); rec = []
        for i in range(n0, n0 + n):
            t = i * dt
            if look:
                rec.append((s[3][:, 1] - s[3][:, 0]) / 2)
            a = self.rhs2(t, *s, env, inp); b = self.rhs2(t + dt / 2, *[x + dt / 2 * k for x, k in zip(s, a)], env, inp); c = self.rhs2(t + dt / 2, *[x + dt / 2 * k for x, k in zip(s, b)], env, inp); d = self.rhs2(t + dt, *[x + dt * k for x, k in zip(s, c)], env, inp)
            s = [x + dt / 6 * (k1 + 2 * k2 + 2 * k3 + k4) for x, k1, k2, k3, k4 in zip(s, a, b, c, d)]; s[:3] = [self.soft(x) for x in s[:3]]; um = np.fmax(um, a[4]); hm = np.fmin(hm, s[0].real.min(1))
        return s, um, hm, rec

    def rest(self):
        return [np.tile(self.hs, (self.B, 1)), np.zeros((self.B, self.N + 1)), np.zeros((self.B, self.N)), np.zeros((self.B, 2))]

    def slots2(self, a=0.002, read=38.864, before=0.0):
        """one slot from rest; before: time units between the connection of the wires and the start of the slot"""
        T0, on = 150.0, 0.8 * 58.58; env = lambda t: 0.0 if t <= T0 or t >= T0 + on else 0.5 * (1 - math.cos(math.pi * min(t - T0, T0 + on - t, 4.0) / 4.0)); n1 = int(math.floor((T0 + read) / self.dt)); n0 = int((T0 - before) / self.dt); res = []
        for ph in (None, 0.0, 90.0):
            inp = None if ph is None else (lambda t, c=math.radians(ph): a * math.sin(W0 * t + c)); s, um, hm, _ = self.go(self.rest(), n0, n1 - self.per - n0, env, inp); q0 = (s[0].sum(1) * self.dx + self.X * s[3].sum(1)) / (self.hs.sum() * self.dx) - 1; s, um2, hm2, y = self.go(s, n1 - self.per, self.per, env, inp, True); res.append((self.phasors(np.array(y) * self.out, n1 - self.per)[0], np.fmax(um, um2), np.fmin(hm, hm2), q0, s[3].mean(1)))
        out = []
        for i, sc in enumerate(self.S[:, 0]):
            d = [(res[k][0][i] - res[0][0][i]) / a for k in (1, 2)]; g = np.linalg.svd(np.array([[d[0].real, d[1].real], [d[0].imag, d[1].imag]]), compute_uv=False); out.append(dict(scale=float(sc), gain_largest=float(g[0]), gain_smallest=float(g[1]), response=[[x.real, x.imag] for x in d], umax=float(max(r[1][i] for r in res)), density_min=float(min(r[2][i] for r in res)), charge_error=float(res[0][3][i]), mean_wire_potential_at_the_read=float(res[0][4][i])))
        return out

    def rates2(self, settle=50, follow=40):
        env = lambda t: 1.0 if t >= 6.0 else 0.5 * (1 - math.cos(math.pi * t / 6.0)); s, *_ = self.go(self.rest(), 0, settle * self.per, env); s = [x + 0j for x in s]; s[0] = s[0] + 1j * EPS * self.hs * np.sin(math.pi / 2 * self.x / self.L); s, um, hm, y = self.go(s, settle * self.per, follow * self.per, env, None, True); Z = self.phasors(np.array(y).imag / EPS, settle * self.per); k = np.arange(follow); a = follow // 2
        return dict(rate_per_ps=[float(np.polyfit(k[a:], np.log(np.abs(Z[a:, i])), 1)[0] / (TC * PS)) for i in range(self.B)], umax=um.tolist(), density_min=hm.tolist(), Z=[[Z[:, i].real.tolist(), Z[:, i].imag.tolist()] for i in range(self.B)])


if __name__ == "__main__":
    what = sys.argv[1]; S = (0.0, 0.9, 1.0, 1.05); out = []; F = os.path.join(HERE, "b_wire_%s.json" % what); mine = {0.0: 0.807, 0.9: 3.148, 1.0: 3.478, 1.05: 3.209}
    if what == "slots":
        print("this lane's code, input 0.002: 0.807; 3.148/0.646; 3.478/0.559; 3.209/0.571 | lane D, first program 0.80; 2.26/0.67; 3.0/0.57; 3.08/0.54, second 0.79; 2.08/0.69; 2.83/0.60; 3.07/0.55", flush=True)
        for N, per, f, c, a in ((236, 1600, 0.004, "m", 0.002), (236, 1600, 0.004, "1", 0.002), (126, 1200, 0.004, "m", 0.002), (126, 1200, 0.004, "1", 0.002), (472, 3200, 0.002, "m", 0.002), (472, 3200, 0.002, "1", 0.002)):
            t = time.time(); p = Wire(S, N, per, f, c); r = p.slots2(a); out.append(dict(cells=N, steps_per_period=per, filter=f, constant_in_the_wall_potential="m v_F^2" if c == "m" else "v_F^2", input_a=a, factor=p.out, rows=r)); json.dump(dict(what="the loaded cell with the second program, law G", time=time.strftime("%Y-%m-%d %H:%M:%S"), runs=out), open(F, "w", encoding="utf-8"), indent=1)
            print("%d cells, %d steps, filter %g, constant %s: %s | factor %.4f | charge kept within %.0e; wires' mean potential %.4f | %.0f s" % (N, per, f, out[-1]["constant_in_the_wall_potential"], "; ".join("x %.2f %.3f/%.3f (speed %.3f, density %.2f)" % (x["scale"], x["gain_largest"], x["gain_smallest"], x["umax"], x["density_min"]) for x in r), p.out, max(abs(x["charge_error"]) for x in r), r[0]["mean_wire_potential_at_the_read"], time.time() - t), flush=True)
    else:
        print("this lane's code (matrix), law G: -0.899, -0.317, -0.279, -0.314", flush=True)
        for N, per, f in ((236, 1600, 0.004), (472, 3200, 0.002)):
            t = time.time(); r = Wire(S, N, per, f).rates2(); out.append(dict(cells=N, steps_per_period=per, filter=f, scales=S, **r)); json.dump(dict(what="growth rates of the loaded cell with the second program, law G", time=time.strftime("%Y-%m-%d %H:%M:%S"), runs=out), open(F, "w", encoding="utf-8"), indent=1); print("%d cells: %s (speeds %s) | %.0f s" % (N, " ".join("%+.4f" % x for x in r["rate_per_ps"]), " ".join("%.3f" % x for x in r["umax"]), time.time() - t), flush=True)
