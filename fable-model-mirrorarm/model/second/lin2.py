# -*- coding: utf-8 -*-
"""Linear thermal noise of the read, from this code's own time step.

One step at rest is linearised with the step itself (central differences, 1e-6):  U' = A U + sum over the random sources B_j xi_j,  U = (h, q, P).  With z = exp(i w dt) and an
output y = c U the one-sided spectral density is  S(f) = 2 dt sum_j s_j^2 |c (z - A)^-1 B_j|^2,  s_j the standard deviation of the random increment of source j per step (white:
one number per step).  Part VI's read over one carrier period then has the mean square per quadrature
      <|Z|^2>/2 = integral of S(f) w(f/f0) df,   w(x) = sinc^2(x - 1) + sinc^2(x + 1)
(derived: Z = (2i/T0) integral of y exp(-i w0 t) dt over T0; a tone of amplitude 1 at x f0 with random phase gives |Z|^2/2 = w(x)/2 and has S = delta/2).
Integral to X f0 by Gauss pieces, beyond that S(X f0) / (pi^2 X) (mean of w there).

OUTPUTS   "cell"   density of the last grid cell, Part VI's y as it stands
          "face"   density on the wall face as the scheme's momentum flux takes it, h_n + (dt/dx) q_n
          "V/K"    total momentum flux at the wall over K: V = m K (h_face - h_ref) - (m/h) P
          "wave"   V / (K + nu s), nu = nu0/(1 + s tau_ee): the density at the wall that belongs to the wave (the reference's sigma, reading pres / wave)

usage: lin2.py study     quarter cell, level 0: outputs, random stress on the wall face or not, source end while fluid flows in or out, random stress left out near x = 0
       lin2.py mirror    the mirrored arm at rest, each bit level, contacts none, c50, c220"""
import json, math, os, sys, time
import numpy as np, torch
torch.set_num_threads(2); torch.set_grad_enabled(False)
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import cell2 as M

OUTS = ("cell", "face", "V/K", "wave")


def nodes(X=40.0):
    x, w = [], []
    for a, b, m in [(0, 0.1, 6), (0.1, 0.5, 10)] + [(0.5 + 0.25 * i, 0.75 + 0.25 * i, 8) for i in range(14)] + [(4 + 1.0 * i, 5 + 1.0 * i, 8) for i in range(int(X - 4))]:
        g, v = np.polynomial.legendre.leggauss(m); x.append(a + (b - a) * (g + 1) / 2); w.append(v * (b - a) / 2)
    x, w = np.concatenate(x), np.concatenate(w); return x, w, np.sinc(x - 1) ** 2 + np.sinc(x + 1) ** 2


