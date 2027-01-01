# -*- coding: utf-8 -*-
"""p2_cell8.py (lane physics, Part VIII): the ternary cell in the hot arm as to be built (lengths x 0.76), kinetic program kin8 (one program).
A cell: arm P at levels X, arm N (exchanged clock halves) at levels Y; N gives minus P (mirror symmetry), so cell = S(X) - S(Y) with the same clock size g; burst with the opposite sign: minus.
Part A, one slot (burst of Part VII, reads end at 10.60, 9.60, 8.60 ps):
   levels H (bit 1) and L (bit 0) at the clock sizes g = 0.15, 0.25, 1/3, 0.5, 2/3, 0.8, 1  -> the read of a cell against the size of its clock, u(g) along the axis and w(g) across, in steps
   the weight on the inner gate alone: outer gates at +0.2, +0.6, +1.0
   a small shift of the inner gate of each level (+0.05): slope of the trim
   5 and 10 ps of cooling for H and L
usage: python p2_cell8.py A <friction ps>      -> p2_cell8_A_85.json / _40.json
Part B, arms 1 % longer and shorter:
       python p2_cell8.py B <friction ps>
Part C, heat over several slots with 10 ps of cooling (histories of bursts), Part VII's slot:
       python p2_cell8.py C <friction ps>
Part D, a clock that stays on and turns its sign within 1 ps (slots of 6 and 14.49 ps), and bursts on or off in slots of 6 ps:
       python p2_cell8.py D <friction ps>
Part E, how slowly the sign of a clock that stays on may turn (edges of 1, 5, 9 ps in a slot of 14.5 ps):
       python p2_cell8.py E <friction ps>"""
import json
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kin8 as k8

k8.torch.set_num_threads(1)
part, tau = sys.argv[1], float(sys.argv[2])
t2 = {0.85: "85", 0.40: "40"}[tau]
A0 = k8.NOMS[tau]
H, L = (1.0, 0.2), (-0.2, 1.0)
grid = dict(dx=4.9, dt=0.005, dp=0.25) if part in "AB" else dict(dx=7.3, dt=0.005, dp=1 / 3)       # C, D, E ask for small differences between slots: coarser grid (step within 1 %, t_grid8.py)
T_BEG = time.strftime("%Y-%m-%d %H:%M:%S")


def say(s):
    print(s, flush=True)


def store(o, rows, extra):
    d = dict(part=part, tau=tau, clock=A0, grid=dict(grid), rows=rows, S=k8.cx(o["S"]), S0=o["S0"].tolist(), S2=k8.cx(o["S2"]), T=o["T"].tolist(), Tmax=o["Tmax"].tolist(), P=o["P"].tolist(), Pmean=o["Pmean"].tolist(), u=o["u"].tolist(), nmin=o["nmin"].tolist(), nmax=o["nmax"].tolist(),
             trace_t=o["tt"].tolist(), trace_T=np.round(o["tT"], 1).tolist(), seconds=o["seconds"], steps=o["steps"], begun=T_BEG, written=time.strftime("%Y-%m-%d %H:%M:%S"), program="kin8.py", label="in-model, one program (kinetic)")
    d.update(extra)
    json.dump(d, open(os.path.join(HERE, "p2_cell8_%s_%s.json" % (part, t2)), "w"))


