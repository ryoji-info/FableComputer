# -*- coding: utf-8 -*-
"""Package C core (segment gates below the graphene). A copy of dual-top-gate\\study\\xg\\xg_core.py (read in full,
11 Dec 2026) with these changes, nothing else:
  (1) the momentum lifetime tau is a per-item parameter (steps, map_eig, map_lin, continuum shooting, Engine);
  (2) an optional time-step rule 'loc' (released Courant number measured against the fastest local wave), used only
      to show that a uniformly scaled cell is the record's cell in other units; default 'rel' = xg's rule;
  (3) Engine: per-item carrier of the reference drive (f_ref), a running maximum of max_x |u - J/h_ref| (cav), and
      an optional source resistance (C4): the clamp holds h = h_ref0 + sig - rho (q_ghost - J), q_ghost = q[0];
  (4) the continuum shooting runs on torch (GPU or CPU, complex128) so that many (cell, J, tau) items go in one batch;
  (5) layouts of this study (as moved, S uncut, no S; clamp placements; the two clamp readings) in `layout()`.
Model (released-model tier, ideal clamps): dt h + dx q = 0,
  dt q + dx(q^2/h) + h dx[K (h - h_ref)] = -(q - h J / h_ref)/tau
Discrete source (well balanced, exact at rest for any K, h_ref):
  S_i = [Kbar Hbar (Hr+ - Hr-) + (K+ - K-) * mean_pm(H Hr - H^2/2)] / (2 dx).
Units: length 576.62 nm, velocity s0 = 2.3312e6 m/s, time 0.24735 ps. Estimates of this study, not record values.
"""
import math
import numpy as np
import torch

L_NM = 576.62
F0 = 0.247350
TAU = 3.4359                          # 0.85 ps (M4 at 353 K) in model time units
UT_PS = 576.62e-9 / 2.3312e6 * 1e12   # 0.24735 ps
A1 = 0.0197
J_ROW = 0.118260
UCEIL = 0.429
EDGE_NM = 3.0
S0 = 2.3312e6
VF = 1.0e6


def tau_units(tau_ps):
    return tau_ps / UT_PS


# ---------------- profiles: a cell is a list of stretches (len_nm, rho, K) from source to drain ----------------
def cell(stretches, edge_nm=None, dtrule="rel", rho_src=None):
    st = [(float(l), float(r), float(k)) for (l, r, k) in stretches if l > 0]
    return dict(st=st, edge=EDGE_NM if edge_nm is None else edge_nm, dtrule=dtrule, rho_src=rho_src)


def length_units(spec):
    return sum(l for l, _, _ in spec["st"]) / L_NM


def prof_funs(spec):
    st = spec["st"]
    w = spec["edge"] / L_NM
    X = np.cumsum([l for l, _, _ in st])[:-1] / L_NM
    R = [r for _, r, _ in st]; Kk = [k for _, _, k in st]

    def mk(vals):
        def f(x):
            x = np.asarray(x, dtype=float)
            out = np.full_like(x, vals[0])
            for j, xb in enumerate(X):
                out = out + (vals[j + 1] - vals[j]) * 0.5 * (1 + np.tanh((x - xb) / w))
            return out
        return f
    return mk(R), mk(Kk)


def n_cells(spec, N):
    return max(8, int(round(N * length_units(spec))))


def grid_profile(spec, N):
    Lu = length_units(spec)
    n = n_cells(spec, N)
    dx = Lu / n
    fr, fk = prof_funs(spec)
    x = (np.arange(n) + 0.5) * dx
    return fr(x), fk(x), float(fr(np.array([0.0]))[0]), float(fk(np.array([0.0]))[0]), dx, n


def dt_of(dx, J, href, K, rule="rel"):
    """'rel': released rule 0.4 dx/(1+|J|+0.2); smaller only where the local wave speed needs it (CFL 0.8).
    'loc': the released Courant number measured against the fastest local wave: 0.4 dx/(c (1 + 0.2) + |J|/h)."""
    cmax = float(np.sqrt(np.max(K * href)))
    umax = abs(J) / float(np.min(href))
    if rule == "loc":
        return 0.4 * dx / (cmax * 1.2 + umax)
    dt0 = 0.4 * dx / (1.0 + abs(J) + 0.2)
    return min(dt0, 0.8 * dx / (cmax + umax + 0.1))


# ---------------- steps ----------------
def ghosts(h, q, href, hr0, K, K0, J, sig, rho=None):
    H0 = hr0 + sig
    if rho is not None:
        H0 = H0 - rho * (q[:, 0] - J)
    H = torch.cat([H0[:, None], h, h[:, -1:]], 1)
    Q = torch.cat([(H0 * q[:, 0] / h[:, 0])[:, None], q, J[:, None]], 1)
    Hr = torch.cat([hr0[:, None], href, href[:, -1:]], 1)
    Kg = torch.cat([K0[:, None], K, K[:, -1:]], 1)
    return H, Q, Hr, Kg


def src_wb(H, Hr, Kg, dx):
    Hp, Hm = H[:, 2:], H[:, :-2]
    Rp, Rm = Hr[:, 2:], Hr[:, :-2]
    Kp, Km = Kg[:, 2:], Kg[:, :-2]
    X = 0.5 * ((Hp * Rp - 0.5 * Hp * Hp) + (Hm * Rm - 0.5 * Hm * Hm))
    return (0.25 * (Kp + Km) * (Hp + Hm) * (Rp - Rm) + (Kp - Km) * X) / (2 * dx)


def step_LF(h, q, href, hr0, K, K0, J, sig, dx, dt, tau, rho=None):
    H, Q, Hr, Kg = ghosts(h, q, href, hr0, K, K0, J, sig, rho)
    dxc = dx[:, None]; dtc = dt[:, None]
    r = dtc / dxc
    F2 = Q * Q / H + 0.5 * Kg * H * H
    D = H - Hr
    hn = href + 0.5 * (D[:, 2:] + D[:, :-2]) - 0.5 * r * (Q[:, 2:] - Q[:, :-2])
    qn = 0.5 * (Q[:, 2:] + Q[:, :-2]) - 0.5 * r * (F2[:, 2:] - F2[:, :-2]) + dtc * src_wb(H, Hr, Kg, dxc)
    Jc = J[:, None]
    qn = qn + dtc * (-(qn - hn * Jc / href) / tau[:, None])
    return hn, qn


