# C1 check: GSim with J = 0, h_s = 1, no pump vs the old Sim (ha_engine, MC branch) for a passive cell, one burst in Part V's slot.
import os, sys, math, json, time
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D)
os.environ.setdefault('T2_CASE', '1thz')
import numpy as np
import ha_engine as E, g_engine as G, g_lib as L
out = sys.argv[1]
A = 0.0197; ax = math.radians(L.AX99)
res = {}
for cell, N, npp in [('s2_2_2', 99, 750), ('rec', 99, 750)]:
    def inp(t):
        w, j = E.window(t, 1)
        return (A * w * np.sin(E.W0 * t + ax))[:, None, None]
    nst = int(math.ceil(1.05 * E.SLOT / (E.TP / npp)))
    t0 = time.time()
    old = E.Sim('MC', N, npp, [cell], C=1, p=0.0, J=0.0, follow=1.0, inp=inp, nslots=1, gated=True, visc=True,
                pi_bc='odd', nu0=E.NU0, tau_ee=E.TAU_EE, dec=1).run(nst)
    t1 = time.time()
    new = G.GSim(N, npp, [cell], J=[0.0], inp=inp, nslots=1, gated=True, visc=True, nu0=E.NU0, tau_ee=E.TAU_EE, dec=1).run(nst)
    t2 = time.time()
    to, yo = old.series(); tn, yn = new.series()
    te = 0.8 * E.SLOT - 8.0
    zo = L.ph(to, yo[:, 0, 0], E.W0, te); zn = L.ph(tn, yn[:, 0, 0], E.W0, te)
    res[cell] = dict(max_dy=float(np.abs(yo - yn).max()), max_y=float(np.abs(yo).max()), dumax=float(abs(old.umax_np() - new.umax_np()).max()),
                     P0_old=float(abs(zo) / A), P0_new=float(abs(zn) / A), sec_old=t1 - t0, sec_new=t2 - t1, steps=nst, device=str(E.DEV))
    print(cell, res[cell], flush=True)
json.dump(res, open(out, 'w'), indent=1)
