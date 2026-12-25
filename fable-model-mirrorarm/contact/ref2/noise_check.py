# -*- coding: utf-8 -*-
"""R1: is common/noise_sizes.json right?  Own calculation (reference subagent, second part, 23 December 2026).

Imports nothing from lin_cell.py, noise_fdt.py or noise_equi.py.  Two own programs:

 A  FREQUENCY.  The linear cell at rest as two first-order equations in x, integrated through the cell with a fourth-order Runge-Kutta method (fixed steps, fine at the density step):
       w = q/h_s,   F = h_s K eta - P       (eta = h - h_ref; both are continuous where K jumps, because h_s is smooth there)
       w' = P/(nu^ h_s),    F' = -(s + 1/tau) h_s w + (h_s'/2) K eta  [+ (h_s'/(2 h_s)) P for the passive form of the stress]
       eta = -(P/nu^ + h_s' w)/s - a,       P (1 + h_s K/(nu^ s)) = -F - h_s K h_s' w/s - h_s K a,        nu^ = nu0/(1 + s tau_ee)
    sigma_T: noise of the wave at the drain from the fluctuation-dissipation theorem, contact holds the whole pressure, passive stress, 353 K, 1 um.
    k_lin:   answer to Part VI's source noise, contact as the density form has it ('half'), stress as Part VI writes it.
 B  TIME (only sigma_T).  Grid of cells, every degree of freedom holds k T/2, correlation function as a closed sum over the eigenvalues; the wave part of the density at the wall by one
    more state (a filter), so no theorem about impedances and no frequency integral.  Three grids, continued to step zero.

The read: phasor over one carrier period; weight sinc^2(x - 1) + sinc^2(x + 1), x = f/f0."""
import json
import math
import os
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
COMMON = os.path.join(HERE, "..", "common")
# Table A1 of Part VI, lengths of Table A2 (nm), units
f0, tau, nu0, tee, LU = 0.247350, 3.4359, 0.01544, 0.3356, 576.62
qe, eps0, hbar, kB, vF = 1.602176634e-19, 8.8541878128e-12, 1.054571817e-34, 1.380649e-23, 1.0e6
kF = math.sqrt(math.pi * 1e16)
om0, T0 = 2 * math.pi * f0, 1 / f0
b0, b1, Len = 136.056 / LU, 221.346 / LU, 357.402 / LU
edge = 10.0 / LU / (2 * math.atanh(0.8))
SU = LU * 1e-9 / (f0 * 1e-12)
mstar = hbar * kF / vF
theta = kB * 353.0 / (1e16 * LU * 1e-9 * 1e-6 * mstar * SU ** 2)
Zunit = mstar * SU / (qe ** 2 * 1e16) * 1e6                              # ohm um; the plan uses 169.75
gd = lambda d: 2 * qe ** 2 * kF * d * 1e-9 / (math.pi * eps0 * 3.32 * hbar * vF)
gS, gG, g10 = gd(2.5), gd(1 / (1 / 5 + 1 / 10)), gd(10.0)
c2 = lambda g: (1 + g) ** 2 / (1 + 2 * g)


def hs_(x, sig):
    t = np.tanh((x - b0) / edge)
    return 1 + 0.5 * sig * (1 - t), -0.5 * sig * (1 - t * t) / edge


def K_(h, g1):
    return c2(g1 * np.sqrt(h)) / c2(g10) / h


