# -*- coding: utf-8 -*-
"""reader9.py (lane arch, second sitting): the reader of published parts for a tap of k cells.  Own program, written from the description in
physics\\REPORT.md (P3, Method) and the first lines of physics\\p3_reader8.py; it reads that lane's stored field values, kinetic rows and noise and repeats its table.
Label: design arithmetic (one program) on a field calculation, a kinetic program and published devices.

  signal(t, k)            mV on one strip per count for a tap of k cells (0.5 fF of load unless said), with the strip's action on the arms
  spread(t, k, reader)    (reader's noise, arms' noise) of one tap in ONE slot, in steps ; both fall as one over the root of the number of slots
  slots_needed(...)       slots for a wanted F with a fixed error that does not average
  energies(...)           J per read: arms' clock and oscillator at 1 THz, amplifiers, converter
Two ways to read a row of 16 over four taps:
  "base band"  the four mixers' outputs are added before one converter (physics' 'taps 4'): one count, the noise of four mixers on it
  "logic"      every tap is decoded by itself (parity rule) and logic adds the four counts: a read of 4 cells, four times in parallel  (this lane's unit)"""
import json
import math
import os
from statistics import NormalDist

HERE = os.path.dirname(os.path.abspath(__file__))
PH = os.path.join(HERE, "..", "physics")
J = lambda f: json.load(open(os.path.join(PH, f), encoding="utf-8"))
KB, HP = 1.380649e-23, 6.62607015e-34
SLOT = 14.49e-12
FIELD = {q["K"]: q for q in J("p3_field8.json")["mV_per_count"] if q["space_nm"] == 200 and q["load_fF"] == 0.0}
NOISE = J("p2_noise_summary.json")
LINES = J("p4_lines8.json")["friction"]
PS = ("0.85", "0.40")
P_ARM = {t: (LINES[t]["power_uW"]["L"] + LINES[t]["power_uW"]["H"]) / 2 * 1e-6 for t in PS}      # W per arm while the clock is on (mean of the two level sets)
WIN = 10.4e-12                                                                                    # s, integral of the burst's window squared (lane design, 3 (b))
CELL = {t: NOISE[t]["cell_spread_1_period"] for t in PS}                                          # steps, hot cell, read of one period
CELL3 = {t: NOISE[t]["cell_spread_3_periods"] for t in PS}                                        # the same, three periods
ETA = 0.002                                                                                       # 1-THz power over supply power (physics' source 31)
FIX16_TRIM = {"0.85": 0.067, "0.40": 0.077}                                                       # lane design's middle budget for a row of 16, steps, trimmed
FIX16_NOTRIM = {"0.85": 0.177, "0.40": 0.205}                                                     # the same without a trim
STEPS_FOM = [(1, 117e-15), (4, 58e-15), (40, 16.7e-15), (1000, 2.5e-15)]                          # published energy per conversion step from so many slots per read on (physics)
nd = NormalDist()

# the strip's action on the arms: size of the read per count against the share of its free voltage that the strip follows
ACT = {}
for t, f in (("0.85", "cl_k2_85.json"), ("0.40", "cl_k2_40.json")):
    d = J(f)
    n = d["n_arms"] * d["C_src_fF"]
    ACT[t] = [(0.0, 1.0)] + sorted((n / (n + r["load"]), abs(complex(*r["read"])) / r["count"]) for r in d["rows"] if r["comp"] == "A 4")


def action(t, sh):
    a = ACT[t]
    for (x0, y0), (x1, y1) in zip(a[:-1], a[1:]):
        if x0 <= sh <= x1 + 1e-9:
            return y0 + (y1 - y0) * (sh - x0) / (x1 - x0)
    return a[-1][1]


def field(k, key):
    """own capacitance (fF) and open voltage per count (mV) of a tap of k cells; k between the stored 1, 2, 4, 8 ... in log-log"""
    ks = sorted(FIELD)
    g = lambda kk: FIELD[kk]["own_fF"] if key == "c" else FIELD[kk]["mV_per_count"][key]
    if k in FIELD:
        return g(k)
    lo = max(q for q in ks if q < k); hi = min(q for q in ks if q > k)
    x = (math.log(k) - math.log(lo)) / (math.log(hi) - math.log(lo))
    return math.exp(math.log(g(lo)) * (1 - x) + math.log(g(hi)) * x)


eA = math.sqrt(4 * KB * 290 * 50 * 10 * 70e9) * 1e3                                               # mV behind the mixer in 70 GHz (amplifier, noise figure 10 dB at 50 ohm)
loss = 10 ** (-9.25 / 20)
A_STRIP = eA / loss * math.sqrt(1 + 2660 / (10 ** 0.925 * 2900))                                  # mV referred to one strip, mixer's own noise included
TeB = 290 * (10 ** 1.11 - 1) + (2660 + 10 ** 0.925 * 2900) / 10 ** 1.36
eB = math.sqrt(4 * KB * TeB * 50 * 70e9) * 1e3
W1 = 2 * math.pi * 1e12


def signal(t, k, load=0.5):
    c = field(k, "c"); sh = c / (c + load)
    return field(k, t) * sh * action(t, sh)


def signalB(t, k):
    X = 1 / (W1 * field(k, "c") * 1e-15); h = 50 / math.hypot(50, X)
    return field(k, t) * h * action(t, h)


def power_open(t, k):
    """W on one strip per count into a resistance equal to the strip's reactance (the most a reader can take from it without a resonance): V^2 / (4 X), V peak open"""
    X = 1 / (W1 * field(k, "c") * 1e-15)
    return (field(k, t) * 1e-3 * action(t, 0.7)) ** 2 / (4 * X)