class LinStep:
    def __init__(self, geo, row, branch=None, wall=False, cut=0, m=1751, eps=1e-6):
        """row: a row with W (cell width) and constant levels, no fast voltage.  wall: also random stress on the faces that are closed ends (twice the variance: half a grid cell);
        cut: no random stress on the faces 1 ... cut next to a source end"""
        self.geo = geo; n = geo.n; self.n = n; q4 = not geo.mirror; N = 3 * n + 1; self.N = N; f8 = torch.float64
        e0 = M.Cell2(geo, [row], m=m); c = e0.c; self.dt = e0.dt; Hs = c["Hs"][0].clone(); self.Hs = Hs; th = float(e0.th[0]); self.r = e0.r
        base = torch.cat([Hs, torch.zeros(N - n, dtype=f8)])
        ns = dict(f=n, s=n - 1, c=(n if e0.shunt else 0), v=1 if q4 and float(e0.Z[0]) > 0 else 0); nin = sum(ns.values())
        R = N + nin; e = M.Cell2(geo, [row], m=m, branch=branch)                    # rows: +eps and -eps on every state and on every source
        U = base.repeat(2 * R, 1); i = torch.arange(N); U[i, i] += eps; U[R + i, i] -= eps
        self._widen(e, 2 * R); e.h.copy_(U[:, :n]); e.q.copy_(U[:, n:2 * n]); e.Pf.copy_(U[:, 2 * n:]); e._ghosts()
        e.nf, e.ns, e.v = torch.zeros(2 * R, n, dtype=f8), torch.zeros(2 * R, n - 1, dtype=f8), torch.zeros(2 * R, dtype=f8)
        if e0.shunt:
            e.nh = torch.zeros(2 * R, e.i1 - e.i0, dtype=f8)
        k = N
        for s, sg in ((0, 1.0), (R, -1.0)):
            j = torch.arange(n); e.nf[s + k + j, j] = sg * eps; j = torch.arange(n - 1); e.ns[s + k + n + j, j] = sg * eps
            if ns["c"]:
                j = torch.arange(e.i1 - e.i0); e.nh[s + k + 2 * n - 1 + e.i0 + j, j] = sg * eps
            if ns["v"]:
                e.v[s + k + nin - 1] = sg * eps
        e.step(0.0, 0.0, True)
        V = torch.cat([e.h, e.q, e.Pf], 1); D = ((V[:R] - V[R:]) / (2 * eps)).T.numpy()
        if q4:                                                                      # the stress at x = 0 itself is worked out anew in every step
            D[2 * n, :] = 0.0
        self.A, self.B = D[:, :N], D[:, N:]
        dt, dx = self.dt, geo.dx; g = 2 * th * dt / dx; hh, m_ = c["hh"][0].numpy(), c["m"][0].numpy()
        s2s = g * M.NU0_353 / M.TEE_353 ** 2 * np.sqrt(hh[1:n]); s2s[:cut] = 0.0
        s2 = np.concatenate([g * Hs.numpy() / (m_ * M.TAU), s2s] + ([g * e0.G[0].numpy()] if ns["c"] else []) + ([[2 * th * float(e0.Z[0]) / dt]] if ns["v"] else []))
        self.kind = np.concatenate([np.full(v, i) for i, v in enumerate(ns.values())]).astype(int)      # 0 force, 1 stress, 2 shunt, 3 series contact
        if wall:
            for f in ([n] if q4 else [0, n]):
                b = np.zeros((N, 1)); b[2 * n + f] = 1.0; self.B = np.concatenate([self.B, b], 1); s2 = np.append(s2, 2 * g * M.NU0_353 / M.TEE_353 ** 2 * math.sqrt(hh[f])); self.kind = np.append(self.kind, 4)
        self.s2, self.K, self.m = s2, c["K"][0].numpy(), m_

    @staticmethod
    def _widen(e, B):
        """the engine of one row for B copies of it"""
        for k in ("Hx", "Qx", "Ux", "Fh", "Fq", "Pf", "Hsum"):
            setattr(e, k, getattr(e, k)[:1].repeat(B, 1))
        n = e.n; e.h, e.q, e.B = e.Hx[:, 1:n + 1], e.Qx[:, 1:n + 1], B
        for k in ("zero", "v", "um", "uf", "low", "shq"):
            setattr(e, k, getattr(e, k)[:1].repeat(B))

    def end(self, right):
        """rows for one end: density of the cell, density on the face, V/K; and K there"""
        n = self.n; i = n - 1 if right else 0; sg = 1.0 if right else -1.0; c = np.zeros((3, self.N)); c[0, i] = 1.0; c[1, i] = 1.0; c[1, n + i] = sg * self.r
        c[2] = c[1]; c[2, 2 * n + (n if right else 0)] = -1.0 / (self.K[i] * float(self.Hs[i])); return c, self.K[i]

    def noise(self, X=40.0):
        """mean square per quadrature of the read phasor, [output][part][source]; parts: right end; and for a mirrored arm left end, odd part, even part"""
        parts = [self.end(True)] + ([self.end(False)] if self.geo.mirror else []); cs = np.concatenate([p[0] for p in parts]); K = [p[1] for p in parts]
        x, w, wr = nodes(X); lam, V = np.linalg.eig(self.A.T); cv = np.linalg.solve(V, cs.T.astype(complex)); BV = V.T @ self.B                 # c (z-A)^-1 B = sum_k cv_k V_k B / (z - lam_k)
        np_ = 4 if self.geo.mirror else 1; acc = np.zeros((4, np_, 5)); last = None
        for xi, wi, ri in zip(np.append(x, X), np.append(w, 0.0), np.append(wr, 0.0)):
            s = 1j * M.W0 * xi; z = np.exp(s * self.dt); H = ((cv / (z - lam)[:, None]).T) @ BV; H = H.reshape(len(parts), 3, -1)                 # [end][cell, face, V/K][source]
            f = np.array([k / (k + M.NU0_353 * s / (1 + s * M.TEE_353)) for k in K])[:, None]; H = np.concatenate([H, (H[:, 2] * f)[:, None]], 1).transpose(1, 0, 2)
            if self.geo.mirror:
                H = np.concatenate([H, 0.5 * (H[:, :1] - H[:, 1:2]), 0.5 * (H[:, :1] + H[:, 1:2])], 1)
            S = 2 * self.dt * np.abs(H) ** 2 * self.s2; S = np.stack([S[..., self.kind == k].sum(-1) for k in range(5)], -1); acc += wi * ri * S * M.F0; last = S
        acc += last * M.F0 / (math.pi ** 2 * X); self.slowest = float(np.log(np.abs(lam).max()) / self.dt)
        return acc


REF = {0.0: 0.008232, 57.2: 0.006870, 150.0: 0.005795}