def through(sig, s, passive, n=(700, 900, 260, 500)):
    """w, F at x = 0 for three starts at x = L: (w, F, a) = (1, 0, 0), (0, 1, 0), (0, 0, 1); s: array of complex frequencies"""
    nuh = nu0 / (1 + s * tee)
    Y = np.zeros((2, 3, len(s)), complex)
    Y[0, 0], Y[1, 1] = 1, 1
    a = np.array([0, 0, 1.0])[:, None]

    def rhs(x, Y, g1):
        h, hx = hs_(x, sig)
        K = K_(h, g1)
        P = (-Y[1] - h * K * hx * Y[0] / s - h * K * a) / (1 + h * K / (nuh * s))
        eta = -(P / nuh + hx * Y[0]) / s - a
        return np.array([P / (nuh * h), -(s + 1 / tau) * h * Y[0] + 0.5 * hx * K * eta + (0.5 * hx / h * P if passive else 0)])

    # from the drain end to the source end; the stretch around the density step (12 edge widths to both sides) gets its own steps
    lo, hi = b0 - 12 * edge, b0 + 12 * edge
    parts = [(Len, b1, gS, n[0]), (b1, hi, gG, n[2] if hi < b1 else 1), (min(hi, b1), b0, gG, n[1]), (b0, lo, gS, n[1]), (lo, 0.0, gS, n[3])]
    for xa, xb, g1, m in parts:
        d = (xb - xa) / m
        for i in range(m):
            x = xa + i * d
            k1 = rhs(x, Y, g1)
            k2 = rhs(x + d / 2, Y + d / 2 * k1, g1)
            k3 = rhs(x + d / 2, Y + d / 2 * k2, g1)
            k4 = rhs(x + d, Y + d * k3, g1)
            Y = Y + d / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
    return Y, nuh


def ends(sig, s, passive, n=(700, 900, 260, 500)):
    Y, nuh = through(sig, s, passive, n)
    a = np.array([0, 0, 1.0])[:, None]

    def at(w, F, x, g1):
        h, hx = hs_(x, sig)
        K = K_(h, g1)
        P = (-F - h * K * hx * w / s - h * K * a) / (1 + h * K / (nuh * s))
        return -(P / nuh + hx * w) / s - a, P, h, K

    e0 = at(Y[0], Y[1], 0.0, gS)
    wL, FL = np.array([1, 0, 0.0])[:, None] + 0 * s, np.array([0, 1, 0.0])[:, None] + 0 * s
    eL = at(wL, FL, Len, gS)
    return dict(w0=Y[0], eta0=e0[0], P0=e0[1], h0=float(e0[2]), K0=float(e0[3]), etaL=eL[0], PL=eL[1], hL=float(eL[2]), KL=float(eL[3]), s=s, nuh=nuh)


def answers(o, Zs, share, drive):
    """drive 'n': unit noise in the density asked for at x = 0, no current at the drain end;  'I': unit current pushed into the drain end;  'a': unit clock through the top gate"""
    m0, mL = math.sqrt(o["h0"]), math.sqrt(o["hL"])
    wL, aa = {"n": (0.0, 0.0), "I": (-1.0 / o["hL"], 0.0), "a": (0.0, 1.0)}[drive]
    rhs = m0 * o["K0"] if drive == "n" else 0.0
    c = m0 * o["K0"] * o["eta0"] - share * m0 / o["h0"] * o["P0"] + Zs * o["h0"] * o["w0"]        # contact law, one row per start
    F = (rhs - c[0] * wL - c[2] * aa) / c[1]
    etaL = o["etaL"][0] * wL + o["etaL"][1] * F + o["etaL"][2] * aa
    PL = o["PL"][0] * wL + o["PL"][1] * F + o["PL"][2] * aa
    return etaL, mL * o["KL"] * etaL - mL / o["hL"] * PL


wr = lambda x: np.sinc(x - 1) ** 2 + np.sinc(x + 1) ** 2


def gl(a, b, n):
    x, w = np.polynomial.legendre.leggauss(n)
    return a + (b - a) * (x + 1) / 2, w * (b - a) / 2