def spread(t, k, reader="A", load=0.5, periods=3):
    if reader == "A":
        r = A_STRIP / math.sqrt(2) / signal(t, k, load)
    elif reader == "B":
        r = eB / math.sqrt(2) / signalB(t, k)
    elif reader == "C":
        r = math.sqrt(3e-19 * 70e9 / power_open(t, k)) / math.sqrt(2)
    else:
        r = 0.0
    return r, (CELL3 if periods == 3 else CELL)[t] * math.sqrt(k)


def two_q(F):
    return math.erfc(F / math.sqrt(2))


def f_of(p):
    return -nd.inv_cdf(p / 2)


def slots_needed(t, k, F, reader="A", fix16=None, taps_on_one_count=1, room=1.0, load=0.5):
    """slots (a real number) so that room / spread = F ; room = steps to the nearest wrong count (1 with the parity rule, 1/2 without, 1/3 for two bits with parity)"""
    r, a = spread(t, k, reader, load)
    K = k * taps_on_one_count
    v1 = r * r * taps_on_one_count + a * a * taps_on_one_count
    fx = (fix16 or FIX16_TRIM)[t] * math.sqrt(K / 16)
    need = (room / F) ** 2
    if need <= fx * fx:
        return None
    return v1 / (need - fx * fx)


def bits_of(K, F=6.11):
    return math.log2(F * 2 * K / math.sqrt(12))


def converter_J(K, N, F=6.11, levels_per_step=1.0):
    e = [f for n, f in STEPS_FOM if N >= n][-1]
    return e * 2 ** (bits_of(K * levels_per_step, F) + 1)


LO_W = {"A": 1.5e-3, "B": 1.5e-3, "C": 0.07e-3, "ideal": 0.0}                                    # W of local oscillator per mixer
AMP_W = {"A": lambda N: 0.1 if N < 4 else 1e-3, "B": lambda N: 55e-3, "C": lambda N: 0.1 if N < 4 else 1e-3, "ideal": lambda N: 0.0}   # W per amplifier (estimates of lane physics)


def energies(t, k, N, reader="A", taps_on_one_count=1, conv=True):
    """J per read of one count (k cells per tap, so many taps on one count): (arms, oscillator) at 1 THz, amplifiers, converter"""
    K = k * taps_on_one_count
    T = N * SLOT
    return dict(arms=2 * K * P_ARM[t] * WIN * N, oscillator=LO_W[reader] * 2 * taps_on_one_count * T, amplifiers=AMP_W[reader](N) * 2 * taps_on_one_count * T, converter=converter_J(K, N) if conv and reader != "ideal" else 0.0)


def supply(e, eta=ETA):
    return (e["arms"] + e["oscillator"]) / eta + e["amplifiers"] + e["converter"]


def self_test():
    """against lane physics' stored table 'wanted' (48 rows) and 'table' (F of every reader, K and read time)"""
    d = J("p3_reader8.json")
    worst, bad, n = 0.0, [], 0
    for w in d["wanted"]:
        k = max(1, w["K"] // w["taps"])
        N = slots_needed(w["friction_ps"], k, 6.11, w["reader"], taps_on_one_count=w["K"] // k)
        Ni = math.ceil(max(1.0, N))
        e = energies(w["friction_ps"], k, Ni, w["reader"], w["K"] // k)
        s = supply(e) / w["K"] * 8 * 25.6e9
        n += 1
        rel = max(abs(sum(e.values()) * 1e12 / w["energy_pJ"]["all"] - 1), abs(s / w["supply_per_token_J"] - 1))
        worst = max(worst, rel)
        if Ni != w["slots"] or rel > 1e-3:                                    # that lane used the clock powers rounded to 0.1 uW; so up to 7e-4 is expected
            bad.append((w["reader"], w["friction_ps"], w["K"], w["taps"], Ni, w["slots"], rel))
    wf, m = 0.0, 0
    for r in d["table"]:
        a, b = spread(r["friction_ps"], r["K"], r["reader"])
        F = 1 / math.sqrt((a * a + b * b) / r["slots"] + (FIX16_TRIM[r["friction_ps"]] ** 2) * r["K"] / 16)
        wf = max(wf, abs(F / r["F_parity_with_fixed"] - 1)); m += 1
    return dict(rows_wanted=n, slots_and_energy_differ=bad, largest_relative_difference_of_energy=worst, rows_table=m, largest_relative_difference_of_F=wf)


if __name__ == "__main__":
    r = self_test()
    print(json.dumps(r, indent=1))
    print("noise of reader A on one strip in one slot: %.4f mV ; behind the mixer %.4f mV" % (A_STRIP, eA))
    for t in PS:
        print(t, "ps: arm %.2f uW, cell per burst %.4f fJ ; hot cell spread %.4f (one period) %.4f (three)" % (P_ARM[t] * 1e6, 2 * P_ARM[t] * WIN * 1e15, CELL[t], CELL3[t]))
        for k in (1, 2, 3, 4, 5, 6, 7, 8, 16):
            a, b = spread(t, k)
            print("   tap of %2d: %.2f mV per count at 0.5 fF ; reader %.4f, arms %.4f steps in one slot ; slots for F 4.41 / 6.11 / 6.71: %s" % (k, signal(t, k), a, b, " / ".join("%.2f" % slots_needed(t, k, F) for F in (4.41, 6.11, 6.71))))
