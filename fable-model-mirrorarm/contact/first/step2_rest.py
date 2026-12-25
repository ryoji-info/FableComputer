# -*- coding: utf-8 -*-
"""Step 2 of PLAN.md with the first code: noise at rest.  No clock, no drift, each bit level held, 8 rows of 17 slots per level and contact, noise of Part VI's size
(0.0038: 256 tones, as g3_row.py makes it), seeds 7900000 + 10000 r + 1000 l + k.  From the drain phasors of slots 1 to 16 at the five read ends: the root mean
square of the real and of the imaginary part over rows and slots, divided by the noise size, k(R, level).
At 57.2 ohm um the same rows (same seeds) run with twice the noise: k must not change.
Beside it k_exp, the value that k has on average over the noise phases: from the answer of the cell to one short push of the density at the source end (its spectrum
gives the answer H(f) to every tone), k_exp^2 = half the sum over the tones of |H(f) F(f) / 16|^2, F = what the phasor over one carrier period makes of a tone.
Its difference from k has two parts: the chance of 8 rows, and 1 to 3 % because the stress condition at x = 0 is there only while fluid flows in, so that the answer
to many tones is not the sum of the answers to each (check_rest.py, check_rest_linear.py).
usage: step2_rest.py run (writes rest_first.json; graphics processor unless HA_DEVICE says cpu) | step2_rest.py read"""
import json, math, os, sys, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "rest_first.json")
V = json.load(open(os.path.join(HERE, "..", "common", "plan_values.json"), encoding="utf-8")); RS = V["contact_ohm_um"]; LEV = [V["levels"]["bit0"], V["levels"]["bit1"]]
A0 = V["noise_size_part_vi"]["first"]; TR5 = [38.864, 42.864, 46.864, 50.864, 54.864]


def run():
    if os.path.exists(OUT):
        print("rest_first.json is there already"); return read()
    os.environ.setdefault("HA_DEVICE", "cuda")
    import contact_first as C, held as H
    C.torch.set_num_threads(2)
    import g2_row, g3_row
    E = C.E
    rows = [dict(contact=R, bit=l, level=LEV[l], size=A0, row=k, seed=7900000 + 10000 * r + 1000 * l + k) for r, R in enumerate(RS) for l in (0, 1) for k in range(8)]
    rows += [dict(contact=57.2, bit=l, level=LEV[l], size=2 * A0, row=k, seed=7900000 + 10000 * RS.index(57.2) + 1000 * l + k) for l in (0, 1) for k in range(8)]
    CPH = np.array([np.exp(1j * g2_row.tone_phases(x["seed"])) for x in rows]).T; nA = np.array([x["size"] for x in rows])

    def noise(t):                                                           # as noise() in g3_row.main
        return ((np.exp(1j * 2 * np.pi * np.outer(t, g3_row.NF)) @ CPH).imag * (nA / 16.0)[None])[:, :, None]
    r = H.run_held([dict(J=0.0, s=x["level"], R=x["contact"]) for x in rows], nsl=17, graph=True, noise=noise)
    print("%s noise at rest: %d rows of 17 slots, %.0f s, dead %d" % (time.strftime("%H:%M:%S"), len(rows), r["seconds"], r["dead"].sum()), flush=True)
    # the answer to one push
    q = [dict(contact=R, bit=l) for R in RS for l in (0, 1)]; T0, W, a = 30.0, 0.4, 1e-3
    p = H.run_held([dict(J=0.0, s=LEV[x["bit"]], R=x["contact"]) for x in q], nsl=3, graph=True, keep=True, Tset=0.0,
                   noise=lambda t: np.repeat((a * np.exp(-((t - T0) / W) ** 2) * np.sin(E.W0 * (t - T0)))[:, None, None], len(q), 1))
    t, y = p["t"], p["y"]; dt = t[1] - t[0]
    ex = np.exp(-1j * 2 * np.pi * np.outer(g3_row.NF, t)) * dt
    Hf = (ex @ y) / (ex @ (a * np.exp(-((t - T0) / W) ** 2) * np.sin(E.W0 * (t - T0))))[:, None]                    # (tone, row)
    # F: the phasor of L.ph (one carrier period, mean removed) of a tone Im(Y exp(i w t)):  Z = Y f1 - conj(Y) f2 (times phases); its quadratures have the mean square (|f1|^2 + |f2|^2) |Y|^2 / 2
    n = int(round(E.TC / dt)); tt = (np.arange(n) + 0.5) * E.TC / n; e = np.exp(-1j * E.W0 * tt); e = e - e.mean()
    f1 = np.array([np.mean(e * np.exp(1j * 2 * np.pi * f * tt)) for f in g3_row.NF]); f2 = np.array([np.mean(e * np.exp(-1j * 2 * np.pi * f * tt)) for f in g3_row.NF])
    kexp = np.sqrt(0.5 * ((np.abs(Hf) / 16) ** 2 * (np.abs(f1) ** 2 + np.abs(f2) ** 2)[:, None]).sum(0))
    json.dump(dict(what="noise at rest, first code with a contact: drain phasors Z[read end][slot] of rows with noise only", time=time.strftime("%Y-%m-%d %H:%M:%S"), device=str(C.G.DEV), read_ends=TR5, noise_size=A0,
                   rows=[dict(x, Zre=r["Z"][i].real.tolist(), Zim=r["Z"][i].imag.tolist(), umax=float(r["umax"][i]), dead=bool(r["dead"][i])) for i, x in enumerate(rows)],
                   expected=[dict(x, k_exp=float(kexp[i]), H_at_carrier=float(np.abs(Hf[:, i])[127:129].mean())) for i, x in enumerate(q)]), open(OUT, "w"))
    read()