def step_RM(h, q, href, hr0, K, K0, J, sig, dx, dt, tau, rho=None):
    """Richtmyer two-step LW, well balanced for any K (half-step and full-step sources in the same balanced form)."""
    H, Q, Hr, Kg = ghosts(h, q, href, hr0, K, K0, J, sig, rho)
    dxc = dx[:, None]; dtc = dt[:, None]; tc = tau[:, None]
    r = dtc / dxc
    Jc = J[:, None]
    F2 = Q * Q / H + 0.5 * Kg * H * H
    Hm = 0.5 * (H[:, 1:] + H[:, :-1]); Qm = 0.5 * (Q[:, 1:] + Q[:, :-1])
    hrh = 0.5 * (Hr[:, 1:] + Hr[:, :-1]); kh = 0.5 * (Kg[:, 1:] + Kg[:, :-1])
    Hl, Hrr = H[:, :-1], H[:, 1:]; Rl, Rr = Hr[:, :-1], Hr[:, 1:]; Kl, Kr = Kg[:, :-1], Kg[:, 1:]
    Xh = 0.5 * ((Hrr * Rr - 0.5 * Hrr * Hrr) + (Hl * Rl - 0.5 * Hl * Hl))
    srch = (0.25 * (Kr + Kl) * (Hrr + Hl) * (Rr - Rl) + (Kr - Kl) * Xh) / dxc
    hs = Hm - 0.5 * r * (Q[:, 1:] - Q[:, :-1])
    qs = Qm - 0.5 * r * (F2[:, 1:] - F2[:, :-1]) + 0.5 * dtc * (srch - (Qm - Hm * Jc / hrh) / tc)
    F2s = qs * qs / hs + 0.5 * kh * hs * hs
    hn = h - r * (qs[:, 1:] - qs[:, :-1])
    a_, b_ = hs[:, :-1], hs[:, 1:]; ra, rb = hrh[:, :-1], hrh[:, 1:]; ka, kb = kh[:, :-1], kh[:, 1:]
    Xf = 0.5 * ((b_ * rb - 0.5 * b_ * b_) + (a_ * ra - 0.5 * a_ * a_))
    srcf = (0.25 * (kb + ka) * (b_ + a_) * (rb - ra) + (kb - ka) * Xf) / dxc
    qsm = 0.5 * (qs[:, 1:] + qs[:, :-1]); hsm = 0.5 * (a_ + b_)
    qn = q - r * (F2s[:, 1:] - F2s[:, :-1]) + dtc * (srcf - (qsm - hsm * Jc / href) / tc)
    return hn, qn


STEPS = {"LF": step_LF, "RM": step_RM}


# ---------------- discrete-map eigenvalues ----------------
def map_eig(spec, J, N, scheme, tau=TAU, nmax_newton=30, want_state=False, dev="cpu"):
    st = STEPS[scheme]
    href_np, K_np, hr0, K0, dx, n = grid_profile(spec, N)
    dt = dt_of(dx, J, href_np, K_np, spec.get("dtrule", "rel"))
    f64 = torch.float64
    T = lambda a: torch.tensor(np.asarray(a, float), dtype=f64, device=dev)
    href = T(href_np)[None, :]; Kt = T(K_np)[None, :]
    if spec.get("rho_src") is not None:
        hr0 = spec["rho_src"]
    hr0t = T([hr0]); K0t = T([K0]); dxt = T([dx]); dtt = T([dt]); taut = T([tau])

    def phi(Ub):
        M = Ub.shape[0]
        h = Ub[:, :n]; q = Ub[:, n:]
        hn, qn = st(h, q, href.expand(M, -1), hr0t.expand(M), Kt.expand(M, -1), K0t.expand(M),
                    torch.full((M,), J, dtype=f64, device=dev), torch.zeros(M, dtype=f64, device=dev), dxt.expand(M), dtt.expand(M),
                    taut.expand(M))
        return torch.cat([hn, qn], 1)

    U0 = torch.cat([href[0], torch.full((n,), J, dtype=f64, device=dev)])[None, :]
    eps = 1e-7
    I = torch.eye(2 * n, dtype=f64, device=dev)
    res = None
    for it in range(nmax_newton):
        G = phi(U0)[0] - U0[0]
        res = float(G.abs().max())
        if res < 1e-14:
            break
        P = torch.cat([U0 + eps * I, U0 - eps * I], 0)
        R = phi(P)
        Jm = ((R[:2 * n] - R[2 * n:]) / (2 * eps)).T
        dU = torch.linalg.lstsq((Jm - I).cpu(), -G[:, None].cpu(), driver='gelsd').solution[:, 0].to(dev)
        U0 = U0 + dU[None, :]
    P = torch.cat([U0 + eps * I, U0 - eps * I], 0)
    R = phi(P)
    Jm = ((R[:2 * n] - R[2 * n:]) / (2 * eps)).T
    if not torch.isfinite(Jm).all():
        raise ValueError(f"non-finite Newton state (res {res})")
    mu = torch.linalg.eigvals(Jm.cpu()).numpy()
    lam = np.log(mu.astype(complex)) / dt
    phys = (np.abs(lam.imag) < 30.0) & (np.abs(lam.imag) > 0.3)
    lp = lam[phys]
    srt = np.argsort(-lp.real)
    k = srt[0]
    out = dict(sigma=float(lp[k].real), omega=float(abs(lp[k].imag)), newton_res=res,
               lead=[(float(lp[j].real), float(abs(lp[j].imag))) for j in srt[:6:2]])
    lam_all = lam[np.argmax(lam.real)]
    out["unfiltered"] = (float(lam_all.real), float(abs(lam_all.imag)))
    if want_state:
        out["h"] = U0[0, :n].cpu().numpy(); out["q"] = U0[0, n:].cpu().numpy()
    return out


