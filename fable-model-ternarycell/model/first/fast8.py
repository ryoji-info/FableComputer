# -*- coding: utf-8 -*-
"""The step of sim8.py (MacCormack, law G, mirrored arm with side contact and strip read, no drift), written for speed on one thread of the processor with numpy and scipy's BLAS.  Written 27 December 2026.
Same scheme, same order of the two stages, same time step, same grid, same strengths and smoothing of the noise as sim8.py (sim4.py of Part VII); only the arithmetic is arranged anew, so the two agree to rounding (tests8.py).
Layout: every field is one block [node][row] with one ghost node beyond each end; every operation is one call of a library on a block that lies in one piece.

Scaled fields, with b = v_F:   p' = w/(sqrt(2) b),   r = sqrt(h) G,   u' = p'/r = u/(sqrt(2) b),   a = B/b^2 (B: Part VII, plan 2, 1.1),   P' = P/kp,  kp = dt nu0 sqrt(2) b/(tau_ee dx)
  y = p'^2,  r^2 = y + sqrt(y^2 + h^2);      a = r + Eh h + c0,   Eh = E_s/b^2,   c0 = - m - Eh h_s - V/b^2
  h* = h - k1 D(h u') - s,             k1 = dt sqrt(2) b/dx,   s = gS a,  gS = dt G_c b^2      (only where the contact is)
  p'* = (cF + min(s, 0)/h) p' - ka D a + mk D P'/h,     ka = dt b/(sqrt(2) dx),  mk = m kp dt/(dx sqrt(2) b),  cF = 1 - dt (1/tau + Gamma)
  P'* = cP P' + h D u',                cP = 1 - dt/tau_ee
  second stage: half of (old + the same expression made of the starred fields).
Noise ("source"): "numpy": every row has its own numpy.random.Generator(numpy.random.SFC64(seed)); its numbers are standard_normal in the order [interval of 8 steps][force, stress, contact][place], places = nodes + 2 NX, from step 0 on.
                  "philox": the random numbers of Part VII's programs (cell8.draw), number for number; slow, for the tests.
run(job, source, start) returns S, Sr, Sl, SE [row][read end 38.864, 42.864, 46.864][slot], umax, hmin [row], dead, dead_t (end of the chunk in which the row was lost), seconds.
A row without noise stays at rest until its first burst, so jobs without noise start just before Tset (start = "burst")."""
import math
import time

import numpy as np
from scipy.linalg.blas import daxpy, dscal

import cell8 as M
from cell8 import NU0, TEE, VF, VF2

R2 = math.sqrt(2.0); GENERATOR = "numpy.random.Generator(numpy.random.SFC64(seed)).standard_normal"


class Noise:
    """smoothed unit numbers of all rows, ni intervals of 8 steps at a time: next() -> [interval][force, stress, contact][node][row] (the same block every time)"""

    def __init__(self, job, source, ni):
        g = job.cell; self.job, self.source, self.ni, self.block = job, source, ni, 0; NN, NX, B = g.NN, job.NX, job.B; k = np.concatenate([job.gw[:0:-1], job.gw]); nb = max(1, round(NN / 43)); e = np.linspace(0, NN, nb + 1).astype(int); self.places = NN + 2 * NX
        self.raw = np.zeros((B, ni, 3, self.places)); self.out = np.zeros((ni, 3, NN, B)); self.on = [int(b) for b in np.nonzero(job.scale > 0)[0]]; flat = self.raw.reshape(B * ni * 3, self.places); self.bands = []
        for a, b in zip(e[:-1], e[1:]):                               # the band matrix of the smoothing in pieces: nodes a ... b - 1 from the places a ... b - 1 + 2 NX
            W = np.zeros((b - a + 2 * NX, b - a)); s = np.zeros((B * ni * 3, b - a))
            for j in range(b - a):
                W[j:j + 2 * NX + 1, j] = k
            self.bands.append((flat[:, a:b + 2 * NX], W, s, self.out[:, :, a:b, :], s.reshape(B, ni, 3, b - a).transpose(1, 2, 3, 0)))
        assert source in ("numpy", "philox"); self.gen = [np.random.Generator(np.random.SFC64(int(job.seed[b]))) for b in self.on] if source == "numpy" else None

    def next(self):
        if self.source == "numpy":
            for g, b in zip(self.gen, self.on):
                g.standard_normal(out=self.raw[b])
        else:
            for i in range(self.ni):
                self.raw[self.on, i] = M.draw(self.job.seed[self.on], self.block + i, self.places)[:, :, :3].transpose(0, 2, 1)
        for z, W, s, o, st in self.bands:
            np.matmul(z, W, out=s); np.copyto(o, st)
        self.block += self.ni
        return self.out