if part == "A":
    G = (0.15, 0.25, 1 / 3, 0.5, 2 / 3, 0.8, 1.0)
    rows = [dict(name="%s g %.3f" % (n, g), lam=lv, g=g, tc=2.5) for g in G for n, lv in (("H", H), ("L", L))]
    rows += [dict(name="inner +1.0 outer 0.6", lam=(1.0, 0.6), g=1.0, tc=2.5), dict(name="inner -0.2 outer 0.6", lam=(-0.2, 0.6), g=1.0, tc=2.5), dict(name="inner -0.2 outer 0.2", lam=(-0.2, 0.2), g=1.0, tc=2.5), dict(name="inner +1.0 outer 1.0", lam=(1.0, 1.0), g=1.0, tc=2.5),
             dict(name="H inner +0.05", lam=(1.05, 0.2), g=1.0, tc=2.5), dict(name="L inner +0.05", lam=(-0.15, 1.0), g=1.0, tc=2.5)]
    rows += [dict(name="%s cooling %g ps" % (n, tc), lam=lv, g=1.0, tc=tc) for tc in (5.0, 10.0) for n, lv in (("H", H), ("L", L))]
    a = k8.Arm8([dict(lam=r["lam"], A=A0 * r["g"], tc=r["tc"]) for r in rows], tau=tau, **grid)
    o = a.go(k8.bursts(np.ones((len(rows), 1))), 10.6, reads=[10.6, 9.6, 8.6], log=True, trace=False)
    store(o, rows, dict(reads=[10.6, 9.6, 8.6]))
    ix = {r["name"]: i for i, r in enumerate(rows)}
    S = o["S"]
    st = S[ix["H g 1.000"], 0] - S[ix["L g 1.000"], 0]
    say("friction %.2f ps, %d rows, %.0f s ; step %.4f at %.1f deg ; T %.0f / %.0f K (L / H), power %.1f / %.1f uW ; speed up to %.3f, density %.3f to %.3f" % (tau, len(rows), o["seconds"], abs(st), k8.deg(st), o["T"][ix["L g 1.000"], 0], o["T"][ix["H g 1.000"], 0], o["P"][ix["L g 1.000"], 0] * 1e6, o["P"][ix["H g 1.000"], 0] * 1e6, o["u"].max(), o["nmin"].min(), o["nmax"].max()))
    say("size of the clock g: read of a cell u along the axis, w across (steps), power per cell uW, T of L and H")
    for g in G:
        h, l = ix["H g %.3f" % g], ix["L g %.3f" % g]
        v = (S[h, 0] - S[l, 0]) / st
        say("   g %.3f: u %.4f, w %+.4f ; %.1f uW ; %.0f, %.0f K ; mean of the last three periods u %.4f" % (g, v.real, v.imag, (o["P"][h, 0] + o["P"][l, 0]) * 1e6, o["T"][l, 0], o["T"][h, 0], ((S[h] - S[l]).mean() / (S[ix["H g 1.000"]] - S[ix["L g 1.000"]]).mean()).real))
    say("weight on the inner gate alone (outer gates of both arms at one level): share of the step, angle")
    for nm, h, l in (("+0.2", "H g 1.000", "inner -0.2 outer 0.2"), ("+0.6", "inner +1.0 outer 0.6", "inner -0.2 outer 0.6"), ("+1.0", "inner +1.0 outer 1.0", "L g 1.000")):
        v = (S[ix[h], 0] - S[ix[l], 0]) / st
        say("   outer %s: %.4f of the step, %+.1f deg ; T %.0f / %.0f K ; power %.1f + %.1f uW" % (nm, abs(v), k8.deg(v), o["T"][ix[l], 0], o["T"][ix[h], 0], o["P"][ix[l], 0] * 1e6, o["P"][ix[h], 0] * 1e6))
    for nm, b in (("H", "H g 1.000"), ("L", "L g 1.000")):
        v = (S[ix[nm + " inner +0.05"], 0] - S[ix[b], 0]) / st / 5
        say("   inner gate of %s by 0.01 of level: %+.5f along, %+.5f across, steps" % (nm, v.real, v.imag))
    for tc in (5, 10):
        v = (S[ix["H cooling %d ps" % tc], 0] - S[ix["L cooling %d ps" % tc], 0]) / st
        say("   %d ps of cooling: step %.4f of that at 2.5 ps, turned by %+.1f deg ; T %.0f / %.0f K ; power %.1f + %.1f uW" % (tc, abs(v), k8.deg(v), o["T"][ix["L cooling %d ps" % tc], 0], o["T"][ix["H cooling %d ps" % tc], 0], o["P"][ix["L cooling %d ps" % tc], 0] * 1e6, o["P"][ix["H cooling %d ps" % tc], 0] * 1e6))