def map_lin(spec, J, N, scheme, freqs=(F0,), tau=TAU, nmax_newton=30, dev="cpu", want_eig=True):
    """Fixed point by Newton with a 3-coloured finite-difference Jacobian (stencil radius 1), the leading physical
    eigenvalue (same filter as map_eig), and the linear response of the drain density to the source drive at the given
    frequencies, (z I - A)^-1 b with z = exp(i 2 pi f dt). spec['rho']: source resistance (model units)."""
    st = STEPS[scheme]
    href_np, K_np, hr0, K0, dx, n = grid_profile(spec, N)
    dt = dt_of(dx, J, href_np, K_np, spec.get("dtrule", "rel"))
    f64 = torch.float64
    T = lambda a: torch.tensor(np.asarray(a, float), dtype=f64, device=dev)
    href = T(href_np)[None, :]; Kt = T(K_np)[None, :]
    if spec.get("rho_src") is not None:
        hr0 = spec["rho_src"]
    hr0t = T([hr0]); K0t = T([K0]); dxt = T([dx]); dtt = T([dt]); Jt = T([J]); taut = T([tau])
    rhot = None if spec.get("rho") is None else T([spec["rho"]])

    def phi(Ub, sig=None):
        M = Ub.shape[0]
        s = torch.zeros(M, dtype=f64, device=dev) if sig is None else sig
        hn, qn = st(Ub[:, :n], Ub[:, n:], href.expand(M, -1), hr0t.expand(M), Kt.expand(M, -1), K0t.expand(M),
                    Jt.expand(M), s, dxt.expand(M), dtt.expand(M), taut.expand(M),
                    None if rhot is None else rhot.expand(M))
        return torch.cat([hn, qn], 1)

    idx = torch.arange(2 * n)
    icell = idx % n
    E = torch.zeros(6, 2 * n, dtype=f64)
    for v in range(2):
        for c in range(3):
            E[3 * v + c, v * n + torch.arange(c, n, 3)] = 1.0
    eps = 1e-7

    def jac(U0):
        P = torch.cat([U0 + eps * E, U0 - eps * E], 0)
        R = phi(P)
        D = (R[:6] - R[6:]) / (2 * eps)
        Jm = torch.zeros(2 * n, 2 * n, dtype=f64)
        for v in range(2):
            for c in range(3):
                d = ((c - icell + 1) % 3) - 1
                j = icell + d
                ok = (j >= 0) & (j < n)
                Jm[idx[ok], v * n + j[ok]] = D[3 * v + c, ok]
        return Jm

    U0 = torch.cat([href[0], torch.full((n,), J, dtype=f64)])[None, :]
    I = torch.eye(2 * n, dtype=f64)
    res = None
    for it in range(nmax_newton):
        G = phi(U0)[0] - U0[0]
        res = float(G.abs().max())
        if res < 1e-13:
            break
        Jm = jac(U0)
        dU = torch.linalg.solve(Jm - I, -G[:, None])[:, 0]
        U0 = U0 + dU[None, :]
    Jm = jac(U0)
    if not (torch.isfinite(U0).all() and torch.isfinite(Jm).all()) or res is None or not math.isfinite(res):
        raise ValueError(f"non-finite Newton state (res {res})")
    out = dict(newton_res=res, n=n, dt=dt)
    if want_eig:
        mu = torch.linalg.eigvals(Jm).numpy()
        lam = np.log(mu.astype(complex)) / dt
        phys = (np.abs(lam.imag) < 30.0) & (np.abs(lam.imag) > 0.3)
        lp = lam[phys]
        srt = np.argsort(-lp.real)
        out.update(sigma=float(lp[srt[0]].real), omega=float(abs(lp[srt[0]].imag)),
                   lead=[(float(lp[j].real), float(abs(lp[j].imag))) for j in srt[:6:2]])
        la = lam[np.argmax(lam.real)]
        out["unfiltered"] = (float(la.real), float(abs(la.imag)))
    s1 = torch.full((1,), eps, dtype=f64); s2 = -s1
    b = ((phi(U0, s1) - phi(U0, s2))[0] / (2 * eps)).numpy()
    A = Jm.numpy()
    resp = []
    for f in freqs:
        z = np.exp(2j * math.pi * f * dt)
        X = np.linalg.solve(z * np.eye(2 * n) - A, b.astype(complex))
        resp.append(float(abs(X[n - 1])))
    out["resp"] = resp
    out["fixed_h_drain"] = float(U0[0, n - 1]); out["fixed_umax"] = float((U0[0, n:] / U0[0, :n]).abs().max())
    return out


def harmonic_of(spec, omega):
    """harmonic index n (1 = fundamental) of a mode, from the quarter-wave ladder (2n-1) pi/(2 T), T = travel time."""
    Tt = travel_time(spec)
    f1 = math.pi / (2 * Tt)
    return int(round((omega / f1 + 1) / 2))


def travel_time(spec):
    fr, fk = prof_funs(spec)
    Lu = length_units(spec)
    x = np.linspace(0, Lu, 4001)
    c = np.sqrt(fk(x) * fr(x))
    return float(np.trapezoid(1.0 / c, x))


def bisect_thr(fun, a, b, tol=2e-5, fa=None, fb=None):
    fa = fun(a) if fa is None else fa
    fb = fun(b) if fb is None else fb
    if not (fa < 0 < fb):
        return None
    while b - a > tol:
        m = 0.5 * (a + b)
        xs = a - fa * (b - a) / (fb - fa)
        if a + 0.1 * (b - a) < xs < b - 0.1 * (b - a):
            m = xs
        fm = fun(m)
        if fm < 0:
            a, fa = m, fm
        else:
            b, fb = m, fm
        if abs(fm) < 1e-9:
            return m
    return a - fa * (b - a) / (fb - fa)


def thr_lin(spec, N, scheme, tau=TAU, Jlo=0.02, Jhi=0.43, ngrid=9, tol=2e-5):
    """discrete threshold by map_lin eigenvalues: a J grid, then regula falsi in the first sign change."""
    Js = np.linspace(Jlo, Jhi, ngrid)
    sg = []
    for J in Js:
        try:
            sg.append(map_lin(spec, float(J), N, scheme, tau=tau, want_eig=True)["sigma"])
        except Exception:
            sg.append(float("nan"))
    if sg[0] == sg[0] and sg[0] >= 0:
        return float(Js[0]), list(zip(Js.tolist(), sg))
    for i in range(len(Js) - 1):
        if sg[i] == sg[i] and sg[i + 1] == sg[i + 1] and sg[i] < 0 <= sg[i + 1]:
            f = lambda J: map_lin(spec, J, N, scheme, tau=tau)["sigma"]
            return bisect_thr(f, Js[i], Js[i + 1], tol=tol, fa=sg[i], fb=sg[i + 1]), list(zip(Js.tolist(), sg))
    return None, list(zip(Js.tolist(), sg))


# ---------------- continuum shooting (RK4 on torch, complex128), with K(x), any length, any tau ----------------
def cont_profiles(specs, nx_unit):
    Lmax = max(length_units(s) for s in specs)
    nx = int(math.ceil(nx_unit * Lmax))
    HR = np.zeros((len(specs), 2 * nx + 1)); HP = np.zeros_like(HR); KK = np.zeros_like(HR); KP = np.zeros_like(HR)
    dxs = np.zeros(len(specs))
    for i, s in enumerate(specs):
        Lu = length_units(s)
        xs = np.linspace(0, Lu, 2 * nx + 1)
        fr, fk = prof_funs(s)
        HR[i] = fr(xs); HP[i] = (fr(xs + 1e-7) - fr(xs - 1e-7)) / 2e-7
        KK[i] = fk(xs); KP[i] = (fk(xs + 1e-7) - fk(xs - 1e-7)) / 2e-7
        dxs[i] = Lu / nx
    return HR, HP, KK, KP, dxs, nx


