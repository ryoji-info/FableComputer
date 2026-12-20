# -*- coding: utf-8 -*-
"""Package H core (segment gates below the graphene): a cell pumped through a gate whose voltage swings at 2 f0,
released-model tier, ideal clamps. Builds on c_core.py (package C, copied unmodified into this folder): cells,
layouts, grid profiles, map_lin, continuum thresholds, the lossless fundamental.

Written for H (11 Dec 2026):
 (1) time-dependent rest density  h_ref(x,t) = Hs(x) [1 + p P(x) E_p(t) sin(2 w0 t + phi_p)],
     P(x) the pumped electrode's profile (a weight per stretch, tanh edges of a given 10-90 % width). It enters ONLY
     the momentum equation, through c_core's well-balanced source (the force -h dx[K (h - h_ref)]). Continuity has
     no source (a gate moves charge only through currents). The LF average of the density acts on h - Hs (static
     rest profile), so the static rest state stays exact; the body force stays DC (q relaxes to h J / Hs).
     K stays fixed per stretch (the released law: the local stiffness K h follows the ACTUAL density).
 (2) source clamp  h(0,t) = Hs(0) + follow * p Hs(0) P(0) E_p sin(...) + a_src E_p sin(...) + signal + noise + links;
     the ghost's rest density is the pumped profile's value at x = 0, so the clamp edge itself exerts no force
     (follow = 0: the clamp holds the working density; follow = 1: it holds the local rest density).
 (3) signals at the source clamp: CW (absolute-time carrier), slot bits under the pump's window, band noise (sum of
     tones with random phases), one-way links from other rows' drains (true running mean removed, delay in steps).
 (4) optional viscoelastic stress (record P288): tau_ee dP/dt + P = nu0 h dx u, momentum + dx P (labelled case).
 (5) dt = T_p / m (T_p = 1/(2 f0)), so the period map is exact (Floquet multipliers by finite differences).
Conventions: pump a_p sin(2 w0 t + phi_p) [the task's cos(2 w0 t + phi) has phi_p = phi + 90 deg]; signal
a_s sin(w0 t + phi_s); phasor Z with y = Im(Z e^{i w0 t}).
"""
import math
import numpy as np
import torch
from va_c_core import (L_NM, F0, TAU, UT_PS, A1, J_ROW, UCEIL, S0, VF, cell, length_units, prof_funs, grid_profile, dt_of,
                    map_lin, cont_threshold2, fund_of, travel_time, harmonic_of, STEPS)

W0 = 2 * math.pi * F0
TP = 0.5 / F0                       # pump period (model time units)
ATANH08 = math.atanh(0.8)           # tanh 10-90 % width = 2 atanh(0.8) w
NU0_353, TEE_353 = 0.01544, 0.3356  # record P288 in model units (orchestrator's conversion), 353 K
NU0_300, TEE_300 = 0.02139, 0.4649


def tanh_w(w1090_nm):
    return w1090_nm / (2 * ATANH08) / L_NM


# ---------------- pumped cells ----------------
def pcell(stretches, pump, pedge=25.0, edge_nm=None, dtrule="loc", name=""):
    """stretches: [(len_nm, rho, K)] source to drain; pump: [(x0_nm or None, x1_nm or None, weight)] (None: through
    the source / drain); pedge: 10-90 % width of the pump profile's edges in nm."""
    sp = cell(stretches, edge_nm, dtrule)
    sp["pump"] = [(a, b, float(w)) for (a, b, w) in pump]
    sp["pedge"] = float(pedge)
    sp["name"] = name
    return sp


def pump_P(spec, x):
    """pump profile at positions x (model units from the source)."""
    x = np.asarray(x, float)
    w = tanh_w(spec["pedge"])
    P = np.zeros_like(x)
    for (a, b, wt) in spec["pump"]:
        fa = np.ones_like(x) if a is None else 0.5 * (1 + np.tanh((x - a / L_NM) / w))
        fb = np.zeros_like(x) if b is None else 0.5 * (1 + np.tanh((x - b / L_NM) / w))
        P = P + wt * (fa - fb)
    return P


def ktab(ds, db=10, ts=10, conv="eq1"):
    import json, os
    kj = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "c_k.json"), encoding="utf-8"))
    g = {r["kind"]: r["K_" + conv] for r in kj["kinds"] if r["d_s"] == ds and r["d_b"] == db and r["t_s"] == ts}
    return dict(K1=g["T1S"], K2=g["T1G"], KS=g["S"], KNOS=g["NOS"])


LEVER_GAP = {5: 1.09, 10: 1.10}     # S lever in a T1 gap over S lever under T1 (package F)


