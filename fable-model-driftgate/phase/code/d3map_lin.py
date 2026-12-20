# D3(a) small-signal map: cell argv[1] (G1 main, G0), viscous, J = 0.7 J_th (unshifted cell), static S-gate shifts
# s1, s2 in -0.4..0.4 step 0.05 (289 points). Linearised one-step map (p6core.Lin).
import sys, os, math, json, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np, torch
torch.set_num_threads(1)
import p6core as P
RUNS = os.path.join(HERE, "..", "runs")
cname = sys.argv[1]
OUT = os.path.join(RUNS, "d3map_lin_%s.json" % cname)
lin = json.load(open(os.path.join(RUNS, "matrix_lin.json")))
Jth = [r["J_th"] for r in lin if r["q"] == "Q1" and r["cell"] == cname and r["visc"] == "visc"][0]
J7 = 0.7 * Jth
c = {"G0": P.G0, "G1": P.G1}[cname]()
L0 = P.Lin(c, J7, visc=True); L0.steady(); z0 = L0.resp()
sv = np.round(np.arange(-0.4, 0.4001, 0.05), 4)
pts = []
t0 = time.time()
for a in sv:
    for b in sv:
        L = P.Lin(c, J7, float(a), float(b), visc=True); L.steady(); e = L.eig(); z = L.resp()
        Hs = L.Hs[0].numpy(); K = L.K[0].numpy()
        slow = float(np.min(np.sqrt(K * Hs) - J7 / Hs))
        pts.append(dict(s1=float(a), s2=float(b), Zre=z.real, Zim=z.imag, G=abs(z), G_dB_rel=20 * math.log10(abs(z) / abs(z0)),
                        dphase=math.degrees(np.angle(z / z0)), sigma=e["sigma"], omega=e["omega"], sigma_f=e["sigma_f"],
                        above=bool(e["sigma"] > 0), umax_drift=L.umax0(), slowest=slow, landau=bool(slow < P.VF_U),
                        newton_res=L.res))
    P.log("s1", a, "done", time.time() - t0)
    P.save_json(OUT, dict(cell=cname, J=J7, Jth=Jth, z0=[z0.real, z0.imag], G0=abs(z0), pts=pts))
P.save_json(OUT, dict(cell=cname, J=J7, Jth=Jth, z0=[z0.real, z0.imag], G0=abs(z0), pts=pts))
P.log("DONE")