def cont_D2(prof, J, tau, lam, h0, rho=None):
    """prof: torch (HR, HP, KK, KP [M, 2nx+1], dx [M, 1], nx); J, tau, h0 [M, Q] real; lam [M, Q] complex.
    Returns q(L) of the linearised problem with dh(0) = 0 (density clamp), q(0) = 1; zero = eigenvalue (drain dq = 0).
    rho [M, Q] (model units): a resistive source, dh(0) = -rho dq(0) (the DC point is held). Same equations as xg's
    cont_D, items of one spec share its profile columns (broadcast)."""
    HR, HP, KK, KP, dx, nx = prof
    h = h0.clone()
    q = torch.ones_like(lam); w = (2 * J / h) * q
    if rho is not None:
        b0 = KK[:, 0:1] * h - (J / h) ** 2
        w = w - b0 * rho * q

    def f(k, h, q, w):
        hr = HR[:, k:k + 1]; hp = HP[:, k:k + 1]; kk = KK[:, k:k + 1]; kp = KP[:, k:k + 1]
        dh = (kk * h * hp + kp * (h * hr - h * h) - J * (1 - h / hr) / tau) / (kk * h - J * J / (h * h))
        u0 = J / h
        a = 2 * u0; b = kk * h - u0 * u0
        c = kk * hp + kp * (hr - h) + J / (hr * tau)
        eta = (w - a * q) / b
        return dh, -lam * eta, -lam * q + c * eta - q / tau
    for i in range(nx):
        k = 2 * i
        a1 = f(k, h, q, w)
        a2 = f(k + 1, h + 0.5 * dx * a1[0], q + 0.5 * dx * a1[1], w + 0.5 * dx * a1[2])
        a3 = f(k + 1, h + 0.5 * dx * a2[0], q + 0.5 * dx * a2[1], w + 0.5 * dx * a2[2])
        a4 = f(k + 2, h + dx * a3[0], q + dx * a3[1], w + dx * a3[2])
        h = h + dx / 6 * (a1[0] + 2 * a2[0] + 2 * a3[0] + a4[0])
        q = q + dx / 6 * (a1[1] + 2 * a2[1] + 2 * a3[1] + a4[1])
        w = w + dx / 6 * (a1[2] + 2 * a2[2] + 2 * a3[2] + a4[2])
    return q


def cont_sigma2(specs, Jm, Tm, nx_unit=2000, NG=10, iters=30, dev="cuda", prof=None, lam_init=None, want_lam=False,
                early=True, Rm=None, early_from=8, early_every=3, need_found=True, want_lamf=False):
    """Leading continuum root among NG quarter-wave-ladder guesses for every item (spec m, J Jm[m,p], tau Tm[m,p]):
    secant on q(L) = 0 (xg's cont_sigma_batch, batched 2-D). lam_init [M, P, NG'] replaces the ladder guesses (warm
    start). Stops when every item has converged, or when the leading root of every item has stopped moving (checked
    every 3 iterations from the 9th). Returns s_any, w_any, harm, s_fund as [M, P] arrays (+ leading lambda)."""
    Jm = np.atleast_2d(np.asarray(Jm, float)); Tm = np.atleast_2d(np.asarray(Tm, float))
    M, P = Jm.shape
    Tt = np.array([travel_time(s) for s in specs])
    if prof is None:
        HR, HP, KK, KP, dxs, nx = cont_profiles(specs, nx_unit)
        Tz = lambda A: torch.tensor(A, dtype=torch.float64, device=dev)
        prof = (Tz(HR), Tz(HP), Tz(KK), Tz(KP), Tz(dxs[:, None]), nx)
    if lam_init is None:
        lam0 = np.zeros((M, P, NG), complex)
        for m in range(M):
            lam0[m, :, :] = np.array([-0.1 + 1j * (2 * n + 1) * math.pi / (2 * Tt[m]) for n in range(NG)])[None, :]
        dl = 0.01 + 0.01j
    else:
        lam0 = np.asarray(lam_init, complex); NG = lam0.shape[2]
        dl = 0.002 + 0.002j
    rq = lambda A: torch.tensor(np.repeat(A, NG, axis=1), dtype=torch.float64, device=dev)
    Jq = rq(Jm); Tq = rq(Tm)
    Rq = None if Rm is None else rq(np.atleast_2d(np.asarray(Rm, float)))
    H0 = prof[0][:, 0:1].expand(M, P * NG).clone()
    l0 = torch.tensor(lam0.reshape(M, P * NG), dtype=torch.complex128, device=dev); l1 = l0 + dl
    d0 = cont_D2(prof, Jq, Tq, l0, H0, Rq); d1 = cont_D2(prof, Jq, Tq, l1, H0, Rq)

    def lead(l, d):
        okt = (d.abs() < 1e-7) & (l.imag.abs() > 0.3) & (l.imag.abs() < 32) & (l.real > -6)
        return torch.where(okt, l.real, torch.full_like(l.real, -1e9)).reshape(M, P, NG).amax(2)
    prev = None; stable = 0
    for it in range(iters):
        den = d1 - d0
        den = torch.where(den == 0, torch.full_like(den, 1e-300), den)
        l2 = l1 - d1 * (l1 - l0) / den
        l2 = torch.where(torch.isfinite(l2.real) & torch.isfinite(l2.imag), l2, l1)
        # freeze items that have converged (a secant step after convergence divides rounding by rounding)
        conv = (d1.abs() < 1e-13) | ((l1 - l0).abs() < 1e-11)
        if bool(torch.all(conv)):
            break
        l2 = torch.where(conv, l1, l2)
        l0, d0 = torch.where(conv, l0, l1), torch.where(conv, d0, d1)
        l1 = l2
        d1n_ = cont_D2(prof, Jq, Tq, l1, H0, Rq)
        d1 = torch.where(conv, d1, d1n_)
        if early and it >= early_from and (it - early_from) % early_every == 0:
            cur = lead(l1, d1)
            found = (not need_found) or bool(torch.all(cur > -1e8)) or it >= 20
            if prev is not None and found and bool(torch.all((cur - prev).abs() < 1e-9)):
                stable += 1
                if stable >= 2:
                    break
            else:
                stable = 0
            prev = cur
    l1n = l1.cpu().numpy().reshape(M, P, NG); d1n = d1.cpu().numpy().reshape(M, P, NG)
    ok = (np.abs(d1n) < 1e-7) & (np.abs(l1n.imag) > 0.3) & (np.abs(l1n.imag) < 32) & (l1n.real > -6) & np.isfinite(l1n)
    sr = np.where(ok, l1n.real, -np.inf)
    s_any = sr.max(2)
    idx = np.argmax(sr, 2)
    lam_lead = np.take_along_axis(l1n, idx[:, :, None], 2)[:, :, 0]
    w_any = np.where(np.isfinite(s_any), np.abs(lam_lead.imag), 0.0)
    harm = np.where(np.isfinite(s_any), np.rint((w_any / (math.pi / (2 * Tt[:, None])) + 1) / 2), 0).astype(int)
    wi = np.where(ok, np.abs(l1n.imag), np.inf)
    jf = np.argmin(wi, 2)
    s_f = np.take_along_axis(l1n, jf[:, :, None], 2)[:, :, 0].real
    s_f = np.where(np.isfinite(np.take_along_axis(wi, jf[:, :, None], 2)[:, :, 0]), s_f, np.nan)
    if want_lamf:
        lf_ = np.take_along_axis(l1n, jf[:, :, None], 2)[:, :, 0]
        lf_ = np.where(np.isfinite(s_f), lf_, np.nan)
        return s_any, w_any, harm, s_f, np.where(np.isfinite(s_any), lam_lead, np.nan), lf_
    if want_lam:
        return s_any, w_any, harm, s_f, np.where(np.isfinite(s_any), lam_lead, np.nan)
    return s_any, w_any, harm, s_f


