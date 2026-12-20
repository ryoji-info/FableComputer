# Common matrix, linear parts (Q1, Q2, Q3, Q6, Q7, Q8) by the linearised full step of p6core.Lin (second code's step,
# with the mass factor). Q1 first for all three cells (it decides the main cell), then the rest.
import sys, os, math, json, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np, torch
torch.set_num_threads(1)
import p6core as P
OUT = os.path.join(HERE, "..", "runs", "matrix_lin.json")
FR = [0.90, 0.95, 0.98, 1.00, 1.02, 1.05, 1.10]
CELLS = {"GI": P.GI, "G0": P.G0, "G1": P.G1}
recs = []
JT = {}


def zrec(z):
    return dict(G=abs(z), ph=math.degrees(np.angle(z)), re=z.real, im=z.imag)


def width(L):
    fs = np.linspace(0.70, 1.30, 241)
    g = np.array([abs(L.resp(P.F0 * f)) for f in fs])
    k = int(np.argmax(g)); half = g[k] / math.sqrt(2)
    lo = fs[:k][g[:k] < half]; hi = fs[k:][g[k:] < half]
    return dict(f_peak=float(fs[k]), G_peak=float(g[k]), fwhm=(float(hi[0] - lo[-1]) if len(lo) and len(hi) else None))


def slowest(L, J):
    Hs = L.Hs[0].numpy(); K = L.K[0].numpy()
    return float(np.min(np.sqrt(K * Hs) - J / Hs))


# ---- Q1 for all cells
for cname, mk in CELLS.items():
    cell = mk()
    for visc in (True, False):
        vk = "visc" if visc else "inviscid"
        t0 = time.time()
        Jt, br, scan = P.threshold(cell, visc)
        JT[(cname, vk)] = Jt
        KS = cell["K"][0]
        J7 = 0.7 * Jt
        r = dict(cell=cname, visc=vk, q="Q1", case="threshold", J_th=Jt, M_th=P.mach(cell, Jt),
                 J_lo=br[0], sigma_lo=br[1], J_hi=br[2], sigma_hi=br[3], M_lo=P.mach(cell, br[0]), M_hi=P.mach(cell, br[2]),
                 J07=J7, drift07_over_vF=J7 / P.VF_U, slowest07_S_over_vF=(math.sqrt(KS) - J7) / P.VF_U,
                 landau_violated=bool(math.sqrt(KS) - J7 < P.VF_U))
        L = P.Lin(cell, J7, visc=visc); L.steady()
        r["slowest07_grid_over_vF"] = slowest(L, J7) / P.VF_U; r["umax_drift07"] = L.umax0(); r["m"] = L.m
        recs.append(r)
        P.log(cname, vk, "Jth", Jt, "M", r["M_th"], "slow/vF", r["slowest07_S_over_vF"], time.time() - t0)
        P.save_json(OUT, recs)
# grid check of GI (inviscid) threshold and regen gain
for nc in (480, 960):
    t0 = time.time()
    Jt, br, _ = P.threshold(P.GI(), False, ncell=nc, Jlo=0.13, Jhi=0.17)
    L0 = P.Lin(P.GI(), 0.0, visc=False, ncell=nc); L0.steady(); z0 = L0.resp()
    L7 = P.Lin(P.GI(), 0.7 * Jt, visc=False, ncell=nc); L7.steady(); z7 = L7.resp()
    recs.append(dict(cell="GI", visc="inviscid", q="Q1grid", case="ncell=%d" % nc, J_th=Jt, M_th=Jt,
                     regen_dB=20 * math.log10(abs(z7) / abs(z0))))
    P.log("GI inviscid ncell", nc, Jt, 20 * math.log10(abs(z7) / abs(z0)), time.time() - t0)
    P.save_json(OUT, recs)