if part == "B":
    ref = json.load(open(os.path.join(HERE, "p2_cell8_A_%s.json" % t2)))
    c = lambda z: complex(*z)
    nm = [r["name"] for r in ref["rows"]]
    SH, SL = c(ref["S"][nm.index("H g 1.000")][0]), c(ref["S"][nm.index("L g 1.000")][0])
    st = SH - SL
    res = {}
    for eps in (-0.01, 0.01):
        a = k8.Arm8([dict(lam=H, A=A0), dict(lam=L, A=A0)], scale=0.76 * (1 + eps), tau=tau, **grid)
        o = a.go(k8.bursts(np.ones((2, 1))), 10.6, reads=[10.6], trace=False)
        z = o["S"][:, 0]
        res[eps] = dict(S=k8.cx(z), dH=k8.cx([(z[0] - SH) / st])[0], dL=k8.cx([(z[1] - SL) / st])[0], N=a.N, dx=a.dx, seconds=o["seconds"])
        say("friction %.2f ps, arm %+.0f %% long: a zero cell with this arm as P reads, zero-high %+.4f along, %+.4f across ; zero-low %+.4f, %+.4f steps (hot arm, kinetic) ; %.0f s" % (tau, 100 * eps, *res[eps]["dH"], *res[eps]["dL"], o["seconds"]))
    json.dump(dict(tau=tau, step=[st.real, st.imag], eps={str(k): v for k, v in res.items()}, written=time.strftime("%Y-%m-%d %H:%M:%S"), label="in-model, one program (kinetic)"), open(os.path.join(HERE, "p2_cell8_B_%s.json" % t2), "w"), indent=1)
if part == "C":
    SEQ = {"on on on": (1, 1, 1), "off on on": (0, 1, 1), "off off on": (0, 0, 1), "on off on": (1, 0, 1), "on minus on": (1, -1, 1)}
    rows, gate = [], []
    for q, g in SEQ.items():
        for n, lv in (("H", H), ("L", L)):
            rows.append(dict(seq=q, level=n, lam=lv, tc=10.0, gate=g))
            gate.append(g)
    a = k8.Arm8([dict(lam=r["lam"], A=A0, tc=r["tc"]) for r in rows], tau=tau, **grid)
    rd = [s * k8.SLOT + 10.6 for s in range(3)]
    o = a.go(k8.bursts(gate), rd[-1], reads=rd, log=True)
    store(o, rows, dict(reads=rd))
    ix = {(r["seq"], r["level"]): i for i, r in enumerate(rows)}
    S = o["S"]
    cold = {0: "on on on", 1: "off on on", 2: "off off on"}
    say("friction %.2f ps, 10 ps of cooling: read of a cell against the cold step of the same slot" % tau)
    for q in SEQ:
        for s in range(3):
            c = S[ix[cold[s], "H"], s] - S[ix[cold[s], "L"], s]
            v = (S[ix[q, "H"], s] - S[ix[q, "L"], s]) / c
            say("   %-12s slot %d gate %+d: %+.4f %+.4fi steps ; T %.0f / %.0f K" % (q, s, SEQ[q][s], v.real, v.imag, o["T"][ix[q, "L"], s], o["T"][ix[q, "H"], s]))