def _first_up(xs, ys):
    """first i with ys[i] < 0 <= ys[i+1], both finite; None if none."""
    for i in range(len(xs) - 1):
        if np.isfinite(ys[i]) and np.isfinite(ys[i + 1]) and ys[i] < 0 <= ys[i + 1]:
            return i
    return None


def _cross(xs, ys):
    """zero crossing of ys(xs) from the first sign change: quadratic through three points when possible, else linear."""
    i = _first_up(xs, ys)
    if i is None:
        return None
    x0, x1, y0, y1 = xs[i], xs[i + 1], ys[i], ys[i + 1]
    xl = x0 - y0 * (x1 - x0) / (y1 - y0)
    j = i + 2 if (i + 2 < len(xs) and np.isfinite(ys[i + 2])) else (i - 1 if i >= 1 and np.isfinite(ys[i - 1]) else None)
    if j is None:
        return float(xl)
    c = np.polyfit([xs[i], xs[i + 1], xs[j]], [ys[i], ys[i + 1], ys[j]], 2)
    r = np.roots(c)
    r = [float(z.real) for z in r if abs(z.imag) < 1e-12 and x0 - 1e-12 <= z.real <= x1 + 1e-12]
    return r[0] if len(r) == 1 else float(xl)


def cont_threshold2(specs, taus, Jgrid, nx_unit=1000, NG=10, dev="cuda", chunk=600, rhos=None, nref=6):
    """Faster continuum thresholds (C of package C, 11 Dec, after the first version proved too slow on a shared GPU):
    (1) one batched grid pass (all J of the grid as columns; at most 20 secant steps, early stop when the leading roots
    stop moving); (2) one batched refinement: nref interior points in each bracket (any harmonic, and the fundamental
    when its bracket differs), warm-started from the bracket ends, then the crossing by a quadratic through the bracket.
    Returns per item: thr (any harmonic), harm, omega, thr_f (the fundamental = the converged root of lowest frequency),
    the grid of sigma (any, fundamental) and harmonic indices."""
    Jgrid = np.asarray(Jgrid, float)
    out = []
    for c0 in range(0, len(specs), chunk):
        sp = specs[c0:c0 + chunk]; ta = np.asarray(taus[c0:c0 + chunk], float)
        ra = None if rhos is None else np.asarray(rhos[c0:c0 + chunk], float)
        M = len(sp); G = len(Jgrid)
        HR, HP, KK, KP, dxs, nx = cont_profiles(sp, nx_unit)
        Tz = lambda A: torch.tensor(A, dtype=torch.float64, device=dev)
        prof = (Tz(HR), Tz(HP), Tz(KK), Tz(KP), Tz(dxs[:, None]), nx)
        S, W, H, SF, LL, LF = cont_sigma2(sp, np.tile(Jgrid, (M, 1)), np.repeat(ta[:, None], G, 1), nx_unit, NG, iters=20, dev=dev,
                                          prof=prof, want_lamf=True, Rm=None if ra is None else np.repeat(ra[:, None], G, 1),
                                          early_from=6, early_every=2, need_found=False)
        res = []
        jobs = []                                  # (item, kind, lo index)
        for m in range(M):
            r = dict(grid=[[float(a), float(b), float(c), int(h)] for a, b, c, h in zip(Jgrid, S[m], SF[m], H[m])], thr=None, harm=None,
                     thr_f=None)
            if np.isfinite(S[m, 0]) and S[m, 0] >= 0:
                r["thr"] = float(Jgrid[0]); r["below_grid"] = True; r["harm"] = int(H[m, 0])
            else:
                i = _first_up(Jgrid, S[m])
                if i is not None:
                    jobs.append((m, "any", i))
            if np.isfinite(SF[m, 0]) and SF[m, 0] >= 0:
                r["thr_f"] = float(Jgrid[0]); r["below_grid_f"] = True
            else:
                i = _first_up(Jgrid, SF[m])
                if i is not None:
                    jobs.append((m, "fund", i))
            res.append(r)
        if jobs:
            mm = np.array([j[0] for j in jobs], int)
            Jr = np.zeros((len(jobs), nref)); L0 = np.zeros((len(jobs), nref, 2), complex)
            for q, (m, kind, i) in enumerate(jobs):
                lo, hi = Jgrid[i], Jgrid[i + 1]
                Jr[q] = np.linspace(lo, hi, nref + 2)[1:-1]
                fr = (Jr[q] - lo) / (hi - lo)
                if kind == "any":
                    a_, b_ = LL[m, i], LL[m, i + 1]
                else:
                    a_, b_ = LF[m, i], LF[m, i + 1]
                if not np.isfinite(a_):
                    a_ = b_
                if not np.isfinite(b_):
                    b_ = a_
                c_, d_ = LF[m, i], LF[m, i + 1]
                c_ = c_ if np.isfinite(c_) else a_; d_ = d_ if np.isfinite(d_) else b_
                L0[q, :, 0] = a_ + fr * (b_ - a_)
                L0[q, :, 1] = c_ + fr * (d_ - c_)
            sub = tuple(x[torch.tensor(mm, device=dev)] for x in prof[:5]) + (prof[5],)
            s2, w2, h2, f2, l2, lf2 = cont_sigma2([sp[m] for m in mm], Jr, np.repeat(ta[mm][:, None], nref, 1), nx_unit, 2, iters=16,
                                                  dev=dev, prof=sub, lam_init=L0, want_lamf=True,
                                                  Rm=None if ra is None else np.repeat(ra[mm][:, None], nref, 1),
                                                  early_from=6, early_every=2, need_found=False)
            for q, (m, kind, i) in enumerate(jobs):
                xs = np.concatenate([[Jgrid[i]], Jr[q], [Jgrid[i + 1]]])
                if kind == "any":
                    ys = np.concatenate([[S[m, i]], s2[q], [S[m, i + 1]]])
                    t = _cross(xs, ys)
                    res[m]["thr"] = t if t is not None else float(Jgrid[i] - S[m, i] * (Jgrid[i + 1] - Jgrid[i]) / (S[m, i + 1] - S[m, i]))
                    k = int(np.argmin(np.abs(xs[1:-1] - res[m]["thr"])))
                    res[m]["harm"] = int(h2[q, k]) if np.isfinite(s2[q, k]) else int(H[m, i + 1])
                    res[m]["omega"] = float(w2[q, k]) if np.isfinite(s2[q, k]) else float(W[m, i + 1])
                    res[m]["bracket"] = [float(Jgrid[i]), float(Jgrid[i + 1])]
                    res[m]["refine_sigma"] = [None if not np.isfinite(v) else float(v) for v in s2[q]]
                else:
                    ys = np.concatenate([[SF[m, i]], f2[q], [SF[m, i + 1]]])
                    t = _cross(xs, ys)
                    res[m]["thr_f"] = t if t is not None else float(Jgrid[i] - SF[m, i] * (Jgrid[i + 1] - Jgrid[i]) / (SF[m, i + 1] - SF[m, i]))
        out.extend(res)
    return out