def hlayout(kind, ds=10, lam="re", elec="L", pedge=25.0, place="edge", rho=(1.0, 1.0, 1.0), Kover=None, shift_nm=0.0,
            dtrule="loc"):
    """Cells of H. kind: 'moved' (219.5 T1S | 137.62 T1G | 219.5 T1S), 'half' (S under the source half: T1S | T1G),
    'quarter' (S under the source quarter), 'whole' (S uncut: uniform T1S), 'record' (K = 1, 576.62 nm).
    elec: 'L' left S, 'R' right S, 'LR' both in phase, 'L-R' antiphase, 'src' (source-side electrode of half/quarter/
    whole), 'T1' (control: the same pump through T1, weights by T1's geometric lever per stretch), 'none'.
    For 'record': elec 'whole', 'srchalf', 'srcq', 'drnhalf', 'drnq' (the 4-Dec segments, edges at 0.25/0.5/0.75 L).
    place 'mid': 68.5-nm S-only stretches (KS) at both ends (pumped by the S next to them at the lever ratio).
    lam: 'as' (1), 're' (redesigned onto the carrier: lossless zero-drift fundamental = 0.25) or a number.
    shift_nm moves the pumped electrode's inner edge(s) toward the drain (sensitivity)."""
    if kind == "record":
        L = L_NM
        st = [(L, rho[1], 1.0)]
        segs = dict(whole=[(None, None, 1.0)], srchalf=[(None, 0.5 * L, 1.0)], srcq=[(None, 0.25 * L, 1.0)],
                    drnhalf=[(0.5 * L, None, 1.0)], drnq=[(0.75 * L, None, 1.0)], none=[])
        sp = pcell(st, segs[elec], pedge, dtrule=dtrule, name="record|" + elec)
        sp["lam"] = 1.0
        return sp
    k = ktab(ds)
    if Kover:
        k.update(Kover)
    K1, K2, KS = k["K1"], k["K2"], k["KS"]
    if kind == "moved":
        st = [(219.5, rho[0], K1), (137.62, rho[1], K2), (219.5, rho[2], K1)]
        eL, eR = 219.5, 219.5 + 137.62
    elif kind == "half":
        st = [(0.5 * L_NM, rho[0], K1), (0.5 * L_NM, rho[1], K2)]
        eL, eR = 0.5 * L_NM, None
    elif kind == "quarter":
        st = [(0.25 * L_NM, rho[0], K1), (0.75 * L_NM, rho[1], K2)]
        eL, eR = 0.25 * L_NM, None
    elif kind == "whole":
        st = [(L_NM, rho[1], K1)]
        eL, eR = None, None
    else:
        raise ValueError(kind)
    g = 0.0
    if place == "mid":
        g = 68.5
        st = [(g, st[0][1], KS)] + st + ([(g, st[-1][1], KS)] if kind == "moved" else [])
    # T1's geometric lever per stretch kind (for the T1 control), relative to its lever over S
    cT = 2.940
    ck = {"T1S": None, "T1G": None}
    import json, os
    kj = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "c_k.json"), encoding="utf-8"))
    for r in kj["kinds"]:
        if r["d_s"] == ds and r["d_b"] == 10 and r["t_s"] == 10 and r["kind"] in ck:
            ck[r["kind"]] = r["C_mF"]
    sp0 = cell(st, None, dtrule)
    lamv = 1.0 if lam == "as" else (fund_of(sp0) / 0.25 if lam == "re" else float(lam))
    sc = lambda v: None if v is None else v * lamv
    gl = LEVER_GAP.get(ds, 1.10)
    pump = []
    if elec in ("L", "LR", "L-R", "src"):
        if kind == "whole":
            pump.append((None, None, 1.0))
        else:
            if place == "mid":
                pump.append((None, sc(g), gl)); pump.append((sc(g), sc(g + eL + shift_nm), 1.0))
            else:
                pump.append((None, sc(eL + shift_nm), 1.0))
    if elec in ("R", "LR", "L-R"):
        wr = -1.0 if elec == "L-R" else 1.0
        if place == "mid":
            pump.append((sc(g + eR - shift_nm), sc(g + 576.62), wr)); pump.append((sc(g + 576.62), None, wr * gl))
        else:
            pump.append((sc(eR - shift_nm), None, wr))
    if elec == "T1":
        # T1 controls the rest density everywhere; its lever is C_T1 / C_total of each stretch (geometric)
        x = 0.0
        for (l, r, kk) in st:
            if kk == K1:
                wt = 1.0
            elif kk == K2:
                wt = (ck["T1S"] / ck["T1G"]) if (ck["T1S"] and ck["T1G"]) else 1.0
            else:
                wt = 0.0
            pump.append((None if x == 0 else sc(x), None if abs(x + l - sum(s[0] for s in st)) < 1e-9 else sc(x + l), wt))
            x += l
    sp = pcell([(l * lamv, r, kk) for (l, r, kk) in st], pump, pedge, dtrule=dtrule,
               name="%s|ds%s|%s|%s|%s" % (kind, ds, elec, place, lam))
    sp["lam"] = lamv
    return sp


def n_of(spec, ncell=240):
    """N for c_core's grid_profile such that the cell has ncell grid cells whatever its length."""
    return ncell / length_units(spec)


# ---------------- steps with a pumped rest density ----------------
def _gh(h, q, Hs, hs0, dR, dr0, K, K0, J, H0):
    H = torch.cat([H0[:, None], h, h[:, -1:]], 1)
    Q = torch.cat([(H0 * q[:, 0] / h[:, 0])[:, None], q, J[:, None]], 1)
    Hsg = torch.cat([hs0[:, None], Hs, Hs[:, -1:]], 1)
    Hr = Hsg + torch.cat([dr0[:, None], dR, dR[:, -1:]], 1)
    Kg = torch.cat([K0[:, None], K, K[:, -1:]], 1)
    return H, Q, Hsg, Hr, Kg


def src_wb(H, Hr, Kg, dx):
    Hp, Hm = H[:, 2:], H[:, :-2]
    Rp, Rm = Hr[:, 2:], Hr[:, :-2]
    Kp, Km = Kg[:, 2:], Kg[:, :-2]
    X = 0.5 * ((Hp * Rp - 0.5 * Hp * Hp) + (Hm * Rm - 0.5 * Hm * Hm))
    return (0.25 * (Kp + Km) * (Hp + Hm) * (Rp - Rm) + (Kp - Km) * X) / (2 * dx)


def step_LFp(h, q, Hs, hs0, dR, dr0, K, K0, J, H0, dx, dt, tau, vis=None):
    H, Q, Hsg, Hr, Kg = _gh(h, q, Hs, hs0, dR, dr0, K, K0, J, H0)
    dxc = dx[:, None]; dtc = dt[:, None]
    r = dtc / dxc
    F2 = Q * Q / H + 0.5 * Kg * H * H
    D = H - Hsg
    hn = Hs + 0.5 * (D[:, 2:] + D[:, :-2]) - 0.5 * r * (Q[:, 2:] - Q[:, :-2])
    qn = 0.5 * (Q[:, 2:] + Q[:, :-2]) - 0.5 * r * (F2[:, 2:] - F2[:, :-2]) + dtc * src_wb(H, Hr, Kg, dxc)
    qn = qn + dtc * (-(qn - hn * J[:, None] / Hs) / tau[:, None])
    if vis is not None:
        qn = _visc(hn, qn, H0, J, dxc, dtc, *vis)
    return hn, qn


