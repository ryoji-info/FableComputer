# -*- coding: utf-8 -*-
"""Small signal for the drift gain (step 1 of PLAN.md): clock 0.002 through the top gate, levels 0, -0.20, +0.40, bias 0, 0.5 and 0.7 of this code's threshold
(0.11950), all nine contacts.  The clock stays on (no slot window) for 14 slots after 150 units of settling, so that a cell near its threshold can come to rest;
the drain phasor is taken at the read end 42.864 of every slot, and the last two are compared.  The same rows with the slot window (three slots, the third read, as the
held bit states) are stored beside them: in a slot a cell with much drift has not come to rest.
Gain in dB = 20 log10 |Z(bias)| / |Z(no bias)| at the same contact and level.
Against a linear solution of the same equations, written here from Appendix A.1 (numpy, frequency domain, three waves in each stretch, sharp stretch boundaries, level 0).
usage: small_signal.py run    (graphics processor, writes small_first.json)       small_signal.py read"""
import cmath, json, math, os, sys, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, os.environ.get("SMALL_OUT", "small_first.json"))
V = json.load(open(os.path.join(HERE, "..", "common", "plan_values.json"), encoding="utf-8")); SS = V["small_signal"]; RS = V["contact_ohm_um"]
JTH, NS = 0.11950, 14


def rows_of():
    return [dict(bias=f, level=s, contact=R) for f in SS["bias_of_threshold"] for s in SS["levels"] for R in RS]


def run():
    if os.path.exists(OUT) and json.load(open(OUT, encoding="utf-8")).get("complete"):
        print("small_first.json is there already"); return
    os.environ.setdefault("HA_DEVICE", "cuda")
    import held as H
    H.C.torch.set_num_threads(2); dev = str(H.C.G.DEV)
    rows = rows_of(); q = [dict(J=x["bias"] * JTH, A=SS["clock"], s=x["level"], R=x["contact"]) for x in rows]; res = []
    for n in [int(x) for x in os.environ.get("SMALL_CELLS", "99,199").split(",")]:
        c = H.run_held(q, N=n, nsl=NS, cont=True, graph=True); print("%s continuous clock, %d cells: %.0f s, dead %d" % (time.strftime("%H:%M:%S"), n, c["seconds"], c["dead"].sum()), flush=True)
        w = H.run_held(q, N=n, nsl=3, graph=True); print("%s slot window, %d cells: %.0f s, dead %d" % (time.strftime("%H:%M:%S"), n, w["seconds"], w["dead"].sum()), flush=True)
        for i, x in enumerate(rows):
            z = c["Z"][i, 1]; two = abs(z[-1] - z[-2]) / abs(z[-1])
            res.append(dict(x, cells=n, clock=SS["clock"], J=x["bias"] * JTH, Z=[z[-1].real, z[-1].imag], Z_by_slot=[[v.real, v.imag] for v in z], change_of_last_slot=float(two), steady=bool(two < 1e-3), umax=float(c["umax"][i]),
                            Z_slot=[[v.real, v.imag] for v in w["Z"][i, :, 2]], dead=bool(c["dead"][i]), device=dev))
        json.dump(dict(what="small signal, first code with a contact; Z: continuous clock, last of %d slots, read end 42.864; Z_slot: slot window, third slot, the five read ends" % NS, complete=n == 199, time=time.strftime("%Y-%m-%d %H:%M:%S"), rows=res), open(OUT, "w"), indent=0)


def linear(J, R, stress_free=True, w=None, clock=1.0, noise=0.0):
    """drain phasor h(L) - h_ref(L) per unit of clock (top gate) and noise at the source end; level 0.  J > 0: two conditions at the source end (contact law, P = 0).
    J = 0: only two waves are left; stress_free: the contact law holds for K e - P (P falls to zero in a layer without thickness), else for K e (no condition on P)."""
    w = w or 2 * math.pi * 0.247350; tau, nu0, tee = 3.4359, 0.01544, 0.3356; N = nu0 / (1 + 1j * w * tee); Z = R / 169.75
    lens = [136.056 / 576.62, 85.290 / 576.62, 136.056 / 576.62]; Ks = [0.361032, 0.430922, 0.361032]
    lam, vec = [], []                                    # e = exp(lam x); vec: (e, c, P) of a wave with e = 1
    for K in Ks:
        r = np.roots([N * J, K - J * J + 1j * w * N, -(2j * w * J + J / tau), w * w - 1j * w / tau]) if J else np.roots([K + 1j * w * N, 0, w * w - 1j * w / tau])
        lam.append(r); vec.append([(1.0, -1j * w / l, -N * (1j * w + J * l)) for l in r])
    n = len(lam[0]); A = np.zeros((3 * n, 3 * n), complex); b = np.zeros(3 * n, complex); row = 0

    def put(st, x, f, rhs=0.0, sign=1.0):
        for j in range(n):
            e, c, P = vec[st][j]; A[row, st * n + j] += sign * f(Ks[st], e, c, P) * np.exp(lam[st][j] * x)
        b[row] += rhs
    if J:
        put(0, 0.0, lambda K, e, c, P: K * e + Z * c, Ks[0] * (clock + noise)); row += 1
        put(0, 0.0, lambda K, e, c, P: P); row += 1
    else:
        put(0, 0.0, lambda K, e, c, P: K * e + Z * c - (P if stress_free else 0), Ks[0] * (clock + noise)); row += 1
    for i in (0, 1):
        fs = [(lambda K, e, c, P: c, 0.0), (lambda K, e, c, P: K * e - P, (Ks[i] - Ks[i + 1]) * clock)] + ([(lambda K, e, c, P: e, 0.0)] if J else [])
        for f, rhs in fs:
            put(i, lens[i], f, rhs); put(i + 1, 0.0, f, 0.0, -1.0); row += 1
    put(2, lens[2], lambda K, e, c, P: c); row += 1
    a = np.linalg.solve(A, b)
    return complex(sum(a[2 * n + j] * np.exp(lam[2][j] * lens[2]) for j in range(n)) - clock)