def study():
    out = []; t0 = time.time(); g = M.quarter(240)
    print("quarter cell, 240 cells, level 0, W = 1 um; rms per quadrature over the reference's value (0.008232, 0.006870, 0.005795); linear, this code's own step")
    print("  R      fluid at x = 0   random stress left out on        | cell    face    V/K     wave   | wave: shares of friction, viscosity, contact, wall face")
    for R in (0.0, 57.2, 150.0):
        for branch, wall, cut in [("in", True, 0), ("in", False, 0), ("out", False, 0)] + [("out", False, c) for c in (5, 10, 20, 33)] + [("in", False, c) for c in (10, 20, 33)]:
            a = LinStep(g, M.row(dict(Ss=[0.0]), R=R, W=1.0, seed=1), branch, wall, cut); v = a.noise()[:, 0]; s = np.sqrt(v.sum(1)); sh = v[3] / v[3].sum()
            out.append(dict(R=R, fluid=branch, wall_face=wall, faces_left_out_at_source=cut, rms=dict(zip(OUTS, s.tolist())), shares_wave=sh.tolist(), slowest=a.slowest))
            print("  %5.1f  %-4s             %-32s | %.4f  %.4f  %.4f  %.4f | %.3f %.3f %.3f %.3f   (%.0f s)" % (R, branch, ("nothing" if wall else "wall x = L" + (", first %d faces" % cut if cut else "")), *(s / REF[R]), sh[0], sh[1], sh[3], sh[4], time.time() - t0), flush=True)
    M.save(os.path.join(HERE, "lin2_study.json"), out)


def pressure():
    """the same for the contact test's pressure form of the source end (it differs while fluid flows out only)"""
    out = []; g = M.quarter(240); print("  pressure form, fluid flowing out: R, first faces without random stress | cell, face, V/K, wave over the reference | shares")
    for R in (0.0, 57.2, 150.0):
        for cut in (0, 10):
            a = LinStep(g, M.row(dict(Ss=[0.0]), R=R, W=1.0, seed=1, end="pressure"), "out", False, cut); v = a.noise()[:, 0]; s = np.sqrt(v.sum(1)); sh = v[3] / v[3].sum()
            out.append(dict(R=R, fluid="out", end="pressure", faces_left_out_at_source=cut, rms=dict(zip(OUTS, s.tolist())), shares_wave=sh.tolist()))
            print("  %5.1f  %2d | %.4f  %.4f  %.4f  %.4f | %.3f %.3f %.3f %.3f" % (R, cut, *(s / REF[R]), sh[0], sh[1], sh[3], sh[4]), flush=True)
    M.save(os.path.join(HERE, "lin2_pressure.json"), out)


def mirrored(cells=480, name="lin2_mirror.json"):
    out = []; t0 = time.time(); g = M.mirror(cells); mm = 1751 if cells == 480 else int(math.ceil(1751 * cells / 480))
    print("mirrored arm at rest, %d cells, W = 1 um, no random stress on the two wall faces: rms per quadrature; linear, this code's own step" % cells)
    print("  contact level | odd part [y(+L) - y(-L)]/2: cell, face, V/K, wave | wave: even part, right end, left end | odd wave, shares of friction, viscosity, shunt")
    for cname, gc, lc in (("none", 0.0, 0.0), ("c50", 0.1650, 50.0), ("c220", 0.7258, 220.0)):
        for lev in (0.0, -0.20, 0.40):
            a = LinStep(g, M.row(dict(Si=[lev]), gc=gc, lc=lc, W=1.0, seed=1), m=mm); v = a.noise(); s = np.sqrt(v.sum(2)); sh = v[3, 2] / v[3, 2].sum()
            out.append(dict(contact=cname, level=lev, cells=cells, W_um=1.0, odd=dict(zip(OUTS, s[:, 2].tolist())), even_wave=float(s[3, 3]), right_wave=float(s[3, 0]), left_wave=float(s[3, 1]), shares_odd_wave=dict(friction=float(sh[0]), viscosity=float(sh[1]), shunt=float(sh[2])), slowest=a.slowest))
            print("  %-5s  %+.2f  | %.6f %.6f %.6f %.6f | %.6f %.6f %.6f | %.3f %.3f %.3f   (%.0f s)" % (cname, lev, *s[:, 2], s[3, 3], s[3, 0], s[3, 1], *sh[:3], time.time() - t0), flush=True)
    M.save(os.path.join(HERE, name), out)


if __name__ == "__main__":
    study() if sys.argv[1] == "study" else pressure() if sys.argv[1] == "pressure" else mirrored(*((int(sys.argv[2]), "lin2_mirror_%s.json" % sys.argv[2]) if len(sys.argv) > 2 else ()))
