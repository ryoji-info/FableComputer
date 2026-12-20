# Where do the two codes part?  The conditions at the source end, tested directly after source_end.py.
# Three forms of the source end in both codes (source_forms.py says why and how):
#   both       the density and a viscous stress of zero at all times: the form of every run of the paper, one condition too many while
#              fluid flows out
#   density    the same while fluid flows in; while it flows out only the density
#   pressure   the same while fluid flows in; while it flows out only the pressure less the viscous stress
# Held bit states, no noise, processor.  Orchestrating session, 20 December 2026.
# usage: python source_closure.py first|second     (writes source_closure_<code>.json)
#        python source_closure.py read             (the table of both, numpy only)
import sys, os, json, math, cmath
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); TOP = os.path.abspath(os.environ.get("DRIFTGATE") or os.path.join(HERE, ".."))
CASES = [("no drift, 0.140, bit 0", 0.0, 0.140, -0.20), ("no drift, 0.140, bit 1", 0.0, 0.140, 0.40), ("final design, bit 0", 0.5, 0.060, -0.20), ("final design, bit 1", 0.5, 0.060, 0.40)]
NSL, TSET, TR = 3, 150.0, 38.864; A = np.array([c[2] for c in CASES]); mode = sys.argv[1]
RUNS = dict(first=[("both", 99), ("density", 99), ("pressure", 99), ("density", 199), ("pressure", 199), ("density", 399)], second=[("both", 240), ("density", 240), ("pressure", 240), ("density", 480)])


def run_first():
    os.environ["HA_DEVICE"] = "cpu"; sys.path.insert(0, os.path.join(TOP, "gain", "code", "ha"))
    import torch
    torch.set_num_threads(2)
    import g_lib as L, g_engine as G, ha_engine as E, source_forms as F
    used = {k: G.GSim.__dict__.get(k) for k in ("_bc", "_u_visc", "_pi_ghost", "_hsK")}

    def gsw(t):
        w, _ = E.window(t - TSET, NSL, S=E.SLOT, edge=4.0); g = np.zeros((len(t), 4, 1, 3)); g[:, :, 0, 2] = A[None] * w[:, None] * np.sin(E.W0 * t)[:, None]; return g

    def go(form, N):
        for k, f in used.items():                              # back to the code as it is, then the form asked for
            setattr(G.GSim, k, f) if f is not None else (delattr(G.GSim, k) if k in G.GSim.__dict__ else None)
        if form != "both":
            F.first(G, form)
        npp = 400 * (N + 1) // 100
        sim = G.GSim(N, npp, ["G1"] * 4, J=[c[1] * 0.11950 for c in CASES], sig0=np.array([[[c[3], 0.0]] for c in CASES]), gsw=gsw, C=1, visc=True, dec=max(1, npp // 150), yref=True, **L.mat([True] * 4, 4))
        sim.run(int(math.ceil((TSET + NSL * E.SLOT + 1) / sim.dt))); t, y = sim.series()
        return [complex(L.ph(t, y[:, b, 0], E.W0, TSET + 2 * E.SLOT + TR, 1)) for b in range(4)], sim.umax_np()[:, 0]
    return go


def run_second():
    sys.path.insert(0, os.path.join(TOP, "phase", "code"))
    import torch
    torch.set_num_threads(2)
    import p6core as P, r3core as R3, va_h_core as VH, source_forms as F
    used = VH.step_RMp

    def go(form, n):
        VH.step_RMp = used
        if form != "both":
            F.second(VH, form)
        eng = R3.R3Engine([dict(cell=P.G1(), J=f * 0.119222, l1=[s] * NSL, l2=[0.0] * NSL, clk=dict(amp=a, mode="tg", win=True), noise=None, edge="E6", x=1.0) for t, f, a, s in CASES], dev="cpu", ncell=n)
        res = eng.run(NSL * P.SLOT + 1.0)
        return [complex(R3.slot_phasors(res["t"][i], res["y"][i], NSL, [TR], P.SLOT)[2][0]) for i in range(4)], res["um"].max(1)
    return go


if mode in ("first", "second"):
    go = run_first() if mode == "first" else run_second(); out = []
    for form, n in RUNS[mode]:
        z, u = go(form, n)
        for i, c in enumerate(CASES):
            out.append(dict(form=form, cells=n, case=c[0], Z=[z[i].real, z[i].imag], umax=float(u[i])))
            print("%-6s code, %-8s, %3d cells, %-24s wave %.4f at %7.2f deg, largest speed %.4f" % (mode, form, n, c[0], abs(z[i]), math.degrees(cmath.phase(z[i])), u[i]), flush=True)
        json.dump(out, open(os.path.join(HERE, "source_closure_%s.json" % mode), "w"), indent=1)
else:
    D = {c: json.load(open(os.path.join(HERE, "source_closure_%s.json" % c), encoding="utf-8")) for c in ("first", "second")}
    for des in ("no drift, 0.140", "final design"):
        print("\n%s\n| form | code, cells | sizes of bit 0 and bit 1 | phase between them | wave for unequal bits | largest fluid speed, bit 0 and bit 1 |" % des)
        for form in ("both", "density", "pressure"):
            for code in ("first", "second"):
                for n in sorted({r["cells"] for r in D[code] if r["form"] == form}):
                    r = [x for b in ("bit 0", "bit 1") for x in D[code] if x["form"] == form and x["cells"] == n and x["case"] == des + ", " + b]; z = [complex(*x["Z"]) for x in r]
                    print("| %-8s | %-6s %3d | %.4f, %.4f | %.2f | %.4f | %.4f, %.4f |" % (form, code, n, abs(z[0]), abs(z[1]), math.degrees(cmath.phase(z[1] / z[0])), abs(z[1] - z[0]), r[0]["umax"], r[1]["umax"]))
    print("\nfirst code (99 cells) against second code (240 cells): wave and largest speed")
    for form in ("both", "density", "pressure"):
        for c in CASES:
            a, b = ([x for x in D[k] if x["form"] == form and x["cells"] == n and x["case"] == c[0]][0] for k, n in (("first", 99), ("second", 240)))
            print("   %-8s %-24s %+5.1f %%  %+5.1f %%" % (form, c[0], 100 * (abs(complex(*a["Z"])) / abs(complex(*b["Z"])) - 1), 100 * (a["umax"] / b["umax"] - 1)))