# ---- Q2, Q3
for cname, mk in CELLS.items():
    cell = mk()
    for visc in (True, False):
        vk = "visc" if visc else "inviscid"
        Jt = JT[(cname, vk)]
        for fr in (0.0, 0.5, 0.7, 0.9):
            L = P.Lin(cell, fr * Jt, visc=visc); L.steady(); e = L.eig()
            recs.append(dict(cell=cname, visc=vk, q="Q2", case="J=%.1f Jth" % fr, J=fr * Jt, sigma=e["sigma"], omega=e["omega"],
                             f_over_F0=e["omega"] / P.W0, sigma_fund=e["sigma_f"], omega_fund=e["omega_f"], lead=e["lead"]))
        Z = {}
        for fr in (0.0, 0.7):
            L = P.Lin(cell, fr * Jt, visc=visc); L.steady()
            zs = {f: L.resp(P.F0 * f) for f in FR}
            Z[fr] = zs[1.0]
            w = width(L)
            recs.append(dict(cell=cname, visc=vk, q="Q3", case="J=%.1f Jth" % fr, J=fr * Jt, M=P.mach(cell, fr * Jt),
                             G=abs(zs[1.0]), ph=math.degrees(np.angle(zs[1.0])),
                             curve={("%.2f" % f): zrec(z) for f, z in zs.items()}, f_peak=w["f_peak"], G_peak=w["G_peak"],
                             fwhm_over_f0=w["fwhm"], umax_drift=L.umax0(), m=L.m))
        recs.append(dict(cell=cname, visc=vk, q="Q3", case="regen", regen_dB=20 * math.log10(abs(Z[0.7]) / abs(Z[0.0])),
                         dphase=math.degrees(np.angle(Z[0.7] / Z[0.0]))))
        P.log(cname, vk, "regen dB", 20 * math.log10(abs(Z[0.7]) / abs(Z[0.0])))
        P.save_json(OUT, recs)
# ---- Q6, Q7, Q8 (G0, G1; viscous)
for cname in ("G0", "G1"):
    cell = CELLS[cname]()
    vk = "visc"
    Jt = JT[(cname, vk)]
    J7 = 0.7 * Jt
    L = P.Lin(cell, J7, visc=True); L.steady(); z0 = L.resp()
    cases = [("both", s, s) for s in (-0.2, -0.1, -0.05, 0.05, 0.1, 0.2)] + \
            [("src", -0.1, 0.0), ("src", 0.1, 0.0), ("drn", 0.0, -0.1), ("drn", 0.0, 0.1)]
    for nm, a, b in cases:
        Ls = P.Lin(cell, J7, a, b, visc=True); Ls.steady(); z = Ls.resp(); e = Ls.eig()
        recs.append(dict(cell=cname, visc=vk, q="Q6", case="%s s1=%+.2f s2=%+.2f" % (nm, a, b), s1=a, s2=b,
                         G=abs(z), G_dB_rel=20 * math.log10(abs(z) / abs(z0)), dphase=math.degrees(np.angle(z / z0)),
                         sigma=e["sigma"], above_threshold=bool(e["sigma"] > 0), umax_drift=Ls.umax0(),
                         slowest_over_vF=slowest(Ls, J7) / P.VF_U, newton_res=Ls.res))
    P.save_json(OUT, recs)
    g = L.g
    for fr in (0.0, 0.7):
        Lq = P.Lin(cell, fr * Jt, visc=True); Lq.steady()
        zc = Lq.resp()
        z1 = Lq.resp(kind="href", W=g["W1"], W0v=g["W10"]); z2 = Lq.resp(kind="href", W=g["W2"], W0v=g["W20"])
        zt = Lq.resp(kind="href", W=np.ones(g["n"]), W0v=1.0)
        recs.append(dict(cell=cname, visc=vk, q="Q7", case="src S gate, J=%.1f Jth" % fr, **zrec(z1), W0=g["W10"],
                         ratio_to_clamp=abs(z1) / abs(zc), dphase_to_clamp=math.degrees(np.angle(z1 / zc))))
        recs.append(dict(cell=cname, visc=vk, q="Q7", case="drn S gate, J=%.1f Jth" % fr, **zrec(z2), W0=g["W20"],
                         ratio_to_clamp=abs(z2) / abs(zc), dphase_to_clamp=math.degrees(np.angle(z2 / zc))))
        recs.append(dict(cell=cname, visc=vk, q="Q8", case="top gate, J=%.1f Jth" % fr, **zrec(zt),
                         clamp=zrec(zc), ratio_to_clamp=abs(zt) / abs(zc), dphase_to_clamp=math.degrees(np.angle(zt / zc))))
    P.save_json(OUT, recs)
    P.log(cname, "Q6-Q8 done")
P.save_json(OUT, recs)
P.log("DONE")