# ------------------------------------------------------------------ the program text of a pair of steps
def _begin(p, h, D, P, y_to):
    """from h, p, P: y, t, x (scratch), a, u, q; then x = D q, s, the friction with the carry of the contact, t = D a, y = mk D P/h"""
    df = (lambda f, to: "sub(%s_u, %s, %s)" % (f, f, to)) if D else (lambda f, to: "sub(%s, %s_d, %s)" % (f, f, to))
    return ["sq(%s, y)" % p, "sq(y, t)", "sq(%s, x)" % h, "axpy(x, t, N, 1.0)", "sqrt(t, t)", "axpy(y, t, N, 1.0)", "sqrt(t, a)", "div(%s, a, u)" % p], [
        "mul(%s, u, q)" % h, "mul(Eh, %s, x)" % h, "axpy(x, a, N, 1.0)", "axpy(c0, a, N, 1.0)"] + (["neg(q_b, q_gr)", "neg(u_b, u_gr)"] if D else ["neg(q_1, q_gl)", "neg(u_1, u_gl)"]) + [df("q", "x"), df("a", "t"), df(P, "y"), "mul(y, mk, y)", "div(y, %s, y)" % h], df


def _step(i, o, plus, noise, rec, track):
    """one time step.  h is changed in place; i, o: names of the fields (p, P) at the start and of the pair that holds first the starred fields, then the new ones; plus: the first stage takes D+"""
    (p, P), (ps, Ps) = i, o; L = ["if want[n]:", "    dot(swR, h_R, out=yR[nr]); dot(sw, h_L, out=yL[nr]); nr += 1"] if rec else []
    # first stage
    a, b, df = _begin(p, "h", plus, P, "y")
    L += a + (["absf(u, x)", "maxi(um, x, out=um)", "mini(hm, h, out=hm)"] if track else []) + b
    L += ["mul(gS, a_w, s)", "mini(s, zero, out=m)", "div(m, h_w, m)", "add(cF_w, m, cG_w)"]
    L += ["mul(%s, cG, %s)" % (p, ps), "axpy(y, %s, N, 1.0)" % ps, "axpy(t, %s, N, mka)" % ps] + (["axpy(Fp, %s, N, 1.0)" % ps] if noise else []) + ["%s_0.fill(0.0)" % ps, "%s_N.fill(0.0)" % ps]
    L += [df("u", Ps), "mul(%s, h, %s)" % (Ps, Ps), "axpy(%s, %s, N, cP)" % (P, Ps)] + (["axpy(FP, %s, N, 1.0)" % Ps] if noise else [])
    L += (["mul(q_1, k1, b1)", "sub(h_0, b1, b2)", "copyto(b3, h_N)"] if plus else ["mul(q_b, k1, b1)", "add(h_N, b1, b2)", "copyto(b3, h_0)"])          # b2: the end node that takes the flux of the first stage; b3: old value at the other end
    L += ["copyto(hS, h)", "axpy(x, hS, N, mk1)", "axpy(s, hS_w, Nw, -1.0)", "axpy(x, h, N, mk1h)", "axpy(s, h_w, Nw, -0.5)"] + (["axpy(FI, hS_w, Nw, 1.0)", "axpy(FI, h_w, Nw, 1.0)"] if noise else [])
    # the rest state and the burst at the next time level
    L += ["n += 1", "c = code[n]", "if c:", "    if c & 4: moving(n)", "    if c & 8: factor(n)", "    if c & 1: axpy(RV, c0, N, dT[n])"]
    # second stage (s, m and the friction are taken by half)
    a, b, df = _begin(ps, "hS", not plus, Ps, "y")
    L += a + b + ["mul(gSh, a_w, s)", "mini(s, zero, out=m)", "div(m, hS_w, m)", "add(cFh_w, m, cGh_w)"]
    L += ["mul(%s, cGh, %s)" % (ps, ps), "axpy(y, %s, N, 0.5)" % ps, "axpy(t, %s, N, mkah)" % ps, "axpy(%s, %s, N, 0.5)" % (p, ps)] + (["axpy(Fp, %s, N, 0.5)" % ps] if noise else []) + ["%s_0.fill(0.0)" % ps, "%s_N.fill(0.0)" % ps]
    L += [df("u", "y"), "mul(y, hS, y)", "scal(cPh, %s, N)" % Ps, "axpy(y, %s, N, 0.5)" % Ps, "axpy(%s, %s, N, 0.5)" % (P, Ps)] + (["axpy(FP, %s, N, 0.5)" % Ps] if noise else [])
    L += ["axpy(x, h, N, mk1h)", "axpy(s, h_w, Nw, -1.0)"] + (["copyto(h_0, b2)", "mul(q_b, k1, b1)", "add(b3, b1, h_N)"] if plus else ["copyto(h_N, b2)", "mul(q_1, k1, b1)", "sub(b3, b1, h_0)"])
    return L


