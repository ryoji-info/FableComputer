# -*- coding: utf-8 -*-
"""Builds held_second.json, small_second.json and rest_second.json from the raw batches (raw/*.json, written by runs.py) and prints the tables of the report.  numpy only.
usage: python tables.py [held] [small] [rest] [json]      (json: write the three files as well; without a name: everything that is there)
       python tables.py summary                           (one table from the three json files)
Drain phasor Z: fit of the drain density over the carrier period that ends at the read end, in units of the rest density.  Slots count from 0."""
import cmath, hashlib, json, math, os, sys
os.environ.setdefault("OMP_NUM_THREADS", "2"); os.environ.setdefault("MKL_NUM_THREADS", "2"); os.environ.setdefault("OPENBLAS_NUM_THREADS", "2")
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); PL = json.load(open(os.path.join(HERE, "..", "common", "plan_values.json"), encoding="utf-8"))
CONT, LEV, DES = PL["contact_ohm_um"], [PL["levels"]["bit0"], PL["levels"]["bit1"]], PL["designs"]
RT = [38.864, 42.864, 46.864, 50.864, 54.864]; J1, J0 = 1, 0                     # read ends 42.864 and 38.864
PUB = dict(N=0.140, D=0.060); NAME = dict(N="N, no drift", D="D, drift 0.5 of the threshold")
raw = lambda n: json.load(open(os.path.join(HERE, "raw", n + ".json"), encoding="utf-8")) if os.path.exists(os.path.join(HERE, "raw", n + ".json")) else None
deg = lambda a, b: math.degrees(cmath.phase(b / a)); C = lambda z: complex(*z)
OUT = []
clean = lambda s: s.replace("+nan %", "-").replace("+nan", "nan").replace("nan (nan)", "no result").replace("(nan)", "").replace("nan", "no result")                  # a state that blew up has no result


def p(*a):
    s = " ".join(str(x) for x in a); s = clean(s) if "nan" in s and s.startswith("|") else s; print(s); OUT.append(s)


def write(name, obj):
    fn = os.path.join(HERE, name)
    if "json" in sys.argv:
        json.dump(obj, open(fn, "w"), indent=0)
        p("%s: %d rows, SHA-256 %s" % (name, len(obj["rows"]), hashlib.sha256(open(fn, "rb").read()).hexdigest()))


