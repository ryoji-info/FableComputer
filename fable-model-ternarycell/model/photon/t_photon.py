# -*- coding: utf-8 -*-
"""t_photon.py (lane photon, Part VIII): tests of the lane's arithmetic by second ways.
 1  key numbers of V2, V3 and V4 again with constants typed here by hand (nothing imported from photlib)
 2  the three factors k from drawn photons: a wave of 1 THz on the phase, light steady / beating / flashing, Poisson counts on both outputs
 3  whole reads of a tap of 4 cells with drawn photons, trits, signs, arms' noise and a fixed error: wrong reads at raised noise against the normal estimate
 4  the numbers taken from the lanes against the sentences of their reports
 5  side numbers of the report: light transit over a tap, area, a reader that uses the sheet's own absorption, heat in the tiers
written: t_photon.json ; usage: PY_VENV -B -X utf8 t_photon.py > t_photon.out"""
import json
import math
import os
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
J = lambda *p: json.load(open(os.path.join(HERE, *p), encoding="utf-8"))
V2, V3, V4 = J("v2_photonic.json"), J("v3_tap.json"), J("v4_carry.json")
A2 = J("..", "arch2", "result_arch2.json")
T = []
say = lambda *a: print(*a)


def test(name, a, b, tol, unit=""):
    ok = bool(abs(a / b - 1) <= tol) if b else a == b
    T.append(dict(name=name, passed=ok, here=a, there=b, tolerance=tol, unit=unit))
    say("%-4s %-108s here %.5g, there %.5g %s (apart %.2g, allowed %.2g)" % ("ok" if ok else "FAIL", name, a, b, unit, a / b - 1, tol))


say("tests of lane photon", time.strftime("%Y-%m-%d %H:%M:%S"))
say("\n1. by hand, constants typed here")
hnu = 6.62607e-34 * 2.99792e8 / 1.55e-6
phot = 2 * 6.30957e-3 * 14.49e-12 / hnu
test("photons counted at the published light", phot * 10 ** (-(0.5 * 21.95 + 1.7) / 10) / 2, V2["A"]["photons"]["and half of the light on one detector"], 1e-4)
# the record's shot noise: 1.79 mV free, 5.965 fF own, 1.866 fF slot, action 0.8335 free and 0.8710 loaded
c = 1.4142136 / math.sqrt(3.8532e4) / (math.pi * 1.79e-3 * (5.9655 / (5.9655 + 1.8658)) * (0.87103 / 0.83353) * 21.95 / 130)
test("the record's 9.5 counts from the best set of assumptions (0.85 ps)", c, V2["A"]["fits"][0]["counts"]["0.85"], 2e-3, "counts")
test("the record's 16,000 times (0.40 ps, 130 V um)", (14.0 / math.sqrt(1 / 36 - 1 / 64)) ** 2, 16000, 0.02)
test("the record's 520 times (0.85 ps, 40 V um; 40 times 1/12)", (40 / 12 / math.sqrt(1 / 36 - 1 / 144)) ** 2, 520, 0.03)
# a tap of 4 as drawn, 0.85 ps, 130 V um, k 2, trimmed, long read: N slots from the stored result, everything else typed
r = [x for x in V3["long_reads"] if x["modulator"].startswith("130") and x["friction_ps"] == "0.85" and x["trimmed"] and x["k"] == 2.0][0]
share = 1.78440 / (1.78440 + 0.075 * 6.888)
act = 0.912525 + (0.833525 - 0.912525) * (share - 0.498549) / (1 - 0.498549)   # read off the kinetic rows by hand: 0.9125 at a share of 0.4985, 0.8335 at 1
v = 7.169458 * share * act
phi = math.pi * v * 1e-3 * 6.888 / 130
s = math.sqrt(1 / 6.7095 ** 2 - 0.0335 ** 2 - (0.0191593 ** 2) * 4 / r["slots"])
n = (2 / phi / s) ** 2
e = n * hnu * 10 ** ((0.5 * 6.888 + 1.7) / 10)
test("light for a tap of 4 (0.85 ps, 130 V um, k 2): pJ into the slots", e * 1e12, r["light_into_the_slots_pJ"], 5e-3, "pJ")
test("the same: slots per read at 8 dBm in each slot", (e / 12.6191e-3 + 5e-12) / 14.49e-12, r["slots"], 5e-3)
test("the same: J per token of light from the wall (18 %, 4.2 dB)", e * 5.119672e10 / (0.18 * 10 ** -0.42), r["J_per_token"]["light_from_the_wall"], 5e-3, "J")
test("the same: arms' clock from the supply, J per token", 8 * 20.7969e-6 * r["read_time_ps"] * 1e-12 / 0.002 * 5.119672e10, r["J_per_token"]["arms_from_the_supply"], 5e-3, "J")
test("bits per token of the taps' results", 25598361600 * 8 / 4 * 3, V4["table"][0]["bits_per_token"], 1e-9)
test("J per token of a 0.12-pJ link for them", 1.5359e11 * 0.12e-12, 0.0184, 5e-3, "J")

