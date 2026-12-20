# D3(b): from the small-signal map, pairs of S-gate settings with equal gain and different phase.
# usage: d3_analyze.py G1   -> runs\d3b_G1.json
# Usable setting (design rule, fixed before looking at pairs): below threshold with margin (decay rate at least half that of
# the unshifted cell), slowest wave against the drift >= 0.429 (Landau ceiling), drift speed < 0.429.
# Equal gain: |dG| <= 0.1 dB on a fine grid (step 0.005) interpolated (cubic) from the 0.05 map.
import sys, os, math, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np
from scipy.interpolate import RegularGridInterpolator as RGI
RUNS = os.path.join(HERE, "..", "runs")
cname = sys.argv[1]
M = json.load(open(os.path.join(RUNS, "d3map_lin_%s.json" % cname)))
VPS = {"G0": 0.10901, "G1": 0.27252}[cname]
sv = np.round(np.arange(-0.4, 0.4001, 0.05), 4); n = len(sv)
Z = np.zeros((n, n), complex); SG = np.zeros((n, n)); SL = np.zeros((n, n)); UM = np.zeros((n, n))
for p in M["pts"]:
    i = int(round((p["s1"] + 0.4) / 0.05)); j = int(round((p["s2"] + 0.4) / 0.05))
    Z[i, j] = complex(p["Zre"], p["Zim"]); SG[i, j] = p["sigma"]; SL[i, j] = p["slowest"]; UM[i, j] = p["umax_drift"]
z0 = complex(*M["z0"]); i0 = int(round(0.4 / 0.05)); sig0 = SG[i0, i0]
fs = np.round(np.arange(-0.4, 0.4001, 0.005), 4)
X, Y = np.meshgrid(fs, fs, indexing="ij"); pts = np.stack([X.ravel(), Y.ravel()], 1)
fz = lambda A: RGI((sv, sv), A, method="cubic")(pts).reshape(X.shape)
W = Z / z0
Wf = fz(W.real) + 1j * fz(W.imag); Sf = fz(SG); Lf = fz(SL); Uf = fz(UM)
Gf = 20 * np.log10(np.abs(Wf)); Pf = np.degrees(np.angle(Wf))
NOL = len(sys.argv) > 2 and sys.argv[2] == "nolandau"          # G0: report also without the Landau criterion
LL = -1e9 if NOL else 0.429
use = (Sf <= 0.5 * sig0) & (Lf >= LL) & (Uf < 0.429)
coarse_use = (SG <= 0.5 * sig0) & (SL >= 0.429) & (UM < 0.429)
Gbest = float(Gf[use].max()); kb = np.unravel_index(np.argmax(np.where(use, Gf, -1e9)), Gf.shape)
out = dict(cell=cname, sig0=sig0, n_usable_coarse=int(coarse_use.sum()), n_above_coarse=int((SG > 0).sum()),
           n_landau_coarse=int((SL < 0.429).sum()), Gbest_dB_rel=Gbest, best_at=[float(fs[kb[0]]), float(fs[kb[1]])],
           G_range_usable=[float(Gf[use].min()), Gbest], phase_range_usable=[float(Pf[use].min()), float(Pf[use].max())])
for drop in (3.0, 6.0, None):
    lo = Gbest - drop if drop else -1e9
    best = None
    edges = np.arange(np.floor(max(lo, Gf[use].min()) * 10) / 10, Gbest + 0.1, 0.1)
    for g in edges:
        m = use & (np.abs(Gf - g) <= 0.05) & (Gf >= lo)
        if m.sum() < 2:
            continue
        ph = Pf[m]; ii = np.argwhere(m)
        a, b = int(np.argmin(ph)), int(np.argmax(ph))
        d = float(ph[b] - ph[a])
        if best is None or d > best["dphase"]:
            A = ii[a]; B = ii[b]
            s1a, s2a, s1b, s2b = fs[A[0]], fs[A[1]], fs[B[0]], fs[B[1]]
            sw = max(abs(s1a - s1b), abs(s2a - s2b))
            best = dict(G_dB_rel=float(g), dphase=d, A=[float(s1a), float(s2a), float(Pf[tuple(A)])],
                        B=[float(s1b), float(s2b), float(Pf[tuple(B)])], swing_sigma=float(sw), swing_mV=float(sw * VPS * 1e3))
    out["drop_%s" % (drop if drop else "any")] = best
# smallest swing for a given phase step at equal gain within 3 dB of the unshifted cell (G >= -3 dB), both gates
# or one gate alone: for target steps 45, 90, 180 deg
tg = {}
idx = np.argwhere(use & (Gf >= -3.0))
Gi = Gf[use & (Gf >= -3.0)]; Pi = Pf[use & (Gf >= -3.0)]
S1 = fs[idx[:, 0]]; S2 = fs[idx[:, 1]]
for target in (45.0, 90.0, 135.0, 180.0):
    bestc = None
    # subsample for speed
    sel = np.arange(0, len(Gi), max(1, len(Gi) // 3000))
    g, p, a1, a2 = Gi[sel], Pi[sel], S1[sel], S2[sel]
    dG = np.abs(g[:, None] - g[None, :]); dP = np.abs(p[:, None] - p[None, :])
    sw = np.maximum(np.abs(a1[:, None] - a1[None, :]), np.abs(a2[:, None] - a2[None, :]))
    ok = (dG <= 0.1) & (dP >= target)
    if ok.any():
        k = np.argmin(np.where(ok, sw, 9.0)); i, j = np.unravel_index(k, sw.shape)
        bestc = dict(swing_sigma=float(sw[i, j]), swing_mV=float(sw[i, j] * VPS * 1e3), A=[float(a1[i]), float(a2[i]), float(g[i]), float(p[i])],
                     B=[float(a1[j]), float(a2[j]), float(g[j]), float(p[j])])
    tg["%g" % target] = bestc
out["min_swing_G_ge_-3dB"] = tg
# one-gate cuts (s2 = 0 and s1 = 0) and the diagonal: G and phase
cut = lambda f: [dict(s=float(s), **f(s)) for s in sv]
ent = lambda i, j: dict(G_dB=float(20 * np.log10(abs(W[i, j]))), dphase=float(np.degrees(np.angle(W[i, j]))), sigma=float(SG[i, j]),
                        slowest=float(SL[i, j]))
out["cut_src"] = [dict(s=float(sv[i]), **ent(i, i0)) for i in range(n)]
out["cut_drn"] = [dict(s=float(sv[j]), **ent(i0, j)) for j in range(n)]
out["cut_both"] = [dict(s=float(sv[i]), **ent(i, i)) for i in range(n)]
out["cut_anti"] = [dict(s=float(sv[i]), **ent(i, n - 1 - i)) for i in range(n)]
json.dump(out, open(os.path.join(RUNS, "d3b_%s%s.json" % (cname, "_nolandau" if NOL else "")), "w"), indent=1)
print(json.dumps({k: v for k, v in out.items() if not k.startswith("cut")}, indent=1))
for k in ("cut_src", "cut_drn", "cut_both", "cut_anti"):
    print(k, " ".join("%+.2f:%+.1fdB/%+.0f%s" % (e["s"], e["G_dB"], e["dphase"], "*" if e["sigma"] > 0 else ("L" if e["slowest"] < 0.429 else "")) for e in out[k]))