def cont_threshold(specs, taus, Jgrid=None, nx_unit=2000, NG=10, dev="cuda", refine=5, chunk=1500, rhos=None):
    """Continuum threshold (any harmonic) of each (spec, tau): sigma on a J grid (all items of a chunk in one batch),
    then `refine` rounds of regula falsi in the first sign change. rhos: source resistance per spec (model units,
    dh = -rho dq at the source). Returns a list of dicts."""
    if Jgrid is None:
        Jgrid = np.concatenate([np.linspace(0.02, 0.30, 15), np.linspace(0.33, 0.48, 6)])
    Jgrid = np.asarray(Jgrid, float)
    out = []
    for c0 in range(0, len(specs), chunk):
        sp = specs[c0:c0 + chunk]; ta = np.asarray(taus[c0:c0 + chunk], float)
        ra = None if rhos is None else np.asarray(rhos[c0:c0 + chunk], float)
        M = len(sp); G = len(Jgrid)
        HR, HP, KK, KP, dxs, nx = cont_profiles(sp, nx_unit)
        Tz = lambda A: torch.tensor(A, dtype=torch.float64, device=dev)
        prof = (Tz(HR), Tz(HP), Tz(KK), Tz(KP), Tz(dxs[:, None]), nx)
        S, W, H, _, LL = cont_sigma2(sp, np.tile(Jgrid, (M, 1)), np.repeat(ta[:, None], G, 1), nx_unit, NG, dev=dev,
                                     prof=prof, want_lam=True, Rm=None if ra is None else np.repeat(ra[:, None], G, 1))
        res = []
        lo = np.full(M, np.nan); hi = np.full(M, np.nan); slo = np.full(M, np.nan); shi = np.full(M, np.nan)
        llo = np.full(M, np.nan, complex); lhi = np.full(M, np.nan, complex)
        for m in range(M):
            r = dict(grid=[[float(a), float(b)] for a, b in zip(Jgrid, S[m])], thr=None, harm=None)
            if S[m, 0] >= 0:
                r["thr"] = float(Jgrid[0]); r["below_grid"] = True; r["harm"] = int(H[m, 0])
            else:
                for i in range(G - 1):
                    if np.isfinite(S[m, i]) and np.isfinite(S[m, i + 1]) and S[m, i] < 0 <= S[m, i + 1]:
                        lo[m], hi[m], slo[m], shi[m] = Jgrid[i], Jgrid[i + 1], S[m, i], S[m, i + 1]
                        llo[m], lhi[m] = LL[m, i], LL[m, i + 1]
                        r["harm"] = int(H[m, i + 1])
                        break
            res.append(r)
        act = np.array([m for m in range(M) if lo[m] == lo[m]], int)
        for rnd in range(refine):
            if len(act) == 0:
                break
            Jt = lo[act] - slo[act] * (hi[act] - lo[act]) / (shi[act] - slo[act])
            sub = tuple(x[torch.tensor(act, device=dev)] for x in prof[:5]) + (prof[5],)
            li = np.stack([llo[act], lhi[act]], 1)[:, None, :]
            li = np.where(np.isfinite(li), li, np.nan_to_num(li, nan=0.0) + (-0.1 + 1.6j))
            sa, wa, ha, _, la = cont_sigma2([sp[m] for m in act], Jt[:, None], ta[act][:, None], nx_unit, NG, dev=dev,
                                            prof=sub, lam_init=li, want_lam=True, Rm=None if ra is None else ra[act][:, None])
            bad = np.where(~np.isfinite(sa[:, 0]))[0]
            if len(bad):                       # warm start lost the root: full ladder of guesses for those items
                sub2 = tuple(x[torch.tensor(act[bad], device=dev)] for x in prof[:5]) + (prof[5],)
                s2, w2, h2, _, l2 = cont_sigma2([sp[m] for m in act[bad]], Jt[bad][:, None], ta[act[bad]][:, None], nx_unit,
                                                NG, dev=dev, prof=sub2, want_lam=True,
                                                Rm=None if ra is None else ra[act[bad]][:, None])
                sa[bad], wa[bad], ha[bad], la[bad] = s2, w2, h2, l2
            for j, m in enumerate(act):
                if not np.isfinite(sa[j, 0]):
                    continue
                if sa[j, 0] < 0:
                    lo[m], slo[m], llo[m] = Jt[j], sa[j, 0], la[j, 0]
                else:
                    hi[m], shi[m], lhi[m] = Jt[j], sa[j, 0], la[j, 0]
                res[m]["harm"] = int(ha[j, 0]); res[m]["omega"] = float(wa[j, 0])
        for m in act:
            res[m]["thr"] = float(lo[m] - slo[m] * (hi[m] - lo[m]) / (shi[m] - slo[m]))
            res[m]["bracket"] = [float(lo[m]), float(hi[m])]
        out.extend(res)
    return out