FIELDS = ("h", "hS", "p0", "p1", "P0", "P1", "u", "q", "a"); NAMES = set(FIELDS) | {f + e for f in ("q", "u", "a", "P0", "P1") for e in ("_u", "_d")} | {f + e for f in ("q", "u") for e in ("_1", "_b", "_gl", "_gr")} | {f + e for f in ("p0", "p1", "h") for e in ("_0", "_N")} | {"h_w", "hS_w", "a_w", "h_R", "h_L"}
FULL = ("x", "y", "t", "Eh", "c0", "c00", "RV", "mk", "cF", "cFh", "cG", "cGh", "um", "hm", "N1", "N2", "Fp", "FP"); WIN = ("gS", "gSh", "s", "m", "N3", "FI"); SMALL = ("b1", "b2", "b3", "sw", "swR", "N", "Nw", "k1", "mk1", "mk1h", "mka", "mkah", "cP", "cPh", "zero")
FUNCS = dict(sq=np.square, mul=np.multiply, add=np.add, sub=np.subtract, div=np.divide, sqrt=np.sqrt, neg=np.negative, absf=np.abs, maxi=np.maximum, mini=np.minimum, dot=np.dot, copyto=np.copyto, axpy=daxpy, scal=dscal)
NAMES |= set(FULL) | set(WIN) | set(SMALL) | set(FUNCS) | {"cF_w", "cG_w", "cFh_w", "cGh_w"}; _CODE = {}


def program(noise, every):
    """def pairs(npairs, ...): npairs times two steps (even, odd); n counts the time levels of the chunk; Z is made anew every NI intervals; every: speed and density are looked at in every step, else in every second one"""
    A, B = ("p0", "P0"), ("p1", "P1")
    draw = ["if not (n & 7):", "    if iv == NI: Z = more(); iv = 0", "    z = Z[iv]; iv += 1; sqrt(h, t); mul(z[0], N1, Fp); div(Fp, t, Fp); mul(z[1], N2, FP); mul(FP, t, FP); mul(z[2], N3, FI)"] if noise else []
    head = "def pairs(npairs, V, want, code, dT, more, NI, yR, yL, moving, factor):\n    " + "; ".join("%s = V['%s']" % (k, k) for k in sorted(NAMES)) + "\n    n = 0; nr = 0; iv = NI; Z = None\n    for _ in range(npairs):\n"
    return head + "".join("        " + s + "\n" for s in draw + _step(A, B, True, noise, True, True) + _step(B, A, False, noise, False, every)) + "    return nr\n"


def compiled(*what):
    if what not in _CODE:
        d = {}; exec(compile(program(*what), "<pairs>", "exec"), d); _CODE[what] = d["pairs"]
    return _CODE[what]


