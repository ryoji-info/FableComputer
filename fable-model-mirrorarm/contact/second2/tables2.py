# -*- coding: utf-8 -*-
"""Steps B and C of the second part, second code: writes held2_second.json and small2_second.json (common/result_schema.md, parts 1 and 2) from raw/held2.json, raw/small2.json, raw/eig2.json,
and prints the tables of the report.  numpy only.  One-R values at 57.2, 100, 150 and 200 ohm um and J = 0 at 20, 57.2 and 100 ohm um are this morning's (second/raw/held_240.json, second/small_second.json).
usage: python tables2.py held | small
Subagent "second2", 23 December 2026 (Claude Opus 5.6)."""
import cmath
import hashlib
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__)); OLD = os.path.join(HERE, "..", "second")
load = lambda *p: json.load(open(os.path.join(*p), encoding="utf-8"))
PL = load(HERE, "..", "common", "plan_values.json"); ADD = PL["added_2026_12_23"]; LEV = [PL["levels"]["bit0"], PL["levels"]["bit1"]]; DES = PL["designs"]
RT = [38.864, 42.864, 46.864, 50.864, 54.864]; J1 = 1; PUB = dict(N=0.140, D=0.060); UCAP = PL["speed_limit_of_the_rule"]
C = lambda z: complex(*z); deg = lambda a, b: math.degrees(cmath.phase(b / a)); ok = True


def tell(text, x):
    global ok
    ok &= bool(x); print("%s  %s" % ("yes" if x else "NO ", text))


def write(name, obj):
    fn = os.path.join(HERE, name); json.dump(obj, open(fn, "w"), indent=0); d = load(fn); assert d == json.loads(json.dumps(obj))
    print("%s: %d rows, SHA-256 %s" % (name, len(obj["rows"]), hashlib.sha256(open(fn, "rb").read()).hexdigest()))