# ---------------- batched time-domain engine (padded to the longest cell) ----------------
class Engine:
    def __init__(self, N, scheme, specs, Js, taus=None, dev="cuda", dtype=torch.float64, rhos=None):
        self.N = N; self.scheme = scheme; self.st = STEPS[scheme]
        self.dev = dev; self.dt_ = dtype
        B = len(specs); self.B = B
        if taus is None:
            taus = [TAU] * B
        gp = [grid_profile(s, N) for s in specs]
        nmax = max(g[5] for g in gp); self.nmax = nmax
        hr = np.zeros((B, nmax)); kk = np.zeros((B, nmax)); mask = np.zeros((B, nmax), bool)
        h0 = np.zeros(B); k0 = np.zeros(B); dx = np.zeros(B); nl = np.zeros(B, int); dt = np.zeros(B)
        for i, g in enumerate(gp):
            n = g[5]
            hr[i, :n] = g[0]; hr[i, n:] = g[0][-1]
            kk[i, :n] = g[1]; kk[i, n:] = g[1][-1]
            mask[i, :n] = True
            h0[i] = g[2] if specs[i].get("rho_src") is None else specs[i]["rho_src"]
            k0[i] = g[3]; dx[i] = g[4]; nl[i] = n
            dt[i] = dt_of(g[4], Js[i], g[0], g[1], specs[i].get("dtrule", "rel"))
        T = lambda a: torch.tensor(np.asarray(a, dtype=float), dtype=dtype, device=dev)
        self.T = T
        self.hrA = T(hr); self.hr0A = T(h0); self.K = T(kk); self.K0 = T(k0); self.dx = T(dx)
        self.mask = torch.tensor(mask, device=dev); self.nl = torch.tensor(nl - 1, device=dev, dtype=torch.long)
        self.padded = bool((nl < nmax).any())
        self.J = T(Js); self.dt = T(dt); self.tau = T(taus)
        self.rho = None if rhos is None else T(rhos)
        self.dt64 = torch.tensor(dt, dtype=torch.float64, device=dev)
        self.h = self.hrA.clone(); self.q = self.J[:, None].expand(B, nmax).clone()
        z = np.zeros(B)
        T64 = lambda a: torch.tensor(np.asarray(a, dtype=float), dtype=torch.float64, device=dev)
        self.T64 = T64
        self.ref_amp = T64(z); self.f_ref = T64(z + F0)
        self.in_amp = T64(z); self.in_ph = T64(z); self.in_f = T64(z + F0); self.in_t0 = T64(z)
        self.mode = torch.zeros(B, dtype=torch.long, device=dev)
        self.bits = None; self.slot = T64(z + 14.49 / UT_PS); self.Tb = T64(z + 12.0 / UT_PS)
        self.chain_prev = None; self.chain_gain = None

    def burst_env(self, tau):
        Tb = self.Tb; Tr = 2.0 / UT_PS
        e = torch.where(tau < Tr, 0.5 * (1 - torch.cos(math.pi * tau / Tr)),
                        torch.where(tau > Tb - Tr, 0.5 * (1 - torch.cos(math.pi * (Tb - tau) / Tr)), torch.ones_like(tau)))
        return torch.where((tau >= 0) & (tau <= Tb), e, torch.zeros_like(tau))

    def drive(self, t, dh):
        w = 2 * math.pi
        s = self.ref_amp * torch.sin(w * self.f_ref * t)
        carrier = self.in_amp * torch.sin(w * self.in_f * t + self.in_ph)
        env0 = (t >= self.in_t0).to(t.dtype)
        env1 = self.burst_env(t - self.in_t0)
        if self.bits is not None:
            k = torch.clamp((t / self.slot).floor().long(), 0, self.bits.shape[1] - 1)
            b = torch.gather(self.bits, 1, k[:, None])[:, 0]
            b = torch.where(t / self.slot >= self.bits.shape[1], torch.zeros_like(b), b)
            env2 = b * self.burst_env(t - k.to(t.dtype) * self.slot)
        else:
            env2 = torch.zeros_like(t)
        env = torch.where(self.mode == 0, env0, torch.where(self.mode == 1, env1, env2))
        s = s + carrier * env
        s = s.to(self.dt_)
        if self.chain_prev is not None:
            x = dh[self.chain_prev] - self.rm_sum[self.chain_prev] / self.rm_K[self.chain_prev]
            s = s + torch.where(self.chain_prev >= 0, self.chain_gain * x, torch.zeros_like(x))
        return s

    def _one(self):
        href = self.hrA
        dh = self.h[:, -1] - href[:, -1]
        if self.chain_prev is not None:
            idx = self.ri[:, None]
            old = self.rm_buf.gather(1, idx)[:, 0]
            self.rm_sum.add_(dh - old)
            self.rm_buf.scatter_(1, idx, dh[:, None])
            self.ri.copy_((self.ri + 1) % self.rm_Kv)
        sig = self.drive(self.t, dh)
        hn, qn = self.st(self.h, self.q, href, self.hr0A, self.K, self.K0, self.J, sig, self.dx, self.dt, self.tau, self.rho)
        if self.padded:
            hl = hn.gather(1, self.nl[:, None])
            hn = torch.where(self.mask, hn, hl)
            qn = torch.where(self.mask, qn, self.J[:, None])
        self.h.copy_(hn); self.q.copy_(qn); self.t.add_(self.dt64)
        return href

    def _block(self):
        for i in range(self.dec):
            href = self._one()
        fin = torch.isfinite(self.h).all(1) & torch.isfinite(self.q).all(1) & (self.h.amin(1) > 1e-6)
        self.bad.copy_(self.bad | ~fin)
        self.h.copy_(torch.where(fin[:, None], self.h, href))
        self.q.copy_(torch.where(fin[:, None], self.q, self.J[:, None].expand(self.B, self.nmax)))
        uu = self.q / self.h
        u = torch.where(self.mask, uu.abs(), torch.zeros_like(self.h)).amax(1)
        cv = torch.where(self.mask, (uu - self.J[:, None] / href).abs(), torch.zeros_like(self.h)).amax(1)
        on = self.t >= self.umax_from
        self.umax.copy_(torch.where(on, torch.maximum(self.umax, u.to(torch.float64)), self.umax))
        self.cav.copy_(torch.where(on, torch.maximum(self.cav, cv.to(torch.float64)), self.cav))
        self.rec_dh.copy_(self.h[:, -1] - href[:, -1])
        self.rec_t.copy_(self.t)

    def run(self, Tend, rec_from=0.0, sample=0.04, umax_from=None, init_pert=None, chain_K=None, graph=None):
        B, nmax = self.B, self.nmax
        dev = self.dev
        self.dec = dec = max(1, int(round(sample / float(self.dt64.max()))))
        self.t = torch.zeros(B, dtype=torch.float64, device=dev)
        self.h = self.h.clone(); self.q = self.q.clone()
        if init_pert is not None:
            Lx = (self.nl + 1).to(self.dt_)[:, None]
            x = (torch.arange(nmax, dtype=self.dt_, device=dev)[None, :] + 0.5) / Lx
            self.h = self.h + self.T(init_pert)[:, None] * torch.sin(math.pi * torch.clamp(x, max=1.0) / 2)
        self.umax_from = torch.zeros(B, dtype=torch.float64, device=dev) if umax_from is None else self.T64(umax_from)
        self.umax = torch.zeros(B, dtype=torch.float64, device=dev)
        self.cav = torch.zeros(B, dtype=torch.float64, device=dev)
        self.bad = torch.zeros(B, dtype=torch.bool, device=dev)
        self.rec_dh = torch.zeros(B, dtype=self.dt_, device=dev); self.rec_t = torch.zeros(B, dtype=torch.float64, device=dev)
        if self.chain_prev is not None:
            Kv = np.rint((2.0 / F0) / self.dt64.cpu().numpy()).astype(int) if chain_K is None else np.full(B, int(chain_K))
            self.rm_Kv = torch.tensor(Kv, dtype=torch.long, device=dev)
            self.rm_K = self.rm_Kv.to(self.dt_)
            self.rm_buf = torch.zeros(B, int(Kv.max()), dtype=self.dt_, device=dev)
            self.rm_sum = torch.zeros(B, dtype=self.dt_, device=dev)
            self.ri = torch.zeros(B, dtype=torch.long, device=dev)
        nsteps = int(math.ceil(Tend / float(self.dt64.min()))) + 1
        nblk = int(math.ceil(nsteps / dec))
        use_graph = (dev == "cuda") if graph is None else graph
        if use_graph:
            names = ["h", "q", "t", "umax", "cav", "bad", "rec_dh", "rec_t"] + (["rm_buf", "rm_sum", "ri"] if self.chain_prev is not None else [])
            save = {n_: getattr(self, n_).clone() for n_ in names}
            s = torch.cuda.Stream(); s.wait_stream(torch.cuda.current_stream())
            with torch.cuda.stream(s):
                self._block()
            torch.cuda.current_stream().wait_stream(s)
            for n_ in names:
                getattr(self, n_).copy_(save[n_])
            gr = torch.cuda.CUDAGraph()
            with torch.cuda.graph(gr):
                self._block()
            step = gr.replay
        else:
            step = self._block
        kb0 = int(math.floor(rec_from / (float(self.dt64.max()) * dec)))
        recs = []; trecs = []
        for kb in range(nblk):
            step()
            if kb >= kb0:
                recs.append(self.rec_dh.double().clone())
                trecs.append(self.rec_t.clone())
        R = torch.stack(recs, 1).cpu().numpy().astype(float)
        Tt = torch.stack(trecs, 1).cpu().numpy()
        return dict(t=Tt, dh=R, umax=self.umax.cpu().numpy(), cav=self.cav.cpu().numpy(), bad=self.bad.cpu().numpy(), dec=dec)