def _visc(hn, qn, H0, J, dxc, dtc, Pf, nu0, tee):
    """viscoelastic stress at the n+1 faces (record P288's Maxwell form), split after the hydrodynamic step:
    q += dt dx P (old stress); then tau_ee dP/dt = nu0 h dx u - P with the NEW velocity (symplectic order)."""
    qn = qn + dtc * (Pf[:, 1:] - Pf[:, :-1]) / dxc
    U = torch.cat([(qn[:, 0] / hn[:, 0])[:, None], qn / hn, (J / hn[:, -1])[:, None]], 1)
    Hh = torch.cat([H0[:, None], hn, hn[:, -1:]], 1)
    hf = 0.5 * (Hh[:, 1:] + Hh[:, :-1])
    dudx = (U[:, 1:] - U[:, :-1]) / dxc
    Pf.add_(dtc / tee[:, None] * (nu0[:, None] * hf * dudx - Pf))
    return qn


def step_RMp(h, q, Hs, hs0, dR, dr0, K, K0, J, H0, dx, dt, tau, vis=None):
    """Richtmyer two-step LW (c_core's balanced form); dR, dr0 are evaluated at t + dt/2 by the caller."""
    H, Q, Hsg, Hr, Kg = _gh(h, q, Hs, hs0, dR, dr0, K, K0, J, H0)
    dxc = dx[:, None]; dtc = dt[:, None]; tc = tau[:, None]
    r = dtc / dxc
    Jc = J[:, None]
    F2 = Q * Q / H + 0.5 * Kg * H * H
    Hm = 0.5 * (H[:, 1:] + H[:, :-1]); Qm = 0.5 * (Q[:, 1:] + Q[:, :-1])
    hrh = 0.5 * (Hr[:, 1:] + Hr[:, :-1]); hsh = 0.5 * (Hsg[:, 1:] + Hsg[:, :-1]); kh = 0.5 * (Kg[:, 1:] + Kg[:, :-1])
    Hl, Hrr = H[:, :-1], H[:, 1:]; Rl, Rr = Hr[:, :-1], Hr[:, 1:]; Kl, Kr = Kg[:, :-1], Kg[:, 1:]
    Xh = 0.5 * ((Hrr * Rr - 0.5 * Hrr * Hrr) + (Hl * Rl - 0.5 * Hl * Hl))
    srch = (0.25 * (Kr + Kl) * (Hrr + Hl) * (Rr - Rl) + (Kr - Kl) * Xh) / dxc
    # P6 (study3/phase, BRIEF3 4.1/4.6): mass factor m = sqrt(Hs); force (h/m) d[m K (h - h_ref)]/dx adds
    # h K (h - h_ref) d(ln m)/dx to the force, i.e. -h K (h - h_ref) d(ln m)/dx to the source. Zero where Hs = 1.
    lm = 0.5 * torch.log(Hsg)
    srch = srch - kh * Hm * (Hm - hrh) * (lm[:, 1:] - lm[:, :-1]) / dxc
    hs = Hm - 0.5 * r * (Q[:, 1:] - Q[:, :-1])
    qs = Qm - 0.5 * r * (F2[:, 1:] - F2[:, :-1]) + 0.5 * dtc * (srch - (Qm - Hm * Jc / hsh) / tc)
    F2s = qs * qs / hs + 0.5 * kh * hs * hs
    hn = h - r * (qs[:, 1:] - qs[:, :-1])
    a_, b_ = hs[:, :-1], hs[:, 1:]; ra, rb = hrh[:, :-1], hrh[:, 1:]; ka, kb = kh[:, :-1], kh[:, 1:]
    Xf = 0.5 * ((b_ * rb - 0.5 * b_ * b_) + (a_ * ra - 0.5 * a_ * a_))
    srcf = (0.25 * (kb + ka) * (b_ + a_) * (rb - ra) + (kb - ka) * Xf) / dxc
    qsm = 0.5 * (qs[:, 1:] + qs[:, :-1]); hsm = 0.5 * (a_ + b_)
    lmh = 0.5 * (lm[:, 1:] + lm[:, :-1])                                     # P6 mass factor (see above)
    srcf = srcf - 0.5 * (ka + kb) * hsm * (hsm - 0.5 * (ra + rb)) * (lmh[:, 1:] - lmh[:, :-1]) / dxc
    qn = q - r * (F2s[:, 1:] - F2s[:, :-1]) + dtc * (srcf - (qsm - hsm * Jc / Hs) / tc)
    if vis is not None:
        qn = _visc(hn, qn, H0, J, dxc, dtc, *vis)
    return hn, qn


PSTEPS = {"LF": step_LFp, "RM": step_RMp}


def slot_env(xs, span, edge):
    """07-31's duty window: raised-cosine edges of `edge`, plateau, off after `span` (xs = time inside the slot)."""
    e = torch.where(xs < edge, 0.5 * (1 - torch.cos(math.pi * xs / edge)),
                    torch.where(xs > span - edge, 0.5 * (1 - torch.cos(math.pi * (span - xs) / edge)), torch.ones_like(xs)))
    return torch.where((xs >= 0) & (xs < span), e, torch.zeros_like(xs))