def held():
    q = load(HERE, "raw", "held2.json"); H = ADD["held_states_added"]; rows = []
    for r in q["rows"]:
        rows.append(dict(design=r["design"], R=r["contact"], law=r["law"], R_bit=r["contact"] * (1 + LEV[r["bit"]]) ** (-r["law"]), clock=r["clock"], bit=r["bit"], cells=q["cells"], J=r["J"], Z=r["Z"][2], umax=r["umax_slot"][2], failed=r["failed"],
                         umax_whole_run=r["umax_run"], umax_x0=r["umax_x0"], density_min=r["density_min"], Z_slot_before=r["Z"][1]))
    write("held2_second.json", dict(code="second", cells=q["cells"], read_ends=RT, rows=rows, what="held bit states without noise, three slots, the third one read; one R for both bits at 65 ohm um, and R x (rest density at x = 0)^(-law) with the exponents 0.26 and 0.5",
                                    units="Z: drain wave of the density in units of the rest density [re, im] at the five read ends, third slot; R in ohm um; umax: largest fluid speed in the grid cells over the third slot, in units of 2.3312e6 m/s; umax_whole_run: over all three slots; J in model units",
                                    device=q["device"], m=q["m"], dt=q["dt"], finished=q["finished"], seconds_run=q["seconds_run"]))
    want = {(d, R, 0, c, b) for d in "ND" for R in H["one_R"] for c in DES[d]["held_clocks"] for b in (0, 1)} | {(d, R, a, c, b) for d in "ND" for a in H["law_exponents"] for R in H["law_contacts"] for c in DES[d]["held_clocks"] for b in (0, 1)}
    D = {(r["design"], r["R"], r["law"], r["clock"], r["bit"]): r for r in rows}; tell("rows of the plan: %d, stored: %d, the same; failed: %d; smallest density in all rows %.3f" % (len(want), len(D), sum(r["failed"] for r in rows), min(r["density_min"] for r in rows)), want == set(D) and len(rows) == len(D) and not any(r["failed"] for r in rows))
    old = {(r["design"], r["contact"], r["clock"], r["bit"], r["variant"]): r for r in load(OLD, "raw", "held_240.json")["rows"]}
    x = [max(abs(C(a) - C(b)) for za, zb in zip(r["Z"], old[r["design"], r["contact"], r["clock"], r["bit"], "contact follows the density"]["Z"]) for a, b in zip(za, zb)) for r in q["rows"] if r["contact"] == 57.2 and r["law"] == 0.5]
    tell("exponent 0.5 at 57.2 ohm um against this morning's rows of the same states: %d rows, largest difference of the drain wave %.1e" % (len(x), max(x)), len(x) == 26 and max(x) <= 1e-12)
    ch = [(max(abs(C(a) - C(b)) for a, b in list(zip(r["Z"][2], r["Z"][1]))[:2]), "%s, %g ohm um, law %g, clock %.3f, bit %d" % (r["design"], r["contact"], r["law"], r["clock"], r["bit"])) for r in q["rows"]]
    print("     third slot against the second at the read ends 38.864 and 42.864: at most %.1e (%s)" % max(ch))
    Z = lambda d, R, a, c, b: C(D[d, R, a, c, b]["Z"][J1]) if (d, R, a, c, b) in D else C(old[d, R, c, b, "main"]["Z"][2][J1])
    U = lambda d, R, a, c: abs(Z(d, R, a, c, 1) - Z(d, R, a, c, 0))
    # the whole run is the longer watch; the slot that is read gives the value of the layout.  Both are looked at when the two strongest clocks are picked.
    V = lambda d, R, a, c, k="umax_whole_run": max(D[d, R, a, c, b][k] for b in (0, 1)) if (d, R, a, c, 0) in D else max(old[d, R, c, b, "main"]["umax_all"] for b in (0, 1))
    W0 = {d: U(d, 0, 0, PUB[d]) for d in "ND"}; print("     wave for unequal bits without a contact at the published clock (read end 42.864): N %.4f, D %.4f" % (W0["N"], W0["D"]))
    two = {}
    for d in "ND":
        for a in H["law_exponents"]:
            for R in H["law_contacts"]:
                g = lambda k: [c for c in DES[d]["held_clocks"] if V(d, R, a, c, k) <= UCAP][-2:]; two[d, R, a] = g("umax_whole_run")
                if g("umax") != g("umax_whole_run"):
                    print("     %s, %g, %g: the two strongest clocks differ between the slot that is read %s and the whole run %s" % (d, R, a, g("umax"), g("umax_whole_run")))
                one = [c for c in DES[d]["held_clocks"] if V(d, R, 0, c) <= UCAP][-2:]
                if one != two[d, R, a]:
                    print("     %s, %g ohm um: with one R the two strongest clocks would be %s, with the exponent %g they are %s" % (d, R, one, a, two[d, R, a]))
    for a in H["law_exponents"]:
        print("\n**Exponent %g: R x (rest density at x = 0)^(-%g)**\n\n| design | contact at density 1 (ohm um) | R of bit 0, bit 1 | clock | wave for unequal bits, one R | the same, R follows the density | ratio | share of the wave without a contact at the published clock | sizes bit 0, bit 1: one R | R follows the density | angle: one R, follows (deg) | largest fluid speed: one R, follows |\n|---|---|---|---|---|---|---|---|---|---|---|---|" % (a, a))
        for d in "ND":
            for R in H["law_contacts"]:
                for c in [PUB[d]] + [c for c in two[d, R, a] if c != PUB[d]]:
                    s = lambda k: "%.4f, %.4f" % tuple(abs(Z(d, R, k, c, b)) for b in (0, 1)); g = lambda k: deg(Z(d, R, k, c, 0), Z(d, R, k, c, 1))
                    print("| %s | %g | %.2f, %.2f | %.3f%s | %.4f | %.4f | %.3f | %.1f %% | %s | %s | %.1f, %.1f | %.3f, %.3f |" % (d, R, R * 0.8 ** -a, R * 1.4 ** -a, c, " (published)" if c == PUB[d] else "", U(d, R, 0, c), U(d, R, a, c), U(d, R, a, c) / U(d, R, 0, c), 100 * U(d, R, a, c) / W0[d], s(0), s(a), g(0), g(a), V(d, R, 0, c), V(d, R, a, c)))
    for a in H["law_exponents"]:
        print("\n**Exponent %g, all held clocks: ratio of the wave for unequal bits to the same contact with one R (largest fluid speed of the row in brackets; * above %.3f)**\n" % (a, UCAP))
        for d in "ND":
            print("| %s, contact (ohm um) | " % d + " | ".join("%.3f" % c for c in DES[d]["held_clocks"]) + " |\n|---|" + "---|" * len(DES[d]["held_clocks"]))
            for R in H["law_contacts"]:
                print("| %g | " % R + " | ".join("%.3f (%.3f%s)" % (U(d, R, a, c) / U(d, R, 0, c), V(d, R, a, c), "*" if V(d, R, a, c) > UCAP else "") for c in DES[d]["held_clocks"]) + " |")
            print()
    print("**One R for both bits at 65 ohm um (read end 42.864)**\n\n| design | clock | sizes bit 0, bit 1 | angle (deg) | wave for unequal bits | share of the wave without a contact at the published clock | largest fluid speed |\n|---|---|---|---|---|---|---|")
    for d in "ND":
        for c in DES[d]["held_clocks"]:
            print("| %s | %.3f%s | %.4f, %.4f | %.1f | %.4f | %.1f %% | %.3f |" % (d, c, " (published)" if c == PUB[d] else "", abs(Z(d, 65, 0, c, 0)), abs(Z(d, 65, 0, c, 1)), deg(Z(d, 65, 0, c, 0), Z(d, 65, 0, c, 1)), U(d, 65, 0, c), 100 * U(d, 65, 0, c) / W0[d], V(d, 65, 0, c)))
    r = [(U(d, R, a, c) / U(d, R, 0, c), d, R, a, c) for d in "ND" for a in H["law_exponents"] for R in H["law_contacts"] for c in [PUB[d]] + [c for c in two[d, R, a] if c != PUB[d]]]
    for a in H["law_exponents"]:
        x = [y for y in r if y[3] == a]; print("     ratio with the exponent %g in the table above: from %.3f (%s, %g ohm um, clock %.3f) to %.3f (%s, %g ohm um, clock %.3f)" % (a, min(x)[0], min(x)[1], min(x)[2], min(x)[4], max(x)[0], max(x)[1], max(x)[2], max(x)[4]))


