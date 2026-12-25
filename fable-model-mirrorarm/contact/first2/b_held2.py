# -*- coding: utf-8 -*-
"""Step B: the added held bit states (no noise, three slots, the third one read, as this morning's step1_held.py), 99 grid cells, both designs, all held clocks:
one R for both bits at 65 ohm um; the law R(bit) = R x (rest density of the bit at x = 0)^(-a) with a = 0.26 and 0.5 at 57.2, 65, 100, 150 and 200 ohm um.
usage: b_held2.py run     (graphics processor, through with_gpu.py; writes held2_first.json in the layout of common/result_schema.md, part 1)
       b_held2.py read    (tables; numpy not needed)"""
import cmath, json, math, os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "held2_first.json"); sys.path.insert(0, HERE)
V = json.load(open(os.path.join(HERE, "..", "common", "plan_values.json"), encoding="utf-8")); P2 = V["added_2026_12_23"]; H2 = P2["held_states_added"]
LEV, DES = [V["levels"]["bit0"], V["levels"]["bit1"]], V["designs"]; JD = dict(N=0.0, D=DES["D"]["J_first"]); PUB = dict(N=0.140, D=0.060); TR5 = [38.864, 42.864, 46.864, 50.864, 54.864]
CAP = V["speed_limit_of_the_rule"]
SETS = [(float(R), 0.0) for R in H2["one_R"]] + [(float(R), float(a)) for a in H2["law_exponents"] for R in H2["law_contacts"]]


def run():
    os.environ.setdefault("HA_DEVICE", "cuda")
    import held as H
    H.C.torch.set_num_threads(2); dev = str(H.C.G.DEV)
    rows = [dict(design=d, R=R, law=a, R_bit=R * (1 + LEV[b]) ** -a, clock=A, bit=b, cells=99, J=JD[d]) for d in "ND" for A in DES[d]["held_clocks"] for R, a in SETS for b in (0, 1)]
    o = H.run_held([dict(J=x["J"], A=x["clock"], s=LEV[x["bit"]], R=x["R"], law=x["law"]) for x in rows], N=99, graph=True); two = []
    for i, x in enumerate(rows):
        z = o["Z"][i, :, 2]; x.update(Z=[[float(v.real), float(v.imag)] for v in z], umax=float(o["umax"][i]), failed=bool(o["dead"][i])); two.append(float(abs(o["Z"][i, :2, 2] - o["Z"][i, :2, 1]).max()))
        if x["failed"]:
            x.update(Z=None, umax=None)
    ok = [t for t, x in zip(two, rows) if not x["failed"]]
    json.dump(dict(code="first", cells=99, read_ends=TR5, device=dev, time=time.strftime("%Y-%m-%d %H:%M:%S"), seconds=o["seconds"], largest_change_from_slot_2_to_3_at_the_first_two_read_ends=max(ok), rows=rows), open(OUT, "w"), indent=0, allow_nan=False)
    print("%s  added held states: %d rows on 99 grid cells, %s, %.0f s, failed %d; largest change of a phasor from the second to the third slot (read ends 38.864, 42.864) %.1e" % (time.strftime("%H:%M:%S"), len(rows), dev, o["seconds"], sum(x["failed"] for x in rows), max(ok)))


def table():
    """(design, R, law, clock) -> dict(sizes, angle, wave, speed) at the read end 42.864, with this morning's rows for one R"""
    g = {}
    for r in json.load(open(os.path.join(HERE, "..", "first", "held_first.json"), encoding="utf-8"))["rows"]:
        if r["cells"] == 99 and r["variant"] == "density":
            g[r["design"], float(r["contact"]), 0.0, r["clock"], r["bit"]] = (None, None) if r["dead"] else (complex(*r["Z"][1]), r["umax"])
    for r in json.load(open(OUT, encoding="utf-8"))["rows"]:
        g[r["design"], r["R"], r["law"], r["clock"], r["bit"]] = (None, None) if r["failed"] else (complex(*r["Z"][1]), r["umax"])
    T = {}
    for d, R, a, A, b in g:
        if b == 0:
            (z0, u0), (z1, u1) = g[d, R, a, A, 0], g[d, R, a, A, 1]
            T[d, R, a, A] = None if z0 is None or z1 is None else dict(s0=abs(z0), s1=abs(z1), angle=math.degrees(cmath.phase(z1 / z0)), wave=abs(z1 - z0), u=max(u0, u1), u0=u0, u1=u1)
    return T


def two_strongest(T, d, R, a):
    return [A for A in DES[d]["held_clocks"] if T[d, R, a, A] and T[d, R, a, A]["u"] <= CAP][-2:]


def read():
    T = table(); D = json.load(open(OUT, encoding="utf-8")); print("rows %d, failed %d, largest change from slot 2 to slot 3: %.1e" % (len(D["rows"]), sum(r["failed"] for r in D["rows"]), D["largest_change_from_slot_2_to_3_at_the_first_two_read_ends"]))
    for d in "ND":
        A0 = PUB[d]; w0 = T[d, 0.0, 0.0, A0]["wave"]
        print("\nDesign %s, one R of 65 ohm um for both bits, read end 42.864\n| clock | sizes bit 0, bit 1 | angle | wave for unequal bits | share of the wave without a contact at %.3f (%.4f) | largest fluid speed |\n|---|---|---|---|---|---|" % (d, A0, w0))
        for A in DES[d]["held_clocks"]:
            x = T[d, 65.0, 0.0, A]; print("| %.3f | %.4f, %.4f | %.1f | %.4f | %.1f %% | %.3f |" % (A, x["s0"], x["s1"], x["angle"], x["wave"], 100 * x["wave"] / w0, x["u"]))
        print("\nDesign %s, contact that follows the density: at the published clock %.3f and at the two strongest clocks with a fluid speed of at most %.3f, read end 42.864\n| exponent | contact (bit 0 / bit 1) | clock | sizes bit 0, bit 1 | angle | wave for unequal bits | the same contact with one R: angle, wave | ratio of the waves | share of the wave without a contact at %.3f | largest fluid speed |\n|---|---|---|---|---|---|---|---|---|---|" % (d, A0, CAP, A0))
        for a in H2["law_exponents"]:
            for R in H2["law_contacts"]:
                for A in [A0] + [A for A in two_strongest(T, d, float(R), a) if A != A0]:
                    x, y = T[d, float(R), a, A], T[d, float(R), 0.0, A]
                    print("| %g | %g (%.1f / %.1f) | %.3f | %.4f, %.4f | %+.1f | %.4f | %+.1f, %.4f | %.3f | %.1f %% | %.3f |" % (a, R, R * 0.8 ** -a, R * 1.4 ** -a, A, x["s0"], x["s1"], x["angle"], x["wave"], y["angle"], y["wave"], x["wave"] / y["wave"], 100 * x["wave"] / w0, x["u"]))
        for a in H2["law_exponents"]:
            print("\nDesign %s, exponent %g: wave for unequal bits, in brackets its ratio to the same contact with one R\n| clock | %s |\n|%s" % (d, a, " | ".join("%g" % R for R in H2["law_contacts"]), "---|" * 6))
            for A in DES[d]["held_clocks"]:
                print("| %.3f | %s |" % (A, " | ".join("fails" if not T[d, float(R), a, A] else "%.4f (%.3f)" % (T[d, float(R), a, A]["wave"], T[d, float(R), a, A]["wave"] / T[d, float(R), 0.0, A]["wave"]) for R in H2["law_contacts"])))


if __name__ == "__main__":
    dict(run=run, read=read)[sys.argv[1]]()