if part == "D":
    out = {}
    for kind, slot, seqs in (("stays on", 6.0, {"+++++": (1, 1, 1, 1, 1), "+++-+": (1, 1, 1, -1, 1), "++-++": (1, 1, -1, 1, 1), "+-+-+": (1, -1, 1, -1, 1)}),
                             ("bursts", 6.0, {"11111": (1, 1, 1, 1, 1), "11101": (1, 1, 1, 0, 1), "11001": (1, 1, 0, 0, 1), "00001": (0, 0, 0, 0, 1)})):
        rows, gate = [], []
        for q, g in seqs.items():
            for n, lv in (("H", H), ("L", L)):
                rows.append(dict(kind=kind, slot=slot, seq=q, level=n, lam=lv, tc=2.5, gate=g))
                gate.append(g)
        gate = np.array(gate, float)
        ns = gate.shape[1]
        a = k8.Arm8([dict(lam=r["lam"], A=A0, tc=2.5) for r in rows], tau=tau, **grid)
        if kind == "stays on":
            env = k8.stays_on(gate, slot)
            rd = [k8.T_ON + (s + 1) * slot for s in range(ns)]                  # the read is the last period of the slot
        else:
            def env(t, gate=gate, slot=slot):                                  # lane design's "a burst in every slot": edges of 1 ps, the read ends 1 ps before the slot does
                s = min(max(int((t - k8.T_ON) // slot), 0), gate.shape[1] - 1)
                loc = t - k8.T_ON - s * slot
                return gate[:, s] * (k8.smooth(loc / 1.0) * (1 - k8.smooth((loc - (slot - 1.0)) / 1.0)))
            rd = [k8.T_ON + (s + 1) * slot - 1.0 for s in range(ns)]
        o = a.go(env, rd[-1], reads=rd, log=True)
        ix = {(r["seq"], r["level"]): i for i, r in enumerate(rows)}
        S = o["S"]
        # reads against the carrier: a slot of 6 ps holds a whole number of periods, so all slots have the same phase
        first = list(seqs)[0]
        ref = S[ix[first, "H"], -1] - S[ix[first, "L"], -1]
        say("friction %.2f ps, %s, slot %.2f ps: steady step %.4f at %.1f deg ; mean power of a cell %.1f uW ; T at the last read %.0f / %.0f K" % (tau, kind, slot, abs(ref), k8.deg(ref), (o["Pmean"][ix[first, "H"]] + o["Pmean"][ix[first, "L"]]) * 1e6, o["T"][ix[first, "L"], -1], o["T"][ix[first, "H"], -1]))
        for q in seqs:
            v = (S[ix[q, "H"]] - S[ix[q, "L"]]) / ref
            say("   %s: " % q + "  ".join("%+.4f%+.4fi" % (z.real, z.imag) for z in v))
        out["%s %.2f" % (kind, slot)] = dict(rows=rows, S=k8.cx(S), S0=o["S0"].tolist(), T=o["T"].tolist(), P=o["P"].tolist(), Pmean=o["Pmean"].tolist(), reads=rd, seconds=o["seconds"], trace_t=o["tt"].tolist(), trace_T=np.round(o["tT"], 1).tolist())
        json.dump(dict(tau=tau, clock=A0, cases=out, written=time.strftime("%Y-%m-%d %H:%M:%S"), label="in-model, one program (kinetic)"), open(os.path.join(HERE, "p2_cell8_D_%s.json" % t2), "w"))
if part == "E":
    # how slowly may the sign of a clock that stays on turn?  Slot 14.49 ps, edge 1, 5 and 9 ps, sign turned or not; read = last period of the second slot
    out = {}
    for edge in (1.0, 5.0, 9.0):
        seqs = {"++": (1, 1), "-+": (-1, 1)}
        rows, gate = [], []
        for q, g in seqs.items():
            for n, lv in (("H", H), ("L", L)):
                rows.append(dict(edge=edge, seq=q, level=n, lam=lv, tc=2.5, gate=g))
                gate.append(g)
        a = k8.Arm8([dict(lam=r["lam"], A=A0, tc=2.5) for r in rows], tau=tau, **grid)
        slot = 14.5                                                            # 2900 steps, so that all reads have the same phase of the carrier up to half a period
        rd = [k8.T_ON + 2 * slot]
        o = a.go(k8.stays_on(gate, slot, edge=edge), rd[-1], reads=rd, log=False)
        S = o["S"][:, 0]
        ref, v = S[0] - S[1], S[2] - S[3]
        r = v / ref
        out["%.0f" % edge] = dict(rows=rows, S=k8.cx(S), after_a_turn_over_steady=[r.real, r.imag], T=o["T"][:, 0].tolist(), seconds=o["seconds"])
        say("friction %.2f ps, slot %.2f ps, edge of the sign %.0f ps: read after a turn against the read without one: %+.4f %+.4fi steps (off by %.4f) ; T %s K ; %.0f s" % (tau, slot, edge, r.real, r.imag, abs(r - 1), " ".join("%.0f" % x for x in o["T"][:, 0]), o["seconds"]))
        json.dump(dict(tau=tau, clock=A0, slot=slot, cases=out, written=time.strftime("%Y-%m-%d %H:%M:%S"), label="in-model, one program (kinetic)"), open(os.path.join(HERE, "p2_cell8_E_%s.json" % t2), "w"))