def k_of(rows):
    """rms of the real and of the imaginary part over rows and slots 1 ... 16, per read end, in units of the noise size, and over both and all read ends"""
    Z = np.array([(np.array(x["Zre"]) + 1j * np.array(x["Zim"]))[:, 1:] / x["size"] for x in rows])
    re, im = np.sqrt((Z.real ** 2).mean((0, 2))), np.sqrt((Z.imag ** 2).mean((0, 2)))
    return re, im, float(np.sqrt((np.abs(Z) ** 2).mean() / 2))


def read():
    D = json.load(open(OUT, encoding="utf-8")); ex = {(x["contact"], x["bit"]): x["k_exp"] for x in D["expected"]}; tab = {}; out = []
    print("k(R, level) = rms of a quadrature of the drain phasor / noise size, noise only, 8 rows x 16 slots; 'all' over the five read ends and both quadratures")
    print("| contact | bit | real part at the five read ends | imaginary part | all | expected over all phases | k / expected |")
    for R in RS:
        for l in (0, 1):
            re, im, k = k_of([x for x in D["rows"] if x["contact"] == R and x["bit"] == l and x["size"] == A0]); tab[R, l] = k
            print("| %g | %d | %s | %s | %.3f | %.3f | %.3f |" % (R, l, " ".join("%.3f" % v for v in re), " ".join("%.3f" % v for v in im), k, ex[R, l], k / ex[R, l]))
            out.append(dict(contact=R, bit=l, k=k, k_real=re.tolist(), k_imag=im.tolist(), k_expected=ex[R, l]))
    print("\nboth bit states together (mean square), and the ratio that rule B of PLAN.md needs\n| contact | k(R) | k(0)/k(R) | k_exp(R) | k_exp(0)/k_exp(R) |")
    m = lambda f, R: math.sqrt(0.5 * (f[R, 0] ** 2 + f[R, 1] ** 2)); both = []
    for R in RS:
        print("| %g | %.4f | %.4f | %.4f | %.4f |" % (R, m(tab, R), m(tab, RS[0]) / m(tab, R), m(ex, R), m(ex, RS[0]) / m(ex, R)))
        both.append(dict(contact=R, k=m(tab, R), k0_over_k=m(tab, RS[0]) / m(tab, R), k_expected=m(ex, R), k0_over_k_expected=m(ex, RS[0]) / m(ex, R)))
    print("\ntwice the noise at 57.2 ohm um, same seeds")
    for l in (0, 1):
        k2 = k_of([x for x in D["rows"] if x["contact"] == 57.2 and x["bit"] == l and x["size"] > 1.5 * A0])[2]
        print("  bit %d: k = %.4f with 0.0038, %.4f with 0.0076, difference %+.2f %%" % (l, tab[57.2, l], k2, 100 * (k2 / tab[57.2, l] - 1))); out.append(dict(contact=57.2, bit=l, k_with_twice_the_noise=k2))
    print("largest fluid speed of a row %.4f; rows that failed %d" % (max(x["umax"] for x in D["rows"]), sum(x["dead"] for x in D["rows"])))
    if "k" not in D:                                                       # once, at the end of the run; reading again changes nothing
        D["k"] = out; D["k_both_states"] = both; json.dump(D, open(OUT, "w"))


if __name__ == "__main__":
    dict(run=run, read=read)[sys.argv[1]]()