# ---------------- analysis ----------------
def lockin(t, x, f, t0, t1):
    n = int(math.floor((t1 - t0) * f))
    ta = t1 - n / f
    m = (t > ta) & (t <= t1)
    tt = t[m]; xx = x[m]
    return 2 * abs(np.mean(xx * np.exp(-2j * math.pi * f * tt)))


def spectrum_check(t, x, t0, t1, f=F0, pad=8):
    """largest line below the carrier relative to the carrier, peak frequency."""
    m = (t > t0) & (t <= t1)
    tt = t[m]; xx = x[m] - x[m].mean()
    d = np.mean(np.diff(tt))
    nn = len(xx) * pad
    X = np.abs(np.fft.rfft(xx * np.hanning(len(xx)), nn))
    fr = np.fft.rfftfreq(nn, d)
    kc = np.argmin(np.abs(fr - f))
    car = X[max(kc - 3 * pad, 0):kc + 3 * pad + 1].max()
    sub = (fr > 0.05 * f) & (fr < 0.9 * f)
    subl = float(X[sub].max() / car) if sub.any() and car > 0 else 1.0
    k = np.argmax(X[1:]) + 1
    return subl, float(fr[k])


def acpow(t, x, t0, t1):
    m = (t > t0) & (t <= t1)
    xx = x[m]
    return float(np.mean((xx - xx.mean()) ** 2))


def measure(t, x, umax, bad, t0=200.0, t1=400.0, f=F0):
    An = lockin(t, x, f, t0, t1)
    tm = 0.5 * (t0 + t1)
    h1 = lockin(t, x, f, t0, tm); h2 = lockin(t, x, f, tm, t1)
    P = acpow(t, x, tm, t1)
    pur = (An ** 2 / 2) / P if P > 0 else 0.0
    subl, fpk = spectrum_check(t, x, t0, t1, f=f)
    steady = (not bad) and pur > 0.98 and h2 > 0 and abs(h1 / h2 - 1) < 0.01 and subl < 0.05
    return dict(An=An, h1=h1, h2=h2, purity=pur, subline=subl, fpk=fpk, umax=float(umax), bad=bool(bad), steady=bool(steady))


# ---------------- lossless zero-drift fundamental (transfer matrix) ----------------
def fund_tm(st_units, wmax=8.0, nw=8001):
    """Lowest zero-drift lossless eigenfrequency (model units) of stretches [(len in units of 576.62 nm, K, h)]:
    source dh = 0, drain dq = 0; p = K dh and q = dq continuous at every step (abrupt steps)."""
    def qL(w):
        p, q = 0.0 + 0j, 1.0 + 0j
        for (l, K, h) in st_units:
            c = math.sqrt(K * h); Z = K / c; k = w / c
            cs, sn = math.cos(k * l), math.sin(k * l)
            p, q = cs * p + 1j * Z * sn * q, 1j * sn / Z * p + cs * q
        return q.real
    ws = np.linspace(1e-3, wmax, nw)
    v = np.array([qL(w) for w in ws])
    i = np.where(np.sign(v[:-1]) * np.sign(v[1:]) < 0)[0][0]
    a, b = ws[i], ws[i + 1]
    fa = qL(a)
    for _ in range(80):
        m = 0.5 * (a + b); fm = qL(m)
        if fa * fm <= 0:
            b = m
        else:
            a, fa = m, fm
    return 0.5 * (a + b) / (2 * math.pi)


def fund_of(spec):
    return fund_tm([(l / L_NM, k, r) for (l, r, k) in spec["st"]])


# ---------------- layouts of this study ----------------
def layout(kind, K1=1.0, K2=1.0, KS=1.0, rL=1.0, rM=1.0, rR=1.0, place="edge", reading="follow", lc=9.0, lam=1.0,
           Lgap=137.0, edge_nm=None, dtrule="rel"):
    """kind 'moved': T1 of 576.62 nm = 219.5 (T1 over the right part of the left S; K1, rL) | 137.62 (T1 over the S gap;
    K2, rM) | 219.5 (T1 over the left part of the right S; K1, rR).
    kind 'uncut': T1 576.62 over an uncut S (K1, all rM unless rL/rR set... uniform rM); kind 'uniform': one stretch K1, rM.
    place: 'edge' clamps at the T1 edges (T1 gaps outside the cell); 'mid' clamps in the middle of the T1 gaps
    (68.5 nm of S-only sheet, KS, at each end: left S density at the source, right S density at the drain);
    'src' source clamp at the far side of the source-side T1 gap (137 nm S-only at the source end).
    reading 'follow': the clamp holds the local rest density; 'fixed': the clamp holds n0 (the contact dopes a strip of
    lc nm next to it to n0; the strip keeps the K of the stretch it is part of; the step sits lc nm inside the cell).
    lam scales every length (the redesign to the carrier)."""
    if kind == "moved":
        body = [(219.5, rL, K1), (137.62, rM, K2), (219.5, rR, K1)]
        gL, gR = (rL, KS), (rR, KS)
    elif kind == "uncut":
        body = [(L_NM, rM, K1)]
        gL, gR = (rM, KS), (rM, KS)
    elif kind == "uniform":
        body = [(L_NM, rM, K1)]
        gL, gR = (rM, K1), (rM, K1)
    else:
        raise ValueError(kind)
    st = list(body)
    if place == "mid":
        st = [(0.5 * Lgap, gL[0], gL[1])] + st + [(0.5 * Lgap, gR[0], gR[1])]
    elif place == "src":
        st = [(Lgap, gL[0], gL[1])] + st
    st = [(l * lam, r, k) for (l, r, k) in st]
    if reading == "fixed":
        l, r, k = st[0]
        st = [(lc, 1.0, k), (l - lc, r, k)] + st[1:]
    return cell(st, edge_nm, dtrule)