say("\n2. drawn photons: noise of the amplitude of a 1-THz wave, in units of 1 / (root N x phase)")
rng = np.random.default_rng(8270)
nb, reads, phi1, N = 40, 200000, 0.05, 4.0e4
th = (np.arange(nb) + 0.5) / nb * 2 * math.pi
kk = {}
for nm, inten, weight, k in (("steady light, detector follows the wave", np.ones(nb), np.cos(th), math.sqrt(2)), ("two lasers beating at 1 THz, slow detector", 1 + np.cos(th), np.ones(nb), 2.0), ("flashes of a fortieth of a period on the crest, slow detector", (np.arange(nb) == 0) * 1.0, np.ones(nb), 1.0)):
    w = inten / inten.sum() * N
    ph = phi1 * np.cos(th - (math.pi / nb if nm.startswith("flashes") else 0))     # the flash sits on the crest itself
    up, dn = np.zeros(reads), np.zeros(reads)
    for i in range(nb):
        if w[i] == 0:
            continue
        up += weight[i] * rng.poisson(w[i] / 2 * (1 + math.sin(ph[i])), reads)
        dn += weight[i] * rng.poisson(w[i] / 2 * (1 - math.sin(ph[i])), reads)
    d = up - dn
    est = d.std() / d.mean() * math.sqrt(N) * phi1
    kk[nm] = est
    test("k for %s" % nm, est, k, 0.01)