def small():
    q = load(HERE, "raw", "small2.json"); S = ADD["small_signal_added"]; e = {(r["R"], r["J"], r["level"]): r for r in load(HERE, "raw", "eig2.json")["rows"]}; D = {(r["contact"], r["J"], r["level"]): r for r in q["rows"]}
    old = {(r["contact"], r["J"], r["level"]): r for r in load(OLD, "small_second.json")["rows"] if r["drive"] == "steady"}; clk = S["clock"]
    want = {(R, J, s) for R in S["contacts"] for J in (0.0, S["J"]) for s in S["levels"]}; tell("states of the plan: %d with and without drift, stored: %d; failed: %d" % (len(want), len(D), sum(r["failed"] for r in q["rows"])), want == set(D) and not any(r["failed"] for r in q["rows"]))
    x = [max(abs(C(a) - C(b)) for a, b in zip(r["Z"][5], old[k]["Z"])) / abs(C(old[k]["Z"][J1])) for k, r in D.items() if k in old]; tell("J = 0 at 20, 57.2 and 100 ohm um (here %d steps per half carrier period) against this morning's stored states (1751 steps): %d states, largest relative difference of the drain wave %.1e (limit 1e-3, set before the run)" % (q["m"], len(x), max(x)), len(x) == 9 and max(x) < 1e-3)
    size = lambda k: abs(C(D[k]["Z"][5][J1])) / clk; rows = []
    print("\n| contact (ohm um) | level | size per unit clock, J = 0 | J = 0.123 | gain (dB) | phase at J = 0.123 (deg) | change from slot 4 to slot 5 | between the read ends of slot 5 | growth rate per time unit (linearised step) | steady | size of the linearised step at J = 0.123 | largest fluid speed |\n|---|---|---|---|---|---|---|---|---|---|---|---|")
    for R in S["contacts"]:
        for s in S["levels"]:
            r = D[R, S["J"], s]; z = [C(v) for v in r["Z"][5]]; y = [C(v) for v in r["Z"][4]]; a = max(abs(u - v) for u, v in zip(z, y)) / abs(z[J1]); b = max(abs(u - z[J1]) for u in z) / abs(z[J1]); g = e[R, S["J"], s]
            st = bool(a < 1e-3 and b < 1e-3 and g["growth"] < 0 and not r["failed"]); gain = 20 * math.log10(size((R, S["J"], s)) / size((R, 0.0, s)))
            rows.append(dict(R=R, level=s, J=S["J"], size_per_clock=size((R, S["J"], s)), phase_deg=math.degrees(cmath.phase(z[J1])), steady=st, gain_dB_against_J0=gain, size_per_clock_J0=size((R, 0.0, s)), change_between_the_two_slots=a, change_between_read_ends=b, growth_rate=g["growth"], umax=r["umax_run"], Z=r["Z"][5], Z_slot_before=r["Z"][4]))
            print("| %g | %+.2f | %.4f | %.4f | %+.2f | %.1f | %.1e | %.1e | %.3f | %s | %.4f | %.4f |" % (R, s, size((R, 0.0, s)), size((R, S["J"], s)), gain, math.degrees(cmath.phase(z[J1])), a, b, g["growth"], "yes" if st else "NO", g["size"], r["umax_run"]))
    write("small2_second.json", dict(code="second", clock=clk, cells=q["cells"], read_ends=RT, rows=rows, what="clock 0.002 through the top gate, on all the time, held levels, six slots, slot 5 read at the read end 42.864; gain against J = 0 at the same contact and level (run again in the same batch)",
                                     units="size_per_clock: size of the drain wave of the density in units of the rest density, divided by the clock; phase_deg: angle of the drain phasor; growth_rate: largest real part of the linearised time step's rates, per model time unit (raw/eig2.json)", device=q["device"], m=q["m"], finished=q["finished"]))
    d = [abs(size(k) / e[k]["size"] - 1) for k in D if k in e]; print("     size in the time domain against the linearised step: largest relative difference %.1e over %d states" % (max(d), len(d))); tell("all %d states with J = 0.123 are steady" % len(rows), all(r["steady"] for r in rows))
    lin = [k for k in e if k[0] == 0 and k[1] == S["J"]]; print("     without a contact at J = 0.123 (linearised step only, not run in time): " + "; ".join("level %+.2f growth rate %+.4f" % (k[2], e[k]["growth"]) for k in sorted(lin, key=lambda k: k[2])))


if __name__ == "__main__":
    J = dict(held=held, small=small); a = sys.argv[1:]
    if not a or any(x not in J for x in a):
        sys.exit(__doc__)
    for x in a:
        J[x]()
    print("passed" if ok else "FAILED"); sys.exit(0 if ok else 1)