# ---------------- batched engine ----------------
class PEngine:
    """rows: list of dicts:
      spec (pcell), J, tau (model units, default TAU), p (pump depth), php (deg), follow (0/1), a_src (clamp pump),
      gate: None (CW pump) or dict(slot, duty, edge, off (time offset of this row's clock), on_from, on_until)
      sig: None or dict(kind 'cw'|'bits'|'burst', amp, ph (deg), bits [+-1/0], t0 (burst start), gated (bool: input
           under the pump's window), slot/duty/edge/off for bits when the pump is CW)
      noise: None or dict(amp (rms of the complex envelope = amplitude of the equivalent tone), fc, bw, ntone, seed)
      init: None or amplitude of an initial sin(pi x / 2L) density perturbation (seed)
      links: [(src_row, gain, delay_steps)]
      vis: None or (nu0, tau_ee)
    All rows must have the same number of grid cells."""

    def __init__(self, rows, scheme="LF", ncell=240, dev="cuda", dtype=torch.float32, sample=0.04):
        self.rows = rows; self.scheme = scheme; self.step = PSTEPS[scheme]
        self.dev = dev; self.dt_ = dtype
        B = len(rows); self.B = B
        gps = [grid_profile(r["spec"], n_of(r["spec"], ncell)) for r in rows]
        n = gps[0][5]
        assert all(g[5] == n for g in gps), "all rows need the same number of grid cells"
        self.n = n
        Hs = np.zeros((B, n)); Kk = np.zeros((B, n)); P = np.zeros((B, n)); P0 = np.zeros(B)
        hs0 = np.zeros(B); K0 = np.zeros(B); dx = np.zeros(B); dt = np.zeros(B); m = np.zeros(B, int)
        for i, (r, g) in enumerate(zip(rows, gps)):
            sp = r["spec"]
            Hs[i] = g[0]; Kk[i] = g[1]; hs0[i] = g[2]; K0[i] = g[3]; dx[i] = g[4]
            x = (np.arange(n) + 0.5) * g[4]
            P[i] = pump_P(sp, x); P0[i] = float(pump_P(sp, np.array([0.0]))[0])
            d0 = dt_of(g[4], r["J"], g[0], g[1], sp.get("dtrule", "loc"))
            if r.get("vis"):
                d0 = min(d0, 0.5 * r["vis"][1])
            m[i] = int(math.ceil(TP / d0))
            dt[i] = TP / m[i]
        self.m = m
        T = lambda a: torch.tensor(np.asarray(a, dtype=float), dtype=dtype, device=dev)
        T64 = lambda a: torch.tensor(np.asarray(a, dtype=float), dtype=torch.float64, device=dev)
        self.T, self.T64 = T, T64
        p = np.array([r.get("p", 0.0) for r in rows])
        self.Hs = T(Hs); self.K = T(Kk); self.hs0 = T(hs0); self.K0 = T(K0); self.dx = T(dx); self.dt = T(dt)
        self.dt64 = T64(dt)
        self.PA = T(Hs * P * p[:, None])                 # pump amplitude profile (density units)
        self.PA0 = T(hs0 * P0 * p)
        self.fol = T([r.get("follow", 1.0) for r in rows])
        self.asrc = T([r.get("a_src", 0.0) for r in rows])
        self.J = T([r["J"] for r in rows]); self.tau = T([r.get("tau", TAU) for r in rows])
        self.php = T64(np.radians([r.get("php", 0.0) for r in rows]))
        # pump gate
        gt = [r.get("gate") for r in rows]
        self.g_on = T64([1.0 if g else 0.0 for g in gt])
        self.g_slot = T64([g["slot"] if g else 1.0 for g in gt]); self.g_span = T64([g["slot"] * g.get("duty", 0.8) if g else 1.0 for g in gt])
        self.g_edge = T64([g.get("edge", 4.0) if g else 1.0 for g in gt]); self.g_off = T64([g.get("off", 0.0) if g else 0.0 for g in gt])
        self.g_from = T64([g.get("on_from", -1e9) if g else -1e9 for g in gt]); self.g_until = T64([g.get("on_until", 1e18) if g else 1e18 for g in gt])
        # signal
        sg = [r.get("sig") for r in rows]
        kind = {None: 0, "cw": 1, "bits": 2, "burst": 3}
        sk = [kind[s["kind"]] if s else 0 for s in sg]
        self.any_cw, self.any_bits, self.any_burst = (1 in sk), (2 in sk), (3 in sk)
        self.any_sig = any(k_ > 0 for k_ in sk)
        self.any_gate = any(bool(g) for g in gt)
        self.any_asrc = any(r.get("a_src", 0.0) != 0 for r in rows)
        self.s_kind = torch.tensor(sk, device=dev)
        self.s_amp = T64([s.get("amp", 0.0) if s else 0.0 for s in sg]); self.s_ph = T64(np.radians([s.get("ph", 0.0) if s else 0.0 for s in sg]))
        self.s_t0 = T64([s.get("t0", 0.0) if s else 0.0 for s in sg])
        self.s_Tb = T64([s.get("Tb", 12.0 / UT_PS) if s else 1.0 for s in sg])
        self.s_gated = T64([1.0 if (s and s.get("gated", False)) else 0.0 for s in sg])
        nb = max([len(s.get("bits", [])) for s in sg if s] + [1])
        bits = np.zeros((B, nb + 1)); bitsq = np.zeros((B, nb + 1))
        for i, s in enumerate(sg):
            if s and s.get("bits") is not None:
                bits[i, :len(s["bits"])] = s["bits"]
            if s and s.get("bitsq") is not None:          # quadrature part: per-slot complex input b + i bq
                bitsq[i, :len(s["bitsq"])] = s["bitsq"]
        self.bits = T64(bits); self.bitsq = T64(bitsq); self.nb = nb
        self.has_q = bool(np.any(bitsq != 0))
        self.s_slot = T64([s.get("slot", gt[i]["slot"] if gt[i] else 58.58) if s else 58.58 for i, s in enumerate(sg)])
        self.s_span = T64([s.get("duty", 0.8) * s.get("slot", gt[i]["slot"] if gt[i] else 58.58) if s else 1.0 for i, s in enumerate(sg)])
        self.s_edge = T64([s.get("edge", 4.0) if s else 1.0 for s in sg])
        self.s_off = T64([s.get("off", (gt[i] or {}).get("off", 0.0)) if s else 0.0 for i, s in enumerate(sg)])
        # noise: tones
        nz = [r.get("noise") for r in rows]
        nt = max([z.get("ntone", 64) for z in nz if z] + [1])
        A = np.zeros((B, nt)); Fq = np.zeros((B, nt)); Ph = np.zeros((B, nt))
        for i, z in enumerate(nz):
            if z:
                rng = np.random.default_rng(z.get("seed", 1))
                k = z.get("ntone", 64)
                f = z.get("fc", F0) + z.get("bw", 0.2 * F0) * (np.arange(k) + rng.random(k)) / k - 0.5 * z.get("bw", 0.2 * F0)
                Fq[i, :k] = f; Ph[i, :k] = rng.random(k) * 2 * math.pi
                A[i, :k] = z["amp"] / math.sqrt(k)
        self.has_noise = bool(np.any(A != 0))
        self.nz_A = T64(A); self.nz_W = T64(2 * math.pi * Fq); self.nz_P = T64(Ph)
        # links
        lk = [r.get("links", []) for r in rows]
        self.has_links = any(len(l) for l in lk)
        if self.has_links:
            L = max(len(l) for l in lk)
            src = np.zeros((B, L), int); gn = np.zeros((B, L)); dl = np.zeros((B, L), int)
            for i, l in enumerate(lk):
                for j, (s, g, d) in enumerate(l):
                    src[i, j] = s; gn[i, j] = g; dl[i, j] = d
                    assert m[s] == m[i], "linked rows need the same time step"
            self.l_src = torch.tensor(src, device=dev); self.l_g = T(gn); self.l_d = torch.tensor(dl, device=dev)
            self.Kmean = int(round(2.0 / F0 / float(dt.max())))
            self.Lbuf = int(dl.max()) + self.Kmean + 2
        # viscosity
        vs = [r.get("vis") for r in rows]
        self.has_vis = any(v is not None for v in vs)
        if self.has_vis:
            self.nu0 = T([v[0] if v else 0.0 for v in vs]); self.tee = T([v[1] if v else 1.0 for v in vs])
        self.init = np.array([r.get("init", 0.0) or 0.0 for r in rows])
        self.sample = sample

    # ---- per-step drives ----
    def pump_env(self, t):
        xs = t - self.g_off
        k = torch.floor(xs / self.g_slot)
        e = slot_env(xs - k * self.g_slot, self.g_span, self.g_edge)
        e = torch.where((t >= self.g_from) & (t < self.g_until), e, torch.zeros_like(e))
        return torch.where(self.g_on > 0, e, torch.ones_like(e))

    def signal(self, t, Ep):
        """only the parts some row uses are computed (same values as computing all of them)."""
        w = W0
        s = torch.zeros_like(t)
        if not self.any_sig:
            if self.has_noise:
                s = s + (self.nz_A * torch.sin(self.nz_W * t[:, None] + self.nz_P)).sum(1)
            return s
        car = self.s_amp * torch.sin(w * t + self.s_ph)
        env = torch.zeros_like(t)
        if self.any_cw:
            env = torch.where(self.s_kind == 1, torch.ones_like(t), env)
        if self.any_bits:
            # bits: slot index on the signal's own clock (= the pump's clock when gated)
            xs = t - self.s_off
            k = torch.clamp(torch.floor(xs / self.s_slot), 0, self.nb).long()
            b = torch.gather(self.bits, 1, k[:, None])[:, 0]
            b = torch.where(xs < 0, torch.zeros_like(b), b)
            ew = slot_env(xs - k.to(t.dtype) * self.s_slot, self.s_span, self.s_edge)
            e2 = b * torch.where(self.s_gated > 0, Ep, ew)
            env = torch.where(self.s_kind == 2, e2, env)
        if self.any_burst:
            # single burst (12-ps raised-cosine '1' of the record) starting at t0
            tb = t - self.s_t0; Tr = 2.0 / UT_PS
            e3 = torch.where(tb < Tr, 0.5 * (1 - torch.cos(math.pi * tb / Tr)),
                             torch.where(tb > self.s_Tb - Tr, 0.5 * (1 - torch.cos(math.pi * (self.s_Tb - tb) / Tr)), torch.ones_like(tb)))
            e3 = torch.where((tb >= 0) & (tb <= self.s_Tb), e3, torch.zeros_like(tb))
            env = torch.where(self.s_kind == 3, e3, env)
        s = car * env
        if self.has_q and self.any_bits:
            # quadrature bits: s_amp cos(w t + ph) bq under the same window; with b + i bq the per-slot input is
            # Im((b + i bq) s_amp e^{i(w t + ph)}) = s_amp (b sin + bq cos)
            bq = torch.gather(self.bitsq, 1, k[:, None])[:, 0]
            bq = torch.where(xs < 0, torch.zeros_like(bq), bq)
            eq = bq * torch.where(self.s_gated > 0, Ep, ew)
            s = s + torch.where(self.s_kind == 2, self.s_amp * torch.cos(w * t + self.s_ph) * eq, torch.zeros_like(t))
        if self.has_noise:
            s = s + (self.nz_A * torch.sin(self.nz_W * t[:, None] + self.nz_P)).sum(1)
        return s

    def _one(self):
        t = self.t
        th = t + 0.5 * self.dt64 if self.scheme == "RM" else t
        if self.any_gate:
            Ep = self.pump_env(th)
            sp = Ep * torch.sin(2 * W0 * th + self.php)
        else:
            Ep = None
            sp = torch.sin(2 * W0 * th + self.php)
        spd = sp.to(self.dt_)
        dR = self.PA * spd[:, None]
        dr0 = self.PA0 * spd
        if self.scheme == "RM":
            if self.any_gate:
                Ep0 = self.pump_env(t)
                sp0 = Ep0 * torch.sin(2 * W0 * t + self.php)
            else:
                Ep0 = None
                sp0 = torch.sin(2 * W0 * t + self.php)
        else:
            Ep0, sp0 = Ep, sp
        s = self.signal(t, Ep0 if Ep0 is not None else torch.ones_like(t))
        if self.any_asrc:
            s = s + self.asrc.double() * sp0
        s = s.to(self.dt_)
        if self.has_links:
            # link input from the drain history (true running mean removed), delayed by l_d steps (0: last step's)
            idx = (self.ptr - 1 - self.l_d) % self.Lbuf                      # (B, L)
            xv = self.xh[self.l_src, idx]                                    # (B, L)
            s = s + (self.l_g * xv).sum(1)
        H0 = self.hs0 + self.fol * self.PA0 * sp0.to(self.dt_) + s
        vis = (self.Pf, self.nu0, self.tee) if self.has_vis else None
        hn, qn = self.step(self.h, self.q, self.Hs, self.hs0, dR, dr0, self.K, self.K0, self.J, H0, self.dx, self.dt, self.tau, vis)
        self.h.copy_(hn); self.q.copy_(qn); self.t.add_(self.dt64)
        u = qn / hn
        self.blk_um.copy_(torch.maximum(self.blk_um, u.abs().amax(1)))
        if self.has_links:
            dh = hn[:, -1] - self.Hs[:, -1]
            io = ((self.ptr - self.Kmean) % self.Lbuf).expand(self.B)[:, None]
            old = torch.gather(self.hh, 1, io)[:, 0]
            self.rsum.add_(dh - old)
            pi = (self.ptr % self.Lbuf).expand(self.B)[:, None]
            self.hh.scatter_(1, pi, dh[:, None])
            self.xh.scatter_(1, pi, (dh - self.rsum / self.Kmean)[:, None])
            self.ptr.add_(1)

    def _block(self):
        for _ in range(self.dec):
            self._one()
        # heat accumulator (late window): spatial mean of h u^2, sampled once per block (dec steps)
        on = (self.t >= self.late_from).double()
        uu = self.q / self.h
        self.hu2.add_(on * self.dt64 * self.dec * (self.h * uu * uu).mean(1).double())
        self.tl.add_(on * self.dt64 * self.dec)
        fin = torch.isfinite(self.h).all(1) & torch.isfinite(self.q).all(1) & (self.h.amin(1) > 1e-6)
        self.bad.copy_(self.bad | ~fin)
        self.h.copy_(torch.where(fin[:, None], self.h, self.Hs))
        self.q.copy_(torch.where(fin[:, None], self.q, self.J[:, None].expand(self.B, self.n)))
        um = self.blk_um.double()
        self.umax.copy_(torch.maximum(self.umax, um))
        late = self.t >= self.late_from
        self.umax_late.copy_(torch.where(late, torch.maximum(self.umax_late, um), self.umax_late))
        self.rec_um.copy_(um)
        self.blk_um.zero_()
        self.rec_dh.copy_(self.h[:, -1] - self.Hs[:, -1])
        self.rec_du.copy_(self.q[:, -1] / self.h[:, -1] - self.J / self.Hs[:, -1])

    def run(self, Tend, rec_from=0.0, late_from=None, graph=None, state=None, keep_state=False, rec_um=False):
        """advance every row by the same number of steps (row times differ slightly: each row has its own dt)."""
        B, n, dev = self.B, self.n, self.dev
        self.dec = dec = max(1, int(round(self.sample / float(self.dt64.max()))))
        self.t = torch.zeros(B, dtype=torch.float64, device=dev)
        if state is None:
            self.h = self.Hs.clone(); self.q = self.J[:, None].expand(B, n).clone()
            if np.any(self.init != 0):
                x = (torch.arange(n, dtype=self.dt_, device=dev)[None, :] + 0.5) / n
                self.h = self.h + self.T(self.init)[:, None] * torch.sin(math.pi * x / 2)
        else:
            self.h = state[0].clone().to(self.dt_); self.q = state[1].clone().to(self.dt_)
            self.t = state[2].clone()
        self.late_from = self.T64(np.full(B, Tend if late_from is None else late_from) if np.isscalar(late_from) or late_from is None else late_from)
        self.umax = torch.zeros(B, dtype=torch.float64, device=dev); self.umax_late = torch.zeros_like(self.umax)
        self.blk_um = torch.zeros(B, dtype=self.dt_, device=dev)
        self.bad = torch.zeros(B, dtype=torch.bool, device=dev)
        self.rec_dh = torch.zeros(B, dtype=self.dt_, device=dev); self.rec_du = torch.zeros_like(self.rec_dh)
        self.rec_um = torch.zeros(B, dtype=torch.float64, device=dev)
        self.hu2 = torch.zeros(B, dtype=torch.float64, device=dev); self.tl = torch.zeros(B, dtype=torch.float64, device=dev)
        if self.has_vis:
            self.Pf = torch.zeros(B, n + 1, dtype=self.dt_, device=dev)
        if self.has_links:
            self.hh = torch.zeros(B, self.Lbuf, dtype=self.dt_, device=dev)
            self.xh = torch.zeros(B, self.Lbuf, dtype=self.dt_, device=dev)
            self.rsum = torch.zeros(B, dtype=self.dt_, device=dev)
            self.ptr = torch.zeros((), dtype=torch.long, device=dev)
        nsteps = int(math.ceil(Tend / float(self.dt64.min())))
        nblk = int(math.ceil(nsteps / dec))
        use_graph = (dev == "cuda") if graph is None else graph
        if use_graph:
            names = ["h", "q", "t", "umax", "umax_late", "blk_um", "bad", "rec_dh", "rec_du", "rec_um", "hu2", "tl"] + \
                    (["Pf"] if self.has_vis else []) + (["hh", "xh", "rsum", "ptr"] if self.has_links else [])
            save = {k: getattr(self, k).clone() for k in names}
            s = torch.cuda.Stream(); s.wait_stream(torch.cuda.current_stream())
            with torch.cuda.stream(s):
                self._block()
            torch.cuda.current_stream().wait_stream(s)
            for k in names:
                getattr(self, k).copy_(save[k])
            gr = torch.cuda.CUDAGraph()
            with torch.cuda.graph(gr):
                self._block()
            stepf = gr.replay
        else:
            stepf = self._block
        kb0 = int(math.floor(rec_from / (float(self.dt64.max()) * dec)))
        R1, R2, R3, Tt = [], [], [], []
        import time as _time
        _t0 = _time.time(); _np = max(1, nblk // 10)
        for kb in range(nblk):
            stepf()
            if nblk > 2000 and kb % _np == _np - 1:
                print("   [run %3.0f %%, %.0f s]" % (100.0 * (kb + 1) / nblk, _time.time() - _t0), flush=True)
            if kb >= kb0:
                R1.append(self.rec_dh.double().clone()); R2.append(self.rec_du.double().clone()); Tt.append(self.t.clone())
                if rec_um:
                    R3.append(self.rec_um.clone())
        st_ = lambda L: torch.stack(L, 1).cpu().numpy() if L else np.zeros((B, 0))
        out = dict(t=st_(Tt), dh=st_(R1), du=st_(R2),
                   umax=self.umax.cpu().numpy(), umax_late=self.umax_late.cpu().numpy(), bad=self.bad.cpu().numpy(),
                   hu2=(self.hu2 / torch.clamp(self.tl, min=1e-30)).double().cpu().numpy(), dec=dec, m=self.m,
                   tend=self.t.cpu().numpy())
        if rec_um:
            out["um"] = st_(R3)
        if keep_state:
            out["state"] = (self.h.clone(), self.q.clone(), self.t.clone())
        return out


# ---------------- analysis ----------------
def fitZ(t, y, t0, t1, nh=4, w=W0):
    """least squares DC + harmonics 1..nh of w on [t0, t1); returns Z1 (y1 = Im(Z1 e^{iwt})), DC, Z2."""
    msk = (t >= t0) & (t < t1)
    tt = t[msk]
    cols = [np.ones_like(tt)]
    for k in range(1, nh + 1):
        cols += [np.sin(k * w * tt), np.cos(k * w * tt)]
    A = np.stack(cols, 1)
    c, *_ = np.linalg.lstsq(A, y[msk], rcond=None)
    return c[1] + 1j * c[2], c[0], c[3] + 1j * c[4]


def read_last(res, i, nper=20, ch="dh", nh=4, w=W0):
    t = res["t"][i]; y = res[ch][i]
    t1 = t[-1] + 1e-9; t0 = t1 - nper * 2 * math.pi / w
    return fitZ(t, y, t0, t1, nh, w)


def contrast(Zs, phis, Zpo, a_s):
    """Z(phi) - Zpo = a_s (A e^{i phi} + B e^{-i phi}); returns dict with A, B (per unit input), contrast (dB),
    amplified axis (deg, input phase mod 180), gain on the axis |A|+|B| and against the axis ||A|-|B||."""
    R = (np.asarray(Zs) - Zpo) / a_s
    ph = np.radians(phis)
    A = np.mean(R * np.exp(-1j * ph)); Bc = np.mean(R * np.exp(1j * ph))
    aA, aB = abs(A), abs(Bc)
    con = 20 * math.log10((aA + aB) / (aA - aB)) if aA > aB else float("inf")
    axis = (math.degrees(np.angle(Bc) - np.angle(A)) / 2.0) % 180.0
    resid = float(np.max(np.abs(R - (A * np.exp(1j * ph) + Bc * np.exp(-1j * ph)))) / max(aA, 1e-30))
    return dict(A=aA, B=aB, argA=math.degrees(np.angle(A)), argB=math.degrees(np.angle(Bc)), contrast=con, axis=axis,
                g_amp=aA + aB, g_deamp=abs(aA - aB), resid=resid)


def spectrum_lines(t, y, t0, t1, f=F0, pad=8, excl=0.06):
    """largest line away from the carrier (|f' - f0| > excl f0), relative to the carrier line; also the largest line
    outside the carrier and its harmonics k f0 (k = 1..6), with its frequency (in units of f0)."""
    msk = (t > t0) & (t <= t1)
    tt = t[msk]; xx = y[msk] - y[msk].mean()
    if len(xx) < 64:
        return dict(car=0.0, away=float("nan"), f_away=float("nan"), off=float("nan"), f_off=float("nan"))
    d = np.mean(np.diff(tt)); nn = len(xx) * pad
    X = np.abs(np.fft.rfft(xx * np.hanning(len(xx)), nn)); fr = np.fft.rfftfreq(nn, d)
    car = X[np.abs(fr - f) < excl * f].max()
    away = (np.abs(fr - f) > excl * f) & (fr > 0.02 * f)
    k = np.argmax(np.where(away, X, 0))
    harm = np.zeros_like(fr, bool)
    for kk in range(1, 7):
        harm |= np.abs(fr - kk * f) < excl * f
    off = (~harm) & (fr > 0.02 * f)
    k2 = np.argmax(np.where(off, X, 0))
    return dict(car=float(car), away=float(X[k] / car) if car > 0 else float("nan"), f_away=float(fr[k] / f),
                off=float(X[k2] / car) if car > 0 else float("nan"), f_off=float(fr[k2] / f))


def env_series(t, y, nper=4, w=W0):
    """carrier amplitude in consecutive windows of nper carrier periods: (centres, |Z1|)."""
    T = nper * 2 * math.pi / w
    t0 = t[0]; out_t, out_a = [], []
    while t0 + T <= t[-1] + 1e-9:
        Z, _, _ = fitZ(t, y, t0, t0 + T, 2, w)
        out_t.append(t0 + 0.5 * T); out_a.append(abs(Z))
        t0 += T
    return np.array(out_t), np.array(out_a)


def growth(t, y, ta, tb, nper=4):
    """growth rate (per model time unit) of the carrier amplitude on [ta, tb] by a log-linear fit of windowed |Z1|."""
    tc, a = env_series(t, y, nper)
    m = (tc >= ta) & (tc <= tb) & (a > 0)
    if m.sum() < 3:
        return float("nan")
    return float(np.polyfit(tc[m], np.log(a[m]), 1)[0])


def heat_kWcm2(hu2, tau_ps, n_cm2=1e12):
    """Drude heat n e <h u^2> s0^2 / mobility, mobility from tau (brief: 0.0117 ps per 1000 cm2/Vs)."""
    mob = tau_ps / 0.0117 * 1000.0 * 1e-4         # m^2/Vs
    return n_cm2 * 1e4 * 1.602176634e-19 * hu2 * S0 ** 2 / mob * 1e-7


def mA_um(J):
    return J * 1e16 * 1.602176634e-19 * S0 * 1e3 * 1e-6


# ---------------- Floquet multipliers of the pump-period map (float64) ----------------
def _tpmap(r, scheme, ncell, dev, H, Q, t0, mm):
    """One pump period of the engine (no signal, no noise) from the states H, Q (B x n) at time t0; float64."""
    B = H.shape[0]
    e2 = PEngine([dict(r) for _ in range(B)], scheme, ncell, dev, torch.float64, sample=TP)
    e2.dec = mm
    e2.t = t0.reshape(-1)[:1].expand(B).clone(); e2.h = H.clone(); e2.q = Q.clone()
    e2.late_from = torch.full((B,), 1e18, dtype=torch.float64, device=dev)
    e2.umax = torch.zeros(B, dtype=torch.float64, device=dev); e2.umax_late = torch.zeros_like(e2.umax)
    e2.blk_um = torch.zeros(B, dtype=torch.float64, device=dev); e2.bad = torch.zeros(B, dtype=torch.bool, device=dev)
    e2.rec_dh = torch.zeros(B, dtype=torch.float64, device=dev); e2.rec_du = torch.zeros_like(e2.rec_dh)
    e2.rec_um = torch.zeros(B, dtype=torch.float64, device=dev)
    e2.hu2 = torch.zeros(B, dtype=torch.float64, device=dev); e2.tl = torch.zeros_like(e2.hu2)
    if e2.has_vis:
        e2.Pf = torch.zeros(B, e2.n + 1, dtype=torch.float64, device=dev)
    for _ in range(mm):
        e2._one()
    return torch.cat([e2.h, e2.q], 1)


def monodromy(eng_rows, scheme, ncell=240, dev="cuda", Tsettle=600.0, eps=1e-7, nlead=6, settle_dev=None, newton=True):
    """For each row (pump CW, no signal): settle for ~Tsettle (an integer number of pump periods); then, with
    newton=True, converge onto the pump-periodic orbit by chord-Newton steps on the period map (the settled state still
    carries the switch-on transient, which near onset barely decays and biases a Jacobian taken there at first order);
    then the period map's Jacobian by central differences (2 x 2n perturbed copies, one pump period) on that orbit, and
    its leading eigenvalues. Returns per row: list of (|mu|, angle deg) of the nlead largest, the multiplier nearest
    180 deg among the five largest, and the orbit residuals |F(U) - U|max (settled, then after each Newton step).
    (Viscous rows: the stress state is not part of the map here - do not use for viscous cases.)"""
    out = []
    for r in eng_rows:
        r = dict(r); r["sig"] = None; r["noise"] = None; r["links"] = []
        e = PEngine([r], scheme, ncell, settle_dev or dev, torch.float64, sample=TP)
        mm = int(e.m[0])
        nper = int(math.ceil(Tsettle / TP))
        res = e.run(nper * TP - 1e-9, rec_from=1e9, keep_state=True)
        h0, q0, t0 = [x.to(dev) for x in res["state"]]
        n = e.n
        U = torch.cat([h0[0], q0[0]])
        Np = 2 * n
        I = torch.eye(Np, dtype=torch.float64, device=dev)
        Fm = lambda Ub: _tpmap(r, scheme, ncell, dev, Ub[:, :n].contiguous(), Ub[:, n:].contiguous(), t0, mm)

        def jac(U):
            R = Fm(torch.cat([U[None, :] + eps * I, U[None, :] - eps * I, U[None, :]], 0))
            return ((R[:Np] - R[Np:2 * Np]) / (2 * eps)).T, R[2 * Np]
        Jm, FU = jac(U)
        resid = [float((FU - U).abs().max())]
        if newton:
            A = Jm - I
            for it in range(6):
                U = U - torch.linalg.solve(A, (FU - U)[:, None])[:, 0]
                FU = Fm(U[None, :])[0]
                resid.append(float((FU - U).abs().max()))
                if resid[-1] < 1e-12:
                    break
            Jm, FU = jac(U)
            resid.append(float((FU - U).abs().max()))
        mu = torch.linalg.eigvals(Jm.cpu()).numpy()
        o = np.argsort(-np.abs(mu))
        lead = [(float(abs(mu[j])), float(np.degrees(np.angle(mu[j])))) for j in o[:nlead]]
        top = [mu[j] for j in o[:5]]
        k = int(np.argmin([abs(abs(np.angle(z)) - math.pi) for z in top]))
        out.append(dict(lead=lead, mu180=(float(abs(top[k])), float(np.degrees(np.angle(top[k])))), m=mm, resid=resid))
    return out


def grid_eigs(spec, J, ncell, scheme, tau=TAU, dev="cpu"):
    """map_lin's fixed point and Jacobian (c_core, unchanged in substance; dt made commensurate with the pump period as
    in the engine), returning ALL physical eigenvalues lambda (per model time unit, |Im| in (0.3, 30)) sorted by Re."""
    st = STEPS[scheme]
    N = n_of(spec, ncell)
    href_np, K_np, hr0, K0, dx, n = grid_profile(spec, N)
    d0 = dt_of(dx, J, href_np, K_np, spec.get("dtrule", "loc"))
    dt = TP / math.ceil(TP / d0)
    f64 = torch.float64
    T = lambda a: torch.tensor(np.asarray(a, float), dtype=f64, device=dev)
    href = T(href_np)[None, :]; Kt = T(K_np)[None, :]
    hr0t = T([hr0]); K0t = T([K0]); dxt = T([dx]); dtt = T([dt]); Jt = T([J]); taut = T([tau])

    def phi(Ub):
        M = Ub.shape[0]
        hn, qn = st(Ub[:, :n], Ub[:, n:], href.expand(M, -1), hr0t.expand(M), Kt.expand(M, -1), K0t.expand(M),
                    Jt.expand(M), torch.zeros(M, dtype=f64, device=dev), dxt.expand(M), dtt.expand(M), taut.expand(M))
        return torch.cat([hn, qn], 1)
    idx = torch.arange(2 * n); icell = idx % n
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
    for it in range(30):
        G = phi(U0)[0] - U0[0]
        if float(G.abs().max()) < 1e-13:
            break
        U0 = U0 + torch.linalg.solve(jac(U0) - I, -G[:, None])[:, 0][None, :]
    mu = torch.linalg.eigvals(jac(U0)).numpy()
    lam = np.log(mu.astype(complex)) / dt
    lam = lam[(np.abs(lam.imag) < 30.0) & (np.abs(lam.imag) > 0.3)]
    lam = lam[lam.imag > 0]
    return lam[np.argsort(-lam.real)], float((U0[0, n:] / U0[0, :n]).abs().max())


def grid_sig(spec, J, ncell, scheme, tau=TAU):
    """(sigma_any, omega_any, sigma_fund, omega_fund) on the grid; fundamental = the least damped mode within 40 % of
    the carrier (the cells are redesigned onto it)."""
    lam, um = grid_eigs(spec, J, ncell, scheme, tau)
    near = np.where(np.abs(lam.imag - W0) < 0.4 * W0)[0]
    k = int(near[0]) if len(near) else int(np.argmin(lam.imag))
    return float(lam[0].real), float(lam[0].imag), float(lam[k].real), float(lam[k].imag)


def mu_to_ps(mu):
    """memory time (ps) of a multiplier per pump period."""
    return -TP * UT_PS / math.log(mu) if 0 < mu < 1 else float("inf")
