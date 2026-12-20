# Why do the two codes differ more without the drift current?  Held bit states with the viscous stress on and off, no noise, processor.
# speed_place.py shows that each code holds its own value on finer grids, so the difference is not the grid.  Both codes impose two
# things at the source end: the density (the clamp follows the rest density) and a viscous stress of zero.  Where fluid flows out
# through the source end the equations can take only one of the two, and the schemes resolve that differently.  Without the viscous
# stress only the density is imposed, which is a complete condition in both directions of flow.  If the two codes then agree, the
# difference comes from how each closes the stress at the source end.
# First code: g_engine.GSim with the burst clock of g3_row.py; second code: r3core.R3Engine.  Codes unchanged.
# Orchestrating session, 20 December 2026.   usage: python source_end.py        (writes source_end.json; prints a table)
import sys, os, json, math
os.environ["HA_DEVICE"] = "cpu"
HERE = os.path.dirname(os.path.abspath(__file__)); TOP = os.path.abspath(os.environ.get("DRIFTGATE") or os.path.join(HERE, ".."))
sys.path.insert(0, os.path.join(TOP, "phase", "code")); sys.path.insert(0, os.path.join(TOP, "gain", "code", "ha"))
import numpy as np, torch
torch.set_num_threads(2)
import g_lib as L, g_engine as G, ha_engine as E
import p6core as P, r3core as R3
CASES = [("no drift, 0.140, bit 0", 0.0, 0.140, -0.20), ("no drift, 0.140, bit 1", 0.0, 0.140, 0.40), ("final design, bit 0", 0.5, 0.060, -0.20), ("final design, bit 1", 0.5, 0.060, 0.40)]
NSL, TSET, TR = 3, 150.0, 38.864; A = np.array([c[2] for c in CASES]); out = []


def first(visc, N, npp):
    B = len(CASES)

    def gsw(t):
        w, _ = E.window(t - TSET, NSL, S=E.SLOT, edge=4.0); g = np.zeros((len(t), B, 1, 3)); g[:, :, 0, 2] = A[None] * w[:, None] * np.sin(E.W0 * t)[:, None]; return g
    sim = G.GSim(N, npp, ["G1"] * B, J=[c[1] * 0.11950 for c in CASES], sig0=np.array([[[c[3], 0.0]] for c in CASES]), gsw=gsw, C=1, visc=True, dec=max(1, npp // 150),
                 yref=True, **L.mat([visc] * B, B))
    back = [0] * B

    def hook(s, hn, qn):                                   # share of the time in which fluid leaves through the source end (slot 2)
        if TSET + 2 * E.SLOT <= s.n * s.dt < TSET + 2 * E.SLOT + 0.8 * E.SLOT:
            for b in range(B):
                back[b] += int(qn[b, 0, 1] < 0)
    sim.hook = hook; sim.run(int(math.ceil((TSET + NSL * E.SLOT + 1) / sim.dt))); t, y = sim.series()
    z = [abs(L.ph(t, y[:, b, 0], E.W0, TSET + 2 * E.SLOT + TR, 1)) for b in range(B)]
    return z, sim.umax_np()[:, 0], [b_ * sim.dt / (0.8 * E.SLOT) for b_ in back]


def second(visc, ncell):
    eng = R3.R3Engine([dict(cell=P.G1(), J=f * 0.119222, l1=[s] * NSL, l2=[0.0] * NSL, clk=dict(amp=a, mode="tg", win=True), noise=None, edge="E6", x=1.0) for t, f, a, s in CASES], dev="cpu", ncell=ncell)
    if not visc:
        eng.nu.zero_(); eng.Pf.zero_()
    res = eng.run(NSL * P.SLOT + 1.0)
    return [abs(R3.slot_phasors(res["t"][i], res["y"][i], NSL, [TR], P.SLOT)[2][0]) for i in range(len(CASES))], res["um"].max(1)


print("drain wave and largest fluid speed, held states, slot 2: first code | second code | difference", flush=True)
for visc in (True, False):
    z1, u1, back = first(visc, 99, 400); z2, u2 = second(visc, 240)
    for i, c in enumerate(CASES):
        r = dict(viscosity=visc, case=c[0], first=dict(size=float(z1[i]), umax=float(u1[i]), outflow_share=float(back[i])), second=dict(size=float(z2[i]), umax=float(u2[i]))); out.append(r)
        print("%-17s %-24s wave %.4f | %.4f | %+.1f %%   speed %.4f | %.4f | %+.1f %%   fluid leaves at the source end %.0f %% of the time" % (
            "with viscosity" if visc else "without viscosity", c[0], z1[i], z2[i], 100 * (z1[i] / z2[i] - 1), u1[i], u2[i], 100 * (u1[i] / u2[i] - 1), 100 * back[i]), flush=True)
    json.dump(out, open(os.path.join(HERE, "source_end.json"), "w"), indent=1)