def sigma_fd(sig, Rs, X=60.0):
    xs, ws = zip(*([gl(0, 0.05, 10), gl(0.05, 0.3, 14), gl(0.3, 0.7, 14)] + [gl(0.7 + 0.2 * i, 0.9 + 0.2 * i, 8) for i in range(14)] + [gl(3.5 + 0.5 * i, 4.0 + 0.5 * i, 8) for i in range(int(2 * (X - 3.5)))]))
    x, wt = np.concatenate(xs), np.concatenate(ws)
    o = ends(sig, 1j * om0 * x, True)
    out = []
    for R in Rs:
        _, V = answers(o, R / 169.75, 1.0, "I")
        S = 4 * theta * V.real / np.abs(o["KL"] + o["nuh"] * o["s"]) ** 2 * f0          # density of y_w per unit of x = f/f0
        out.append(math.sqrt(np.sum(wt * S * wr(x)) + np.mean(S[-8:]) / (math.pi ** 2 * X)))
    return np.array(out)


def k_fd(sig, Rs, share=0.5):
    x, wt = gl(0.75, 1.25, 60)
    o = ends(sig, 1j * om0 * x, False)
    return np.array([math.sqrt(np.sum(wt * np.abs(answers(o, R / 169.75, share, "n")[0]) ** 2 * wr(x))) for R in Rs])


# ---------------------------------------------------------------- B: time, equipartition
def sigma_eq(sig, R, N):
    dx = Len / N
    xc, xf = (np.arange(N) + 0.5) * dx, np.arange(N) * dx
    hc, hf = hs_(xc, sig)[0], hs_(np.arange(N + 1) * dx, sig)[0]
    kc = np.sqrt(hc) * np.where((xc > b0) & (xc < b1), K_(hc, gG), K_(hc, gS))
    mc, mf, vol = np.sqrt(hc), np.sqrt(hf), np.r_[dx / 2, np.full(N - 1, dx)]
    # energy of h, q, P per degree of freedom: 1/2 e x^2
    eh, eq, ep = kc * dx, mf[:N] / hf[:N] * vol, mc * tee / (nu0 * hc) * dx
    n = 3 * N + 1
    A = np.zeros((n, n))
    H, Q, S = np.arange(N), N + np.arange(N), 2 * N + np.arange(N)
    # the reversible part is antisymmetric in the energy: write  E dx/dt = (G - D) x  with G antisymmetric
    G = np.zeros((n, n))
    for i in range(N):                                                  # eh dh_i/dt = kc_i (q_i - q_{i+1})
        G[H[i], Q[i]] += kc[i]
        G[Q[i], H[i]] -= kc[i]
        if i < N - 1:
            G[H[i], Q[i + 1]] -= kc[i]
            G[Q[i + 1], H[i]] += kc[i]
        G[S[i], Q[i]] -= mc[i] / hf[i]                                  # ep dP_i/dt = m (q_{i+1}/h_{i+1} - q_i/h_i) - (m/(nu0 h)) dx P
        G[Q[i], S[i]] += mc[i] / hf[i]
        if i < N - 1:
            G[S[i], Q[i + 1]] += mc[i] / hf[i + 1]
            G[Q[i + 1], S[i]] -= mc[i] / hf[i + 1]
    D = np.zeros(n)
    D[Q] = eq / tau
    D[Q[0]] += R / 169.75
    D[S] = mc / (nu0 * hc) * dx
    E = np.r_[eh, eq, ep, 1.0]
    A = (G - np.diag(D)) / E[:, None]
    assert np.abs(G + G.T).max() < 1e-12
    v = np.zeros(n)
    v[H[-1]], v[S[-1]] = kc[-1], -mc[-1] / hc[-1]                       # V at the drain end
    KL = kc[-1]
    # y_w = V/(K + nu^ s):  p = nu^ s y,  y = (V - p)/K,  tee p' + p = nu0 y'   ->  r = p - beta V,  r' = -(r + beta V)/Tm
    Tm, beta = tee + nu0 / KL, nu0 / KL / (tee + nu0 / KL)
    A[-1, :] = -beta / Tm * v
    A[-1, -1] = -1 / Tm
    cy = (1 - beta) / KL * v
    cy[-1] = -1 / KL
    # covariance: theta/E for the cell; cross and own term of the filter
    n3 = 3 * N
    Sg = np.zeros((n, n))
    Sg[np.arange(n3), np.arange(n3)] = theta / E[:n3]
    A3 = A[:n3, :n3]
    cr = np.linalg.solve(A3 - np.eye(n3) / Tm, beta / Tm * (theta / E[:n3]) * v[:n3])
    Sg[:n3, -1] = Sg[-1, :n3] = cr
    Sg[-1, -1] = -beta * float(v[:n3] @ cr)
    lam, U = np.linalg.eig(A)
    r = (cy @ U) * np.linalg.solve(U, (Sg @ cy).astype(complex))
    J = 0
    for sg in (1, -1):
        z = lam + sg * 1j * om0
        J = J + 0.5 * np.sum(r * (np.exp(z * T0) - 1 - z * T0) / z ** 2)
    return math.sqrt(4 / T0 ** 2 * J.real)