say("\n3. whole reads of a tap of 4 with drawn photons (0.85 ps, 130 V um, k 2, trimmed): all noises raised by the same factor")
cell3, fix = 0.0191593, 0.0335
Nph = n
m = 4_000_000
for fac in (2.0, 2.4):
    bad = tot = 0
    for part in range(4):
        trits = rng.integers(-1, 2, (m // 4, 4))
        sign = rng.integers(0, 2, (m // 4, 4)) * 2 - 1
        cnt = (trits * sign).sum(1)
        nz = (trits != 0).sum(1)
        x = cnt + fac * rng.normal(0, fix, m // 4) + fac * rng.normal(0, cell3 * 2 / math.sqrt(r["slots"]), m // 4)
        Nf = Nph / fac ** 2                                                   # fewer photons give more shot noise by the same factor
        p = phi / 2 * x                                                       # two lasers: the mean of (1 + cos) cos is one half
        a = rng.poisson(Nf / 2 * (1 + np.sin(p))).astype(float) - rng.poisson(Nf / 2 * (1 - np.sin(p)))
        y = np.arcsin(np.clip(a / Nf, -1, 1)) / (phi / 2)
        dec = nz - 2 * np.round((nz - y) / 2)
        bad += int((dec != cnt).sum()); tot += m // 4
    # wrong if the error passes 1: at the largest counts (no valid neighbour) nothing is taken off by the decoder, so the plain rule holds
    exp = math.erfc(6.7095 / fac / math.sqrt(2))
    err = math.sqrt(max(bad, 1)) / tot
    ok = abs(bad / tot - exp) < 4 * err
    T.append(dict(name="whole reads, noise x %.1f" % fac, passed=bool(ok), here=bad / tot, there=exp, reads=tot, wrong=bad))
    say("%-4s noise x %.1f: %d wrong of %d reads = %.3e +- %.1e ; normal estimate %.3e" % ("ok" if ok else "FAIL", fac, bad, tot, bad / tot, err, exp))

say("\n4. numbers taken from the lanes, against their reports")
test("electronic reader, tap of 4: 137 pJ per read from the supply (arch2 REPORT, answer 3; 0.85 ps)", V3["three_readers"]["0.85"]["electronic"]["all_from_the_supply_pJ"], 137, 5e-3, "pJ")
test("the same: 280 pJ (0.40 ps)", V3["three_readers"]["0.40"]["electronic"]["all_from_the_supply_pJ"], 280, 5e-3, "pJ")
PU = J("..", "pump", "u4_table3.json")
for t in ("0.85", "0.40"):
    test("pumped pairs as readers only, pump source without loss: J per token less memory and host (%s ps)" % t, V3["three_readers"][t]["pumped_pair"]["pump without loss"]["J_per_token"], PU["places"]["taps of 4"][t]["readers_only"][0] - 0.084 - 0.00013 + PU["places"]["taps of 4"][t]["readers_only"][1], 2e-3, "J")
    test("the same with the published kind of source, 0.8e-6 (%s ps)" % t, V3["three_readers"][t]["pumped_pair"]["published kind of pump source, 0.8e-6"]["J_per_token"], PU["places"]["taps of 4"][t]["readers_only"][2] - 0.084, 2e-3, "J")

say("\n5. side numbers")
X = {}
X["light_transit_over_a_tap"] = dict(ps=6.888e-6 * 3 / 2.99792e8 * 1e12, degrees_of_the_wave=360 * 1e12 * 6.888e-6 * 3 / 2.99792e8, share_of_the_signal_left=float(np.sinc(1e12 * 6.888e-6 * 3 / 2.99792e8)), note="group index 3 assumed")
X["area"] = dict(two_phase_shifters_of_the_length_of_a_tap_um2=2 * 6.888 * 3.0, own_area_of_a_tap_um2=4 * 1.39102, times=2 * 6.888 * 3.0 / (4 * 1.39102), cm2_for_all_taps=2 * 6.888 * 3.0 * 25598361600 / 4 / 1e8, as_published_um2=150.0, taps_under_one_as_published=150 / (4 * 1.39102))
dl = {d["friction_ps"] + d["level"][0]: d["change_per_count_percent"] / 100 for d in V2["D4"]}
for t in ("0.85", "0.40"):
    lo = min(dl[t + "L"], dl[t + "H"])
    al = 2.0                                                                  # best optical depth of the sheet in a waveguide for shot noise: exp(-a) a^2 is largest at a = 2
    dT = al / 8 * lo                                                          # one count changes one arm of the eight
    s_ = V3["one_slot"]["130 V um | %s ps | three periods (3 ps)" % t]["shot_noise_allowed"]
    no = (1.0 / (dT * s_)) ** 2
    absorbed = no * math.exp(al) * (1 - math.exp(-al)) * hnu
    clk = 8 * {"0.85": 20.7969e-6, "0.40": 34.3793e-6}[t] * 10.4e-12
    X["absorption_reader_%s" % t] = dict(change_of_the_light_per_count=dT, photons_out=no, light_absorbed_in_the_sheet_pJ=absorbed * 1e12, clock_of_the_tap_per_burst_fJ=clk * 1e15, times_the_clock=absorbed / clk)
A64 = A2["M7"]["cm2_per_tier"] * 64
heat = {}
for x in V3["long_reads"]:
    if x["trimmed"] and x["k"] in (1.0, 2.0) and x["modulator"].startswith(("130", "40")):
        heat["%s, %s ps, k %d" % (x["modulator"].split(" (")[0], x["friction_ps"], x["k"])] = [a * A64 / x["J_per_token"]["all_devices"] for a in (0.7122507122507122, 2.7472527472527473)]
X["tokens_per_second_that_the_heat_of_64_tiers_allows_with_the_light_in_the_tiers"] = heat
for k, x in X.items():
    say("  %s: %s" % (k, json.dumps(x)))
bad = [x["name"] for x in T if not x["passed"]]
json.dump(dict(made_by="lane photon, t_photon.py", time=time.strftime("%Y-%m-%d %H:%M:%S"), tests=T, failed=bad, side_numbers=X), open(os.path.join(HERE, "t_photon.json"), "w", encoding="utf-8"), indent=1)
say("\n%d of %d tests passed ; failed: %s ; written %s" % (len(T) - len(bad), len(T), bad or "none", time.strftime("%Y-%m-%d %H:%M:%S")))