def read():
    D = json.load(open(OUT, encoding="utf-8"))["rows"]; g = {(r["bias"], r["level"], r["contact"], r["cells"]): r for r in D}
    dB = lambda a, b: 20 * math.log10(abs(a) / abs(b)); Z = lambda *k: complex(*g[k]["Z"]); W = lambda *k: complex(*g[k]["Z_slot"][1])
    A = SS["clock"]; hd = " | ".join("%g" % R for R in RS)
    print("answer |Z| / clock with the clock always on (last of %d slots), 99 grid cells\n| level | bias | %s |" % (NS, hd))
    for s in SS["levels"]:
        for f in SS["bias_of_threshold"]:
            print("| %+.2f | %.1f | %s |" % (s, f, " | ".join("%.3f%s" % (abs(Z(f, s, R, 99)) / A, "" if g[f, s, R, 99]["steady"] else " (not steady: %.1e)" % g[f, s, R, 99]["change_of_last_slot"]) for R in RS)))
    print("\ndrift gain in dB, clock always on (199 grid cells in brackets)\n| level | bias | %s |" % hd)
    for s in SS["levels"]:
        for f in SS["bias_of_threshold"][1:]:
            print("| %+.2f | %.1f | %s |" % (s, f, " | ".join("%+.2f (%+.2f)" % tuple(dB(Z(f, s, R, n), Z(0.0, s, R, n)) for n in (99, 199)) for R in RS)))
    print("\nthe same in a slot (third slot, read end 42.864), 99 grid cells\n| level | bias | %s |" % hd)
    for s in SS["levels"]:
        for f in SS["bias_of_threshold"][1:]:
            print("| %+.2f | %.1f | %s |" % (s, f, " | ".join("%+.2f" % dB(W(f, s, R, 99), W(0.0, s, R, 99)) for R in RS)))
    ns = [r for r in D if not r["steady"]]
    print("\nrows that are not steady (last two slots differ by more than 1e-3): %d of %d%s" % (len(ns), len(D), "".join("\n   bias %.1f, level %+.2f, contact %g, %d cells: %.1e, sizes by slot %s" % (r["bias"], r["level"], r["contact"], r["cells"], r["change_of_last_slot"], " ".join("%.2e" % abs(complex(*z)) for z in r["Z_by_slot"][-6:])) for r in ns)))
    print("\nagainst the linear solution, level 0: size and phase of the answer, first code against it (99 cells; 199 cells)\n| bias | contact | linear | first code, 99 | 199 | size, 99 | size, 199 | phase, 99 | phase, 199 | drift gain: linear | 99 | 199 |")
    big = {99: 0.0, 199: 0.0}
    for f in SS["bias_of_threshold"]:
        for R in RS:
            z = linear(f * JTH, R); v = [Z(f, 0.0, R, n) / A for n in (99, 199)]; z0 = linear(0.0, R)
            for n, x in zip((99, 199), v):
                big[n] = max(big[n], abs(x / z - 1)) if f else big[n]
            print("| %.1f | %g | %.4f%s | %.4f | %.4f | %+.2f %% | %+.2f %% | %+.2f | %+.2f | %s |" % (f, R, abs(z), "" if f else " (%.4f)" % abs(linear(0.0, R, False)), abs(v[0]), abs(v[1]), *[100 * (abs(x) / abs(z) - 1) for x in v], *[math.degrees(cmath.phase(x / z)) for x in v],
                  "%+.2f | %+.2f | %+.2f" % (dB(z, z0), *[dB(Z(f, 0.0, R, n), Z(0.0, 0.0, R, n)) for n in (99, 199)]) if f else "| | "))
    print("largest difference from the linear solution with drift: %.2f %% on 99 cells, %.2f %% on 199 (complex, relative)" % (100 * big[99], 100 * big[199]))
    print("without drift the flow at the end turns every half period and the conditions with it, so there the linear solution has two forms: the first number takes P = 0 at the end, the one in brackets no condition on P")


if __name__ == "__main__":
    dict(run=run, read=read)[sys.argv[1]]()
