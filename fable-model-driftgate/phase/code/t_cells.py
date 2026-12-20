# Checks of the cells (BRIEF3 4.3, 4.6) and of the mass factor in the force term (static test).
import sys, os, math, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np, torch
torch.set_num_threads(1)
import p6core as P
import va_c_core as cc
out = {}
for nm, c, cf in (("G0", P.G0(), P.make_cell("G0cut", frac=P.FRAC0)),
                  ("G1", P.G1(), P.make_cell("G1cut", 5e-9, 5e-9, 5e-9, frac=P.FRAC0))):
    CS, CG = c["C"][0], c["C"][1]
    o = dict(st_nm=c["st_nm"], L_nm=c["L_nm"], K_S=P.Kclosed(1.0, CS), K_G=P.Kclosed(1.0, CG),
             K_S_h09=P.Kclosed(0.9, CS), K_S_h11=P.Kclosed(1.1, CS),
             speed_S_over_vF=math.sqrt(P.Kclosed(1.0, CS)) / P.VF_U, speed_G_over_vF=math.sqrt(P.Kclosed(1.0, CG)) / P.VF_U,
             fund_over_F0=c["fund_check"] / P.F0, cut_by_code_nm=cf["st_nm"], V_per_sigma=c["vS"],
             poly_err=P.Kpoly(CS)[1])
    out[nm] = o
    print(nm, json.dumps(o))
# static test of the mass factor: J = 0, a step of rest density (s1 = +0.2 on the source S gate of G0), the clamp held
# delta above its rest density; at rest the force vanishes, so m K (h - h_ref) must be the same everywhere.
for s1, s2 in ((0.2, 0.0), (0.0, -0.3)):
    c = P.G0()
    L = P.Lin(c, 0.0, s1, s2, visc=False)
    # steady state with the clamp raised by delta: use phi with sC
    n = L.n; delta = 1e-3
    U = torch.cat([L.Hs[0], torch.zeros(n, dtype=torch.float64)])[None]
    I = torch.eye(L.N, dtype=torch.float64)
    sC = torch.tensor([delta], dtype=torch.float64)
    for it in range(40):
        G = L.phi(U, sC=sC)[0] - U[0]
        if float(G.abs().max()) < 1e-15:
            break
        # Jacobian at U with clamp raised
        eps = 1e-7
        Ub = torch.cat([U + eps * I, U - eps * I], 0)
        R_ = L.phi(Ub, sC=sC.expand(2 * L.N))
        A = ((R_[:L.N] - R_[L.N:]) / (2 * eps)).T
        U = U + torch.linalg.solve(A - I, -G[:, None])[:, 0][None]
    h = U[0, :n].numpy(); q = U[0, n:].numpy()
    Hs = L.Hs[0].numpy(); K = L.K[0].numpy(); m = np.sqrt(Hs)
    mu_with = m * K * (h - Hs); mu_without = K * (h - Hs)
    r = dict(s1=s1, s2=s2, res=float(G.abs().max()), qmax=float(np.abs(q).max()),
             mKdh_rel_spread=float((mu_with.max() - mu_with.min()) / abs(mu_with.mean())),
             Kdh_rel_spread=float((mu_without.max() - mu_without.min()) / abs(mu_without.mean())),
             expect_Kdh_spread=float(abs(1 / math.sqrt(1 + s1 + s2) - 1)))
    print("static mass test", json.dumps(r)); out["static_%g_%g" % (s1, s2)] = r
P.save_json(os.path.join(HERE, "..", "runs", "t_cells.json"), out)
