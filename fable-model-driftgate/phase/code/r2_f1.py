# F1 (round 2, one code): what the linear picture predicts. Linearised full step (p6core.Lin, second code with the mass
# factor), G1 lengths of BRIEF3 4.3, viscous.
#  part "grid": for each state (s0, s1) of each grid point: T_tg(f) (top-gate clock -> y = h(L) - h_ref(L)) and T_c(f)
#   (clamp -> y) on f0 +- 25 %; the decay rate; the per-quadrature spread N that thermal clamp noise (64 tones of A/8 in the
#   64 bins of f0 +- 25 %) makes on the one-period phasor (stationary: sum over the tones of (A/8)^2 |T_c(f_k)|^2 |w(f_k)|^2 / 2,
#   w = response of the one-period read to a tone at f_k, computed with the same least-squares read);
#   prediction F = |T_tg(s1) - T_tg(s0)| A_clk / (2 sqrt(N0^2 + N1^2)).
#  part "map": bias 0.4..0.8 J_th, source-side levels -0.3..+0.5: per state T_tg(f0), N per unit noise amplitude, decay rate,
#   slowest wave; the figure of merit per unit clock for every pair s0 < s1 is formed afterwards (r2_f1show.py).
import sys, os, json, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np, torch
torch.set_num_threads(1)
import p6core as P, r2core as R2
import r2_mkcfg as MK
OUT = os.path.join(HERE, "..", "r2", "runs", "f1_%s.json")
JT = 0.119222
cell = P.G1()
NB = 64
FB = P.F0 * (1 + 0.5 * ((np.arange(NB) + 0.5) / NB - 0.5))       # bin centres of the noise band
DTS = R2.BLK * 4.043389 / 1751                                    # sample spacing of the grid run (approx.)


def window_gain(f):
    """rms per quadrature of the one-period read (DC + 2 harmonics fit) of a unit tone at f with random phase, over
    the rms of the same read of a unit tone at f0 (=1/sqrt(2))."""
    per = 1 / P.F0
    t = np.arange(0, 3 * per, DTS)
    zs = R2.fitZ(t, np.sin(2 * math.pi * f * t), per, 2 * per); zc = R2.fitZ(t, np.cos(2 * math.pi * f * t), per, 2 * per)
    # a tone sin(2 pi f t + phi) reads zs cos phi + zc sin phi; mean square of each quadrature over phi
    var_re = 0.5 * (zs.real ** 2 + zc.real ** 2); var_im = 0.5 * (zs.imag ** 2 + zc.imag ** 2)
    return math.sqrt(0.5 * (var_re + var_im) / 0.5)


WG = np.array([window_gain(f) for f in FB])


def state(J, s1, s2, need_band=True):
    L = P.Lin(cell, J, s1, s2, visc=True); L.steady(); g = L.g
    e = L.eig()
    ones = np.ones(g["n"])
    ttg0 = L.resp(P.F0, kind="href", W=ones, W0v=1.0) - 1.0
    tc0 = L.resp(P.F0)
    r = dict(J=J, s1=s1, s2=s2, sigma=e["sigma"], sigma_f=e["sigma_f"], Ttg=[ttg0.real, ttg0.imag], Tc=[tc0.real, tc0.imag])
    Hs = L.Hs[0].numpy(); K = L.K[0].numpy()
    r["slowest_vF"] = float(np.min(np.sqrt(K * Hs) - J / Hs)) / P.VF_U
    r["umax_drift"] = L.umax0()
    if need_band:
        Tc = np.array([L.resp(f) for f in FB])
        # per-quadrature spread per unit noise amplitude A: tones of A/8 -> var = sum (1/8)^2 |T|^2 |w|^2 / 2
        r["N_per_A"] = float(math.sqrt(np.sum((1 / 8) ** 2 * np.abs(Tc) ** 2 * WG ** 2 / 2)))
        r["N_per_A_nowin"] = float(math.sqrt(np.sum((1 / 8) ** 2 * np.abs(Tc) ** 2 / 2)))
        if need_band == "full":
            Tt = np.array([L.resp(f, kind="href", W=ones, W0v=1.0) - 1.0 for f in FB[::4]])
            r["band_f"] = (FB / P.F0).tolist(); r["Tc_band"] = [[z.real, z.imag] for z in Tc]
            r["Ttg_band_f"] = (FB[::4] / P.F0).tolist(); r["Ttg_band"] = [[z.real, z.imag] for z in Tt]
    return r


part = sys.argv[1]
if part == "grid":
    out = dict(window_gain=WG.tolist(), band=(FB / P.F0).tolist(), points=[])
    for i in range(1, 11):
        n, f, gts, s0, s1, a = MK.PTS[i - 1]
        J = f * JT
        st = {}
        for lab, s in (("s0", s0), ("s1", s1)):
            st[lab] = state(J, s, s if gts == "both" else 0.0, need_band="full")
        T0 = complex(*st["s0"]["Ttg"]); T1 = complex(*st["s1"]["Ttg"])
        N0 = st["s0"]["N_per_A"] * 0.00384; N1 = st["s1"]["N_per_A"] * 0.00384
        F = abs(T1 - T0) * a / (2 * math.sqrt(N0 ** 2 + N1 ** 2))
        out["points"].append(dict(point=n, f=f, gates=gts, s0=s0, s1=s1, A_clk=a, states=st, level0=abs(T0) * a,
                                  level1=abs(T1) * a, dphase_deg=math.degrees(np.angle(T1 / T0)), N0=N0, N1=N1, F_pred=F))
        P.log(n, "F_pred %.2f |T0| %.3f |T1| %.3f dph %.1f N0 %.5f N1 %.5f sig %.4f %.4f" % (
            F, abs(T0), abs(T1), math.degrees(np.angle(T1 / T0)), N0, N1, st["s0"]["sigma"], st["s1"]["sigma"]))
        P.save_json(OUT % "grid", out)
elif part == "map":
    fs = [0.4, 0.5, 0.6, 0.7, 0.8]; ss = [round(x, 3) for x in np.arange(-0.30, 0.5001, 0.05)]
    sub = sys.argv[2] if len(sys.argv) > 2 else "all"
    if sub != "all":
        fs = [float(x) for x in sub.split(",")]
    out = dict(fs=fs, ss=ss, states=[])
    for f in fs:
        for s in ss:
            r = state(f * JT, s, 0.0, need_band=True)
            r["f"] = f
            out["states"].append(r)
            P.log("f %.1f s %+.2f |T| %.3f N/A %.3f sig %.4f slow %.3f" % (f, s, abs(complex(*r["Ttg"])), r["N_per_A"], r["sigma"], r["slowest_vF"]))
            P.save_json(OUT % ("map_" + sub.replace(",", "_")), out)
P.log("DONE")