if __name__ == "__main__":
    tic = time.time()
    ref = json.load(open(os.path.join(COMMON, "noise_sizes.json"), encoding="utf-8"))
    plan = json.load(open(os.path.join(COMMON, "plan_values.json"), encoding="utf-8"))["added_2026_12_23"]["noise_sizes_rule_B"]
    LEV, DEN = (-0.20, 0.40), (0.80, 1.40)
    print("unit of impedance from the constants %.3f ohm um (used 169.75); theta %.6e" % (Zunit, theta))
    # the sets, built here from their names
    sets = {}
    for name in ref["sets"]:
        a = float(name.split("law")[1]) if "law" in name else 0.0
        R = float(name.split(" ")[0])
        sets[name] = [R * d ** -a for d in DEN]
    allR = [sorted({v[b] for v in sets.values()}) for b in (0, 1)]
    sig = [dict(zip(allR[b], sigma_fd(LEV[b], allR[b]))) for b in (0, 1)]
    k = {sh: [dict(zip(allR[b], k_fd(LEV[b], allR[b], sh))) for b in (0, 1)] for sh in (0.5, 0.0, 1.0)}
    print("frequency method done, %.0f s" % (time.time() - tic), flush=True)
    both = lambda d, r: math.sqrt((d[0][r[0]] ** 2 + d[1][r[1]] ** 2) / 2)
    out, worst = {}, dict(sigma=0.0, k=0.0, ratio=0.0, R=0.0)
    print("set              R bit 0   R bit 1 | sigma_T here   file      off    | k here   file     off    | A_n/A_n(0) here   file      off     | the wall read as 'dens', 'pres'")
    s0 = both(sig, sets["0"])
    for name, r in sets.items():
        f = ref["sets"][name]
        s, kk = both(sig, r), both(k[0.5], r)
        q = {sh: s / s0 * both(k[sh], sets["0"]) / both(k[sh], r) for sh in k}
        out[name] = dict(R_bit0=r[0], R_bit1=r[1], sigma_T_1um=s, sigma_ratio=s / s0, k_lin=kk, rule_B_ratio=q[0.5], rule_B_ratio_dens=q[0.0], rule_B_ratio_pres=q[1.0],
                         off_sigma=s / f["sigma_T_1um"] - 1, off_k=kk / f["k_lin"] - 1, off_ratio=q[0.5] / f["rule_B_ratio"] - 1)
        worst = dict(sigma=max(worst["sigma"], abs(out[name]["off_sigma"])), k=max(worst["k"], abs(out[name]["off_k"])), ratio=max(worst["ratio"], abs(out[name]["off_ratio"])),
                     R=max(worst["R"], abs(r[0] - f["R_bit0"]), abs(r[1] - f["R_bit1"])))
        print("%-15s %8.3f  %8.3f | %.6f   %.6f  %+.1e | %.5f  %.5f  %+.1e | %.5f       %.5f   %+.1e | %.4f %.4f" % (
            name, r[0], r[1], s, f["sigma_T_1um"], out[name]["off_sigma"], kk, f["k_lin"], out[name]["off_k"], q[0.5], f["rule_B_ratio"], out[name]["off_ratio"], q[0.0], q[1.0]), flush=True)
    print("largest distance from the file: sigma_T %.1e, k_lin %.1e, rule B ratio %.1e, contact values %.1e ohm um" % (worst["sigma"], worst["k"], worst["ratio"], worst["R"]))
    print("numbers of plan_values.json (noise_sizes_rule_B) against ratio x 0.0038 and x 0.00384 computed here:")
    pv = {}
    for name, p in plan.items():
        key = name if name in out else {"65 law 0.5": "65 law 0.50", "150 law 0.26": "150 law 0.26"}[name]
        a, b = out[key]["rule_B_ratio"] * 0.0038, out[key]["rule_B_ratio"] * 0.00384
        off = max(abs(p["first"] / a - 1), abs(p["second"] / b - 1))
        pv[name] = dict(first_here=a, second_here=b, first_plan=p["first"], second_plan=p["second"], relative_distance=off)
        print("   %-13s first %.6f (plan %.6f)   second %.6f (plan %.6f)   relative distance %.1e" % (name, a, p["first"], b, p["second"], off))
    print("rule B state by state: its noise at the drain over the thermal noise, bit 0 / bit 1 (mean square over both bits: 1 by construction)")
    for name in ("0", "20", "57.2", "100", "150", "200", "65 law 0.50", "150 law 0.26"):
        r = sets[name]
        u = [k[0.5][b][r[b]] / sig[b][r[b]] * both(sig, r) / both(k[0.5], r) for b in (0, 1)]
        out[name]["rule_B_over_thermal_by_bit"] = u
        print("   %-13s %.3f / %.3f" % (name, *u))
    # finer steps of the frequency method
    chk = {}
    for b in (0, 1):
        o1, o2 = ends(LEV[b], 1j * om0 * np.array([0.5, 1.0, 1.25, 10.0, 40.0]), False), ends(LEV[b], 1j * om0 * np.array([0.5, 1.0, 1.25, 10.0, 40.0]), False, (1400, 1800, 520, 1000))
        y1, y2 = answers(o1, 0.3, 0.5, "n")[0], answers(o2, 0.3, 0.5, "n")[0]
        chk["steps_bit%d" % b] = np.abs(y1 / y2 - 1).tolist()
    print("steps halved, change of the answer at 0.5, 1, 1.25, 10, 40 f0: %s" % {q: ["%.1e" % v for v in w] for q, w in chk.items()})
    # method B on the sets that carry noise rows, and the ideal cell
    print("method B (time, equipartition), wave part, 1 um; grids 80, 160, 240 and the limit of step zero, against method A")
    eq = {}
    for b in (0, 1):
        for name in ("0", "20", "57.2", "100", "150", "200", "65 law 0.50", "150 law 0.26"):
            r = sets[name][b]
            v = [sigma_eq(LEV[b], r, N) for N in (80, 160, 240)]
            lim = v[2] + (v[2] - v[1]) / (1.5 ** 2 - 1)
            eq[name, b] = lim
            print("   %-13s bit %d  R %7.2f: %.6f %.6f %.6f -> %.6f   A: %.6f   ratio %.5f" % (name, b, r, *v, lim, sig[b][r], lim / sig[b][r]), flush=True)
    bB = lambda n: math.sqrt((eq[n, 0] ** 2 + eq[n, 1] ** 2) / 2)
    rB = {n: bB(n) / bB("0") / out[n]["sigma_ratio"] - 1 for n in ("20", "57.2", "100", "150", "200", "65 law 0.50", "150 law 0.26")}
    print("sigma_T(set)/sigma_T(0) by method B over method A, minus 1: %s" % {q: "%+.1e" % v for q, v in rB.items()})
    json.dump(dict(note="R1, own check of common/noise_sizes.json; meaning: noise_check.py", sets=out, largest_distance=worst, plan_values=pv, steps_halved=chk,
                   method_B={"%s|bit%d" % q: v for q, v in eq.items()}, method_B_ratio_off=rB), open(os.path.join(HERE, "noise_check.json"), "w"), indent=1)
    print("%.0f s" % (time.time() - tic))