# ---------------------------------------------------------------- step 1, held states
def held():
    rows = []
    for n in (240, 480):
        d = raw("held_%d" % n)
        for r in d["rows"] if d else []:
            rows.append(dict(design=r["design"], contact=r["contact"], clock=r["clock"], bit=r["bit"], level=LEV[r["bit"]], cells=d["cells"], variant=r["variant"], J=r["J"], Z=r["Z"][2], umax=r["umax_all"], umax_x0=r["umax_x0"], blown_up=r["bad"],
                             change_from_slot_1=[abs(C(a) - C(b)) for a, b in zip(r["Z"][2], r["Z"][1])]))
    if not rows:
        return
    ok = [r for r in rows if not r["blown_up"]]; big = lambda rr, j: max((r["change_from_slot_1"][j], "%s, %g ohm um, clock %.3f, bit %d" % (r["design"], r["contact"], r["clock"], r["bit"])) for r in rr); pub = [r for r in ok if r["clock"] == PUB[r["design"]]]
    p("\n### Held states: %d rows, %d of them without a result" % (len(rows), len(rows) - len(ok)))
    for r in rows:
        if r["blown_up"]:
            p("no result: %s, contact %g ohm um, clock %.3f, bit %d, %s, %d grid cells" % (r["design"], r["contact"], r["clock"], r["bit"], r["variant"], r["cells"]))
    p("third slot against the second at the read ends 38.864 and 42.864: the wave changes by at most %.1e (%s) and %.1e (%s); at the published clocks by at most %.1e and %.1e" % (*big(ok, 0), *big(ok, 1), big(pub, 0)[0], big(pub, 1)[0]))
    write("held_second.json", dict(what="Part VI's second code with a contact at the source end: held bit states without noise, three slots, the third one read (step 1 of the plan)",
                                   units="Z: drain phasor of the density in units of the rest density [re, im] at the five read ends; contact in ohm um; umax: largest fluid speed in the grid cells over the whole run in units of 2.3312e6 m/s; umax_x0: the same at x = 0 itself",
                                   read_ends=RT, slot=58.581193853837874, threshold=0.119222, rows=rows))
    D = {(r["design"], r["contact"], r["clock"], r["bit"], r["cells"], r["variant"]): r for r in rows}
    Z = lambda d, r, c, b, j=J1, n=240, v="main": C(D[d, r, c, b, n, v]["Z"][j]); U = lambda d, r, c, j=J1, n=240, v="main": abs(Z(d, r, c, 1, j, n, v) - Z(d, r, c, 0, j, n, v))
    have = lambda *k: k in D
    for d in "ND":
        cl = DES[d]["held_clocks"]; head = "| contact (ohm um) | " + " | ".join("%.3f" % c + (" (published)" if c == PUB[d] else "") for c in cl) + " |\n|---|" + "---|" * len(cl)
        if not have(d, 57.2, cl[0], 0, 240, "main"):
            continue
        def tab(title, f):
            p("\n**%s, %s**\n" % (NAME[d], title)); p(head)
            for r in CONT:
                p("| %g | " % r + " | ".join(clean(f(r, c)) for c in cl) + " |")
        tab("wave for unequal bits, read end 42.864 (38.864)", lambda r, c: "%.4f (%.4f)" % (U(d, r, c), U(d, r, c, J0)))
        tab("wave for unequal bits in % of the same clock without a contact, read end 42.864 (38.864); - where the state without a contact has no result", lambda r, c: "%.1f (%.1f)" % (100 * U(d, r, c) / U(d, 0, c), 100 * U(d, r, c, J0) / U(d, 0, c, J0)) if U(d, 0, c) == U(d, 0, c) else "-")
        tab("wave for unequal bits in %% of the published clock %.3f without a contact, read end 42.864 (38.864)" % PUB[d], lambda r, c: "%.1f (%.1f)" % (100 * U(d, r, c) / U(d, 0, PUB[d]), 100 * U(d, r, c, J0) / U(d, 0, PUB[d], J0)))
        tab("sizes of the drain wave, bit 0 / bit 1, read end 42.864", lambda r, c: "%.4f / %.4f" % tuple(abs(Z(d, r, c, b)) for b in (0, 1)))
        tab("sizes of the drain wave, bit 0 / bit 1, read end 38.864", lambda r, c: "%.4f / %.4f" % tuple(abs(Z(d, r, c, b, J0)) for b in (0, 1)))
        tab("angle from bit 0 to bit 1 in degrees, read end 42.864 (38.864)", lambda r, c: "%.1f (%.1f)" % (deg(Z(d, r, c, 0), Z(d, r, c, 1)), deg(Z(d, r, c, 0, J0), Z(d, r, c, 1, J0))))
        tab("largest fluid speed in the grid cells, bit 0 / bit 1", lambda r, c: "%.3f / %.3f" % tuple(D[d, r, c, b, 240, "main"]["umax"] for b in (0, 1)))
        tab("largest fluid speed at x = 0 itself, bit 0 / bit 1", lambda r, c: "%.3f / %.3f" % tuple(D[d, r, c, b, 240, "main"]["umax_x0"] for b in (0, 1)))
    p("\n**What the wave for unequal bits is made of (read end 42.864): difference of the two sizes, turning of the phase 2 sqrt(|Z0||Z1|) sin(angle/2), and the part common to both bits |Z0 + Z1|/2; the wave squared is the sum of the first two squared**\n")
    p("| contact (ohm um) | N, 0.140: wave | sizes | turning | common | N, 0.320: wave | sizes | turning | common | D, 0.060: wave | sizes | turning | common |\n|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    for r in CONT:
        s = "| %g |" % r
        for d, c in (("N", 0.140), ("N", 0.320), ("D", 0.060)):
            a, b = Z(d, r, c, 0), Z(d, r, c, 1); s += " %.4f | %.4f | %.4f | %.4f |" % (abs(b - a), abs(abs(b) - abs(a)), 2 * math.sqrt(abs(a) * abs(b)) * abs(math.sin(cmath.phase(b / a) / 2)), abs(a + b) / 2)
        p(s)
    p("\n**Variants at 57.2 ohm um against the main form (240 grid cells, read end 42.864 (38.864)): wave for unequal bits and its change; change of the sizes, bit 0 / bit 1; angle; largest fluid speed, bit 0 / bit 1**\n")
    p("| design | clock | main form | contact follows the density | change | sizes | angle: main, variant | fluid speed | pressure form | change | sizes | angle | fluid speed |\n|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    pc = lambda a, b: "%+.2f %%" % (100 * (a / b - 1))
    for d in "ND":
        for c in DES[d]["held_clocks"]:
            v1, v2 = "contact follows the density", "pressure form"
            if have(d, 57.2, c, 1, 240, v1):
                g = lambda v: "%s | %s / %s" % (pc(U(d, 57.2, c, J1, 240, v), U(d, 57.2, c)) + " (" + pc(U(d, 57.2, c, J0, 240, v), U(d, 57.2, c, J0)) + ")", *(pc(abs(Z(d, 57.2, c, b, J1, 240, v)), abs(Z(d, 57.2, c, b))) for b in (0, 1)))
                s = lambda v: "%.3f / %.3f" % tuple(D[d, 57.2, c, b, 240, v]["umax"] for b in (0, 1)); an = lambda v: deg(Z(d, 57.2, c, 0, J1, 240, v), Z(d, 57.2, c, 1, J1, 240, v))
                p("| %s | %.3f | %.4f (%.4f) | %.4f (%.4f) | %s | %.1f, %.1f | %s | %.4f (%.4f) | %s | %.1f | %s |" % (d, c, U(d, 57.2, c), U(d, 57.2, c, J0), U(d, 57.2, c, J1, 240, v1), U(d, 57.2, c, J0, 240, v1), g(v1), an("main"), an(v1), s(v1), U(d, 57.2, c, J1, 240, v2), U(d, 57.2, c, J0, 240, v2), g(v2), an(v2), s(v2)))
    p("\n**Pressure form without a contact against the main form without a contact (read end 42.864 (38.864))**\n\n| design | clock | main form | pressure form | change | fluid speed main, bit 0 / bit 1 | pressure form |\n|---|---|---|---|---|---|---|")
    for d in "ND":
        for c in DES[d]["held_clocks"]:
            if have(d, 0, c, 1, 240, "pressure form"):
                s = lambda v: "%.3f / %.3f" % tuple(D[d, 0, c, b, 240, v]["umax"] for b in (0, 1))
                p("| %s | %.3f | %.4f (%.4f) | %.4f (%.4f) | %s (%s) | %s | %s |" % (d, c, U(d, 0, c), U(d, 0, c, J0), U(d, 0, c, J1, 240, "pressure form"), U(d, 0, c, J0, 240, "pressure form"), pc(U(d, 0, c, J1, 240, "pressure form"), U(d, 0, c)), pc(U(d, 0, c, J0, 240, "pressure form"), U(d, 0, c, J0)), s("main"), s("pressure form")))
    if have("N", 57.2, 0.140, 0, 480, "main"):
        p("\n**Grid: 480 against 240 grid cells (read end 42.864), all held clocks at 0 and 57.2 ohm um; T5 are the two published clocks**\n")
        p("| design | contact | clock | wave for unequal bits 240 / 480 | change | sizes bit 0: 240 / 480, change | bit 1 | phase change bit 0, bit 1 (deg) | angle between the bits 240 / 480 | fluid speed bit 0: 240 / 480 | bit 1 | at 38.864: unequal bits, change |\n|---|---|---|---|---|---|---|---|---|---|---|---|")
        for d in "ND":
            for r in (0, 57.2):
                for c in DES[d]["held_clocks"]:
                    if not have(d, r, c, 0, 480, "main"):
                        continue
                    a = [Z(d, r, c, b) for b in (0, 1)]; f = [Z(d, r, c, b, J1, 480) for b in (0, 1)]
                    p("| %s | %g | %s%.3f%s | %.4f / %.4f | %s | %.4f / %.4f, %s | %.4f / %.4f, %s | %+.2f, %+.2f | %.1f / %.1f | %.4f / %.4f | %.4f / %.4f | %s |" % (
                        d, r, "**" if c == PUB[d] else "", c, "**" if c == PUB[d] else "", U(d, r, c), U(d, r, c, J1, 480), pc(U(d, r, c, J1, 480), U(d, r, c)), abs(a[0]), abs(f[0]), pc(abs(f[0]), abs(a[0])), abs(a[1]), abs(f[1]), pc(abs(f[1]), abs(a[1])),
                        deg(a[0], f[0]), deg(a[1], f[1]), deg(*a), deg(*f), D[d, r, c, 0, 240, "main"]["umax"], D[d, r, c, 0, 480, "main"]["umax"], D[d, r, c, 1, 240, "main"]["umax"], D[d, r, c, 1, 480, "main"]["umax"], pc(U(d, r, c, J0, 480), U(d, r, c, J0))))
    return D


# ---------------------------------------------------------------- step 1, small clock
def small():
    d = raw("small")
    if not d:
        return
    rows = []
    for r in d["rows"]:
        a, b = [C(z) for z in r["Z"][5]], [C(z) for z in r["Z"][4]]
        rows.append(dict(contact=r["contact"], bias_of_threshold=r["bias"], J=r["J"], level=r["level"], clock=r["clock"], drive=r["drive"], cells=d["cells"], Z=r["Z"][5], Z_slot_before=r["Z"][4],
                         change_between_the_two_slots=max(abs(x - y) for x, y in zip(a, b)) / max(abs(x) for x in a), change_between_read_ends=max(abs(x - a[J1]) for x in a) / abs(a[J1]), umax=r["umax_all"], blown_up=r["bad"]))
    D = {(r["drive"], r["contact"], r["bias_of_threshold"], r["level"]): r for r in rows}; G = []
    p("\n### Small clock (0.002)\n")
    for w in ("steady", "slot"):
        x = [r for r in rows if r["drive"] == w]; ends = range(5) if w == "steady" else (J0, J1)
        a = lambda r: max(abs(C(r["Z"][j]) - C(r["Z_slot_before"][j])) for j in ends) / abs(C(r["Z"][J1])); b = lambda r: max(abs(C(r["Z"][j]) - C(r["Z"][J1])) for j in ends) / abs(C(r["Z"][J1])); worst = max(x, key=lambda r: max(a(r), b(r)))
        p("- Clock %s. Largest change of the drain wave, as a fraction of its size, for the bias 0 / 0.5 / 0.7: from slot 4 to slot 5 %s; between %s of slot 5 %s. The least settled state: %g ohm um, bias %.1f, level %+.2f." % (
            "on all the time" if w == "steady" else "in the slot window", " / ".join("%.1e" % max(a(r) for r in x if r["bias_of_threshold"] == f) for f in (0, 0.5, 0.7)), "the five read ends" if w == "steady" else "the read ends 38.864 and 42.864",
            " / ".join("%.1e" % max(b(r) for r in x if r["bias_of_threshold"] == f) for f in (0, 0.5, 0.7)), worst["contact"], worst["bias_of_threshold"], worst["level"]))
    g = lambda w, r, f, s, j=J1: 20 * math.log10(abs(C(D[w, r, f, s]["Z"][j])) / abs(C(D[w, r, 0.0, s]["Z"][j])))
    for w, t in (("steady", "clock on all the time, read in slot 5"), ("slot", "clock in the slot window as in the half adder, read end 42.864 (38.864) of slot 5")):
        p("\n**Drift gain in dB, %s**\n\n| contact (ohm um) | bias 0.5: level 0 | level -0.20 | level +0.40 | bias 0.7: level 0 | level -0.20 | level +0.40 |\n|---|---|---|---|---|---|---|" % t)
        for r in CONT:
            p("| %g | " % r + " | ".join("%.2f" % g(w, r, f, s) + (" (%.2f)" % g(w, r, f, s, J0) if w == "slot" else "") for f in (0.5, 0.7) for s in (0.0, -0.20, 0.40)) + " |")
    p("\n**Size of the drain wave per unit of the clock, clock on all the time**\n\n| contact (ohm um) | bias 0: level 0 | -0.20 | +0.40 | bias 0.5: level 0 | -0.20 | +0.40 | bias 0.7: level 0 | -0.20 | +0.40 |\n|---|---|---|---|---|---|---|---|---|---|")
    for r in CONT:
        p("| %g | " % r + " | ".join("%.4f" % (abs(C(D["steady", r, f, s]["Z"][J1])) / 0.002) for f in (0.0, 0.5, 0.7) for s in (0.0, -0.20, 0.40)) + " |")
    p("\n**Small-clock wave for unequal bits per unit of the clock (levels -0.20 and +0.40), clock on all the time, and in % of no contact**\n\n| contact (ohm um) | bias 0 | bias 0.5 | bias 0.7 |\n|---|---|---|---|")
    u = lambda r, f: abs(C(D["steady", r, f, 0.40]["Z"][J1]) - C(D["steady", r, f, -0.20]["Z"][J1])) / 0.002
    for r in CONT:
        p("| %g | " % r + " | ".join("%.4f (%.1f %%)" % (u(r, f), 100 * u(r, f) / u(0, f)) for f in (0.0, 0.5, 0.7)) + " |")
    write("small_second.json", dict(what="Part VI's second code with a contact at the source end: clock 0.002 through the top gate, held levels, six slots, slot 5 (and slot 4 beside it) read (step 1 of the plan)",
                                    units="as in held_second.json; drive steady: clock on all the time; slot: clock in the slot window", read_ends=RT, threshold=0.119222, rows=rows,
                                    gain_dB=[dict(drive=w, contact=r, bias_of_threshold=f, level=s, gain_dB=[g(w, r, f, s, j) for j in range(5)]) for w in ("steady", "slot") for r in CONT for f in (0.5, 0.7) for s in (0.0, -0.20, 0.40)]))


# ---------------------------------------------------------------- step 2, noise at rest
def rest():
    d = raw("rest")
    if not d:
        return
    A0 = PL["noise_size_part_vi"]["second"]; G = {}
    for r in d["rows"]:
        G.setdefault((r["contact"], r["bit"], r["mult"]), []).append(np.array([[C(z) for z in zk] for zk in r["Z"]])[1:])            # slots 1 ... 16
    rows = []; lin = transfer(d)
    for (r, l, m), z in G.items():
        z = np.array(z); v = np.stack([z.real, z.imag]); A = m * A0; per = np.sqrt((v ** 2).mean((0, 2))) / A                          # [row][read end]
        rows.append(dict(contact=r, bit=l, level=LEV[l], noise_multiple=m, noise_size=A, rows=len(z), slots=16 * len(z), k=(np.sqrt((v ** 2).mean((0, 1, 2))) / A).tolist(), k_all_read_ends=float(np.sqrt((v ** 2).mean()) / A),
                         k_real=(np.sqrt((v[0] ** 2).mean((0, 1))) / A).tolist(), k_imag=(np.sqrt((v[1] ** 2).mean((0, 1))) / A).tolist(),
                         k_standard_error=(np.sqrt((per ** 2).mean(0)) * 0 + (per ** 2).std(0, ddof=1) / np.sqrt(len(z)) / (2 * np.sqrt((per ** 2).mean(0)))).tolist(), k_from_transfer=lin.get((r, l, m)) if lin else None))
    D = {(r["contact"], r["bit"], r["noise_multiple"]): r for r in rows}
    p("\n### Noise at rest: k(R, level), root mean square of the real and the imaginary part of the drain phasor over 8 rows of 16 slots, divided by the noise size\n")
    p("| contact (ohm um) | bit 0: read end 38.864 | 42.864 | 46.864 | 50.864 | 54.864 | all five | bit 1: 38.864 | 42.864 | 46.864 | 50.864 | 54.864 | all five |\n|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    for r in CONT:
        p("| %g | " % r + " | ".join(" | ".join("%.4f" % x for x in D[r, l, 1]["k"]) + " | %.4f" % D[r, l, 1]["k_all_read_ends"] for l in (0, 1)) + " |")
    p("\nstandard error of k at one read end, from the scatter between the 8 rows: %.1f %% on average, at most %.1f %%" % (100 * np.mean([np.mean(np.array(r["k_standard_error"]) / r["k"]) for r in rows]), 100 * max((np.array(r["k_standard_error"]) / r["k"]).max() for r in rows)))
    kk = lambda r, f: math.sqrt(sum(f(D[r, l, 1]) ** 2 for l in (0, 1)) / 2)
    if lin:
        p("\n**k without the scatter of the seeds, from the answer of the cell to each tone of the same rows (mean over the band and the phases), and k(R) as rule B needs it (mean square over both bit states)**\n")
        p("| contact (ohm um) | bit 0 | bit 1 | k(R) from the rows, 42.864 | all five read ends | from the tones | k(0)/k(R): 42.864 | all five | from the tones |\n|---|---|---|---|---|---|---|---|---|")
        for r in CONT:
            a = [kk(r, lambda x: x["k"][J1]), kk(r, lambda x: x["k_all_read_ends"]), kk(r, lambda x: x["k_from_transfer"])]; b = [kk(0, lambda x: x["k"][J1]), kk(0, lambda x: x["k_all_read_ends"]), kk(0, lambda x: x["k_from_transfer"])]
            p("| %g | %.4f | %.4f | %.4f | %.4f | %.4f | %.3f | %.3f | %.3f |" % (r, D[r, 0, 1]["k_from_transfer"], D[r, 1, 1]["k_from_transfer"], *a, *(y / x for x, y in zip(a, b))))
    for l in (0, 1):
        if (57.2, l, 2) in D:
            a, b = D[57.2, l, 1], D[57.2, l, 2]
            p("twice the noise at 57.2 ohm um, bit %d, same seeds: k changes by %s %% at the five read ends" % (l, ", ".join("%+.2f" % (100 * (y / x - 1)) for x, y in zip(a["k"], b["k"]))))
    write("rest_second.json", dict(what="Part VI's second code with a contact at the source end: noise at rest (no clock, no drift, held level), 8 rows of 17 slots per level and contact, slots 1 to 16 (step 2 of the plan)",
                                   units="k: root mean square of the real and imaginary parts of the drain phasor, divided by the noise size, at the five read ends", read_ends=RT, rows=rows))


def transfer(d):
    """k of the ensemble: the drain density of every row is split by least squares into the 64 tones of its noise (known frequencies and phases), which gives the answer T of the cell at each tone;
    a tone of size A/8 gives the phasor of the one-period fit a mean square over its phase; the mean over the tones of the 8 rows and over the phases is k^2."""
    fn = os.path.join(HERE, "raw", "rest_traces.npz")
    if not os.path.exists(fn):
        return None
    F0 = 0.24735; x = np.load(fn); t, Y = x["t"], x["y"].astype(float); out = {}; acc = {}; dt = t[1] - t[0]; sel = np.where(t > 58.58)[0][::4]; ts = t[sel]              # from slot 1 on; every fourth sample, 27 per carrier period
    grid = np.arange(-1 / F0, 0, dt); X = np.stack([np.sin(2 * np.pi * F0 * grid), np.cos(2 * np.pi * F0 * grid), np.ones_like(grid), np.sin(4 * np.pi * F0 * grid), np.cos(4 * np.pi * F0 * grid)], 1)
    Pinv = np.linalg.pinv(X)[:2]                                                # the read: constant and two harmonics fitted over one carrier period (va_h_core.fitZ)
    for i, r in enumerate(d["rows"]):
        rng = np.random.default_rng(r["noise"]["seed"]); bw = 0.5 * F0; f = F0 + bw * (np.arange(64) + rng.random(64)) / 64 - 0.5 * bw; ph = rng.random(64) * 2 * np.pi; A = r["noise"]["amp"] / 8
        M = np.concatenate([np.sin(2 * np.pi * f * ts[:, None] + ph), np.cos(2 * np.pi * f * ts[:, None] + ph), np.ones((len(ts), 1))], 1)
        c, *_ = np.linalg.lstsq(M, Y[i][sel], rcond=None); T2 = (c[:64] ** 2 + c[64:128] ** 2) / A ** 2; left = np.sqrt(np.mean((Y[i][sel] - M @ c) ** 2)) / np.sqrt(np.mean(Y[i][sel] ** 2))
        S, Q = np.sin(2 * np.pi * f * grid[:, None]), np.cos(2 * np.pi * f * grid[:, None]); w = ((Pinv @ S) ** 2 + (Pinv @ Q) ** 2).sum(0) / 2 / 2          # mean over the phase of (a^2 + b^2)/2 for a tone of size 1
        acc.setdefault((r["contact"], r["bit"], r["mult"]), []).append((np.mean(T2 * w), left))
    for k, v in acc.items():
        out[k] = float(np.sqrt(np.mean([a for a, _ in v])))
    p("\nsplitting the drain density into the tones of the noise leaves at most %.1e of it" % max(b for v in acc.values() for _, b in v))
    return out


def summary():
    """one table for the head of the report, from the three json files"""
    J = lambda f: json.load(open(os.path.join(HERE, f), encoding="utf-8")); h, s, k = J("held_second.json"), J("small_second.json"), J("rest_second.json")
    D = {(r["design"], r["contact"], r["clock"], r["bit"]): r for r in h["rows"] if r["cells"] == 240 and r["variant"] == "main"}
    Z = lambda d, r, c, b: C(D[d, r, c, b]["Z"][J1]); U = lambda d, r, c: abs(Z(d, r, c, 1) - Z(d, r, c, 0)); sp = lambda d, r, c: max(D[d, r, c, b]["umax"] for b in (0, 1))
    G = {(g["contact"], g["bias_of_threshold"], g["level"]): g["gain_dB"][J1] for g in s["gain_dB"] if g["drive"] == "steady"}
    K = {(r["contact"], r["bit"]): r for r in k["rows"] if r["noise_multiple"] == 1}; kq = lambda r, x: math.sqrt((x(K[r, 0]) ** 2 + x(K[r, 1]) ** 2) / 2); tone = lambda x: x["k_from_transfer"]; row = lambda x: x["k_all_read_ends"]
    p("| contact (ohm um) | N, clock 0.140: unequal-bit wave, % of no contact, angle, fluid speed | D, clock 0.060: the same | N, clock 0.320: wave, % of the published clock without a contact, fluid speed | drift gain at 0.5 of the threshold (dB), level 0 / -0.20 / +0.40 | at 0.7 | noise at rest k(R): rows, tones |\n|---|---|---|---|---|---|---|")
    for r in CONT:
        a = lambda d, c: "%.4f, %.1f %%, %.1f deg, %.3f" % (U(d, r, c), 100 * U(d, r, c) / U(d, 0, c), deg(Z(d, r, c, 0), Z(d, r, c, 1)), sp(d, r, c))
        p("| %g | %s | %s | %.4f, %.1f %%, %.3f | %s | %s | %.3f, %.3f |" % (r, a("N", 0.140), a("D", 0.060), U("N", r, 0.320), 100 * U("N", r, 0.320) / U("N", 0, 0.140), sp("N", r, 0.320),
                                                               " / ".join("%.2f" % G[r, 0.5, x] for x in (0.0, -0.20, 0.40)), " / ".join("%.2f" % G[r, 0.7, x] for x in (0.0, -0.20, 0.40)), kq(r, row), kq(r, tone)))


if __name__ == "__main__":
    names = [a for a in sys.argv[1:] if a != "json"] or ["held", "small", "rest"]
    for n in names:
        dict(held=held, small=small, rest=rest, summary=summary)[n]()
    open(os.path.join(HERE, "logs", "tables_%s.md" % "_".join(names)), "w", encoding="utf-8").write("\n".join(OUT) + "\n")