def al(n):
    """n zeros that begin at a multiple of 64 bytes"""
    a = np.zeros(n + 8); o = (-(a.ctypes.data // 8)) % 8
    return a[o:o + n]


class Fast:
    NI = 10                                                           # intervals of 8 steps for which random numbers are made at once

    def __init__(self, job, source="numpy", every=False):
        g = job.cell; self.job, self.g, self.every = job, g, every; assert job.law == "G" and g.mirror and job.carry and job.wall == "flux" and not job.J.any() and job.env == "slots" and g.strip > 0 and job.formV.all() and not job.harm and job.dec % 2 == 0 and (job.hold == 8 or not job.has_noise) and (job.gc > 0).all()
        NN, B = g.NN, job.B; dt, dx = job.dt, g.dx; V = self.V = dict(FUNCS); lam = dt / dx; kp = self.kp = dt * NU0 * R2 * VF / (TEE * dx); k1, ka, cP = lam * R2 * VF, lam * VF / R2, 1 - dt / TEE
        V.update(k1=np.array(k1), mk1=-k1, mk1h=-0.5 * k1, mka=-ka, mkah=-0.5 * ka, cP=cP, cPh=0.5 * cP, zero=np.array(0.0), N=NN * B)
        for f in FIELDS:
            e = al((NN + 2) * B); node = lambda k: e[k * B:(k + 1) * B]; V[f] = e[B:-B]
            for s, v in (("_u", e[2 * B:]), ("_d", e[:-2 * B]), ("_gl", node(0)), ("_0", node(1)), ("_1", node(2)), ("_b", node(NN - 1)), ("_N", node(NN)), ("_gr", node(NN + 1))):
                if f + s in NAMES:
                    V[f + s] = v
        w = np.nonzero((job.Gc != 0).any(0))[0]; w0, w1 = self.w0, self.w1 = int(w[0]), int(w[-1]) + 1; assert w0 > 0 and w1 < NN; W = slice(w0 * B, w1 * B); V["Nw"] = (w1 - w0) * B
        for k in FULL:
            V[k] = al(NN * B)
        for k in WIN:
            V[k] = al((w1 - w0) * B)
        for k in ("h", "hS", "a", "cF", "cG", "cFh", "cGh"):
            V[k + "_w"] = V[k][W]
        for k in ("b1", "b2", "b3"):
            V[k] = np.zeros(B)
        nw = len(g.sw); V["sw"], V["swR"] = np.ascontiguousarray(g.sw), np.ascontiguousarray(g.sw[::-1]); V["h_L"], V["h_R"] = V["h"][:nw * B].reshape(nw, B), V["h"][(NN - nw) * B:].reshape(nw, B)          # weights of the mean over the strip, counted from the end
        V["hm"][:] = 9.0; self.RV0 = (job.RV[:, 0] / VF2).T; self.kf = (job.kappa * VF2 / 2)[:, None] * job.Gc; self.itau = (1 / job.tau)[:, None]
        V["gS"][:] = (dt * job.Gc * VF2).T[w0:w1].ravel(); V["gSh"][:] = 0.5 * V["gS"]; V["N3"][:] = (dt * job.aI).T[w0:w1].ravel(); self.noise = Noise(job, source, self.NI) if job.has_noise else None; self.dead_t = np.full(B, np.nan)
        self.moves = (job.LV[:, 1:] != job.LV[:, :-1]).any((0, 2)) if job.nslots > 1 else np.zeros(1, bool)          # does any row change its levels between slot k and k + 1
        self.gf = self.pieces = None

    def rest(self, n):
        """arrays of the rest state at the time level n (levels on their way included); the burst is off whenever the levels move, so c0 = c00"""
        j, g, V = self.job, self.g, self.V; k, w = j.switch(np.array([n * j.dt - j.Tset])); a = j.LV[:, k[0]]; hs = 1.0 + (a + w[0] * (j.LV[:, min(k[0] + 1, j.nslots - 1)] - a)) @ j.WL
        m = np.sqrt(hs); K = g.K(hs); Es = m * K - VF2 / (2 * m); Eh = Es / VF2; loss = self.itau + self.kf / m; dt = j.dt; put = lambda k, v: np.copyto(V[k].reshape(g.NN, j.B), v.T)
        put("Eh", Eh); put("c00", -m - Eh * hs); put("mk", m * (self.kp * dt / (g.dx * R2 * VF))); put("cF", 1 - dt * loss); np.multiply(V["cF"], 0.5, V["cFh"]); np.copyto(V["cG"], V["cF"]); np.copyto(V["cGh"], V["cFh"]); np.copyto(V["c0"], V["c00"])
        if j.has_noise:
            put("N1", dt / (R2 * VF) * j.aF * np.sqrt(loss * m)); put("N2", dt / self.kp * j.aP / np.sqrt(m))
        nw = len(g.sw); self.sR, self.sL = hs[:, ::-1][:, :nw] @ g.sw, hs[:, :nw] @ g.sw

    def factor(self, k):
        """clock factors of slot k (called at the first time level of a slot, where the window is closed)"""
        gf = self.job.GF[:, k]
        if self.gf is None or not np.array_equal(gf, self.gf):
            self.gf = gf.copy(); np.multiply(self.RV0, gf, self.V["RV"].reshape(self.g.NN, self.job.B))

    def more(self):
        z = self.noise.next()
        if self.pieces is None:
            self.pieces = [(a[0].reshape(-1), a[1].reshape(-1), a[2, self.w0:self.w1].reshape(-1)) for a in z]
        return self.pieces

    def go(self, n0=0, chunk=800):
        j, V = self.job, self.V; assert chunk % (8 * self.NI) == 0 and n0 % 16 == 0 and chunk % j.dec == 0 and n0 % j.dec == 0; nsteps = j.nsteps; pairs = compiled(j.has_noise, self.every); T = M.TC; B = j.B; ends = np.asarray(j.reads, float); ends = ends[:3 * j.nslots] if j.slot_shape else ends          # the three read ends that are stored
        R = M.Reader(ends, shape=(B, 2)); V["h"].reshape(self.g.NN, B)[:] = j.start(n0)[:, 0].T; self.rest(n0); self.factor(int(j.slot_of(n0, 1)[0])); done = n0; t0 = time.time()
        with np.errstate(all="ignore"):
            while done < nsteps:
                nt = min(chunk, nsteps - done); nt += nt % 2; tab, k, w = j.tables(done, nt + 1); T0 = tab[:, 0]; sl = j.slot_of(done, nt + 1); code = np.zeros(nt + 1, int); mv = np.zeros(nt + 1, bool)
                np.copyto(V["c0"], V["c00"]); daxpy(V["RV"], V["c0"], V["N"], -float(T0[0]))                       # the burst anew at every chunk, so that rounding does not add up
                code[1:] |= (T0[1:] != T0[:-1]) * 1; code[1:] |= (sl[1:] != sl[:-1]) * 8; mv[1:] = self.moves[np.minimum(k[1:], len(self.moves) - 1)] & ((w[1:] != w[:-1]) | (k[1:] != k[:-1])); code[mv] |= 4; assert not T0[mv].any() and not T0[np.nonzero(code & 8)[0] - 1].any()          # the burst is off when the levels move and just before every new slot
                tt = (done + np.arange(nt + 1)) * j.dt; i = np.arange(0, nt, j.dec); hit = ((tt[i, None] >= ends - T - 1e-6) & (tt[i, None] < ends + 1e-6)).any(1); want = np.zeros(nt + 1, bool); want[i[hit]] = True          # records every dec steps (dec is even) inside a read period
                idx = np.nonzero(want)[0]; nrec = len(idx); yR, yL = np.zeros((nrec, B)), np.zeros((nrec, B)); hR, hL = self.sR.copy(), self.sL.copy(); assert not nrec or not mv[:idx[-1] + 1].any(), "the levels must not move before or in a read period of this chunk"
                base = done; pairs(nt // 2, V, want.tolist(), code.tolist(), np.concatenate([[0.0], T0[:-1] - T0[1:]]).tolist(), self.more, self.NI, yR, yL, lambda n: self.rest(base + n), lambda n: self.factor(int(sl[n])))
                if nrec:
                    R.add(tt[idx], np.stack([yR - hR, yL - hL], -1))
                done += nt; bad = (~(V["hm"].reshape(-1, B).min(0) > 1e-6) | ~np.isfinite(V["um"].reshape(-1, B).max(0)) | ~np.isfinite(V["h"].reshape(-1, B)).all(0)) & np.isnan(self.dead_t); self.dead_t[bad] = done * j.dt
        self.seconds = time.time() - t0; self.n = done; A = R.Z(); A = np.moveaxis(A.reshape(3, j.nslots, B, 2) if j.slot_shape else A[:, None], 2, 0); r, l = A[..., 0], A[..., 1]
        out = dict(Sr=r, Sl=l, S=(r - l) / 2, SE=(r + l) / 2)
        if not j.slot_shape:
            out = {k: v[:, :, 0] for k, v in out.items()}
        return dict(out, umax=R2 * VF * V["um"].reshape(-1, B).max(0), hmin=V["hm"].reshape(-1, B).min(0), dead=~np.isnan(self.dead_t), dead_t=self.dead_t.copy(), seconds=self.seconds, sim=self)

    def state(self):
        """(row, 3, node): h, w, P in the units of sim8.py"""
        V = self.V; f = lambda k, c: V[k].reshape(-1, self.job.B).T * c; return np.stack([f("h", 1.0), f("p0", R2 * VF), f("P0", self.kp)], 1)


def run(job, source="numpy", start=None, chunk=None, every=False):
    """every: largest speed and lowest density from every step (else from every second one).  start: "zero" (time 0) or "burst" (just before slot 0); None: "zero" with noise, "burst" without"""
    start = start or ("zero" if job.has_noise else "burst"); assert start in ("zero", "burst")
    k = job.npp // 400; b = 16 * k; return Fast(job, source, every).go(0 if start == "zero" else int(job.Tset / job.dt) // b * b - b, chunk or 800 * k)


if __name__ == "__main__":
    print(program(True, True))
