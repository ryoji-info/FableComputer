# -*- coding: utf-8 -*-
"""p3_reader8.py (lane physics, Part VIII): what a reader of published parts makes of a row of K cells, against the time that one read may take.  ARITHMETIC on the field calculation (p3_field8.json), the kinetic runs and published devices.
Signal: one count = one cell of weight +1 with the full burst; on ONE strip V1(K, load) mV peak at 1 THz (arms 200 nm apart) x the factor of the strip's own action on the arms (kinetic runs k2, by the share of its free voltage that the strip follows).
        Two strips with opposite signs, one receiver behind each: signal x 2, noise x root 2.
Sign input with parity: valid counts lie two steps apart, so F = one count / spread ; bursts on or off: half of it.
Readers (noise at the strip in one slot, 70 GHz of bandwidth as in Part VII):
  A  Part VII's: Schottky mixer of 850 GHz, room temperature (9.25 dB lost, 2660 K; P7-2-20), amplifier with a noise figure of 10 dB at 50 ohm (assumed there): 0.75 mV behind the mixer; oscillator 1.5 mW per mixer (published 1 to 2 mW)
  B  a 1-THz amplifier in front: noise figure 11.1 dB at 0.85 THz (source 12), input 50 ohm loads the strip; 13.6 dB of gain, then the mixer of A with its oscillator; assumed to hold at 1 THz ; 55 mW of supply power (source 12, trade press)
  C  a mixer that works at 1 THz as the barrier diode does at 0.3 THz: 3e-19 W/Hz with 70 uW of local oscillator (P7-2-21 (d)); power taken from the strip's reactance into an equal resistance; NOT shown at 1 THz
Longer reads: N slots, noise / root N (white noise; the drift of the receiver is NOT in it).  Arms: hot noise per cell and carrier period, a read over three periods in every slot (x 1.46 / 1.58, lane design).
Fixed errors do not average: lane design's middle budget with trim, 0.067 / 0.077 steps for a row of 16 (scaled with the root of K / 16), added as a square.
Tap: the strip of a row is a line (p3_line8); a tap for at most about 4 cells keeps the weights equal within the noise.  M taps per row, their mixers' outputs added at base band: signal V1(K / M), noise x root M.
Converter: effective bits = what makes its own error half a quarter of the room (one bit more than F = 6.11 asks), energy = published energy per step at the rate of the read x 2^bits.
Supply: 1-THz power costs supply power.  Best published near 1 THz in what I read: 0.2 % (0.23 mW at 0.86 THz, source 31); a silicon array at 1 THz 0.007 % (source 30).  Column 'supply': arms' clock and oscillator divided by 0.002, amplifiers and converter as they are.
Amplifiers behind a mixer: at one slot per read 100 mW each (wide-band; estimate), at longer reads 1 mW each (estimate: 2.8 nV per root Hz needs about 2 mS, a few tenths of a mW in CMOS).
written: p3_reader8.json, p3_reader8_table.md ; printed: p3_reader8.out"""
import json
import math
import os
import time

HERE = os.path.dirname(os.path.abspath(__file__))
L = lambda f: json.load(open(os.path.join(HERE, f)))
KB = 1.380649e-23
F = L("p3_field8.json")
SLOT = 14.49e-12
B = 70e9
erfc = math.erfc
PARM = {"0.85": (16.7 + 24.9) / 2, "0.40": (23.9 + 44.8) / 2}                  # uW while the clock is on, mean of the two level sets
WIN = 10.4e-12                                                                 # s, integral of the burst's window squared (lane design)

# action of the strip on the arms: size of the read per count over the held one, against the share of its free voltage that the strip follows
act, src = {}, {}
for t, t2 in (("0.85", "85"), ("0.40", "40")):
    f = "cl_k2_%s.json" % t2
    if os.path.exists(os.path.join(HERE, f)):
        d = L(f)
        n = d["n_arms"] * d["C_src_fF"]
        act[t] = [(0.0, 1.0)] + sorted((n / (n + r["load"]), abs(complex(*r["read"])) / r["count"]) for r in d["rows"] if r["comp"] == "A 4")
        src[t] = f
    else:                                                                      # the cloud record's numbers until my own run has ended
        act[t] = {"0.85": [(0.0, 1.0), (0.166, 0.9700), (0.5, 0.9125), (1.0, 0.8335)], "0.40": [(0.0, 1.0), (0.166, 0.9718), (0.5, 0.9189), (1.0, 0.8477)]}[t]
        src[t] = "cloud record (own run not finished)"


def action(t, sh):
    a = act[t]
    for (x0, y0), (x1, y1) in zip(a[:-1], a[1:]):
        if x0 <= sh <= x1 + 1e-9:
            return y0 + (y1 - y0) * (sh - x0) / (x1 - x0)
    return a[-1][1]


# noise of a hot cell per carrier period, steps (Part VII's F of 24.3 and 15.6 for two hot arms: arithmetic; own kinetic runs with noise if they exist)
cell, G3, csrc = {"0.85": 0.5 / 24.3, "0.40": 0.5 / 15.6}, {"0.85": 1.458, "0.40": 1.577}, "Part VII, arithmetic (F of two hot arms 24.3 and 15.6); three periods: lane design"
if os.path.exists(os.path.join(HERE, "p2_noise_summary.json")):
    q = L("p2_noise_summary.json")
    cell = {t: q[t]["cell_spread_1_period"] for t in cell}
    G3 = {t: q[t]["cell_spread_1_period"] / q[t]["cell_spread_3_periods"] for t in cell}
    csrc = "p2_noise_summary.json (kinetic runs with noise)"

eA = math.sqrt(4 * KB * 290 * 50 * 10 * B) * 1e3                               # mV behind the mixer in 70 GHz
lossA = 10 ** (-9.25 / 20)
eA_strip = math.hypot(eA / lossA, eA / lossA * math.sqrt(2660 / (10 ** 0.925 * 2900)))          # with the mixer's own noise
TeB = 290 * (10 ** 1.11 - 1) + (2660 + 10 ** 0.925 * 2900) / 10 ** 1.36        # the amplifier, and behind its 13.6 dB of gain the mixer and amplifier of A
eB = math.sqrt(4 * KB * TeB * 50 * B) * 1e3                                    # mV at the input of the amplifier, 50 ohm
w1 = 2 * math.pi * 1e12


def own(K):
    r = [q for q in F["mV_per_count"] if q["K"] == K and q["space_nm"] == 200 and q["load_fF"] == 0.0][0]
    return r["own_fF"], r["mV_per_count"]


def signal(t, K, load_fF=0.5):
    c, v = own(K)
    sh = c / (c + load_fF)
    return v[t] * sh * action(t, sh)


def signalB(t, K):
    """strip into 50 ohm: divider of the strip's reactance and 50 ohm; the strip then follows only a part of its free voltage"""
    c, v = own(K)
    X = 1 / (w1 * c * 1e-15)
    h = 50 / math.hypot(50, X)
    return v[t] * h * action(t, h)


def powerC(t, K):
    """power (W, one strip) of one count into a resistance equal to the strip's reactance: V^2 / (4 X), V peak open"""
    c, v = own(K)
    X = 1 / (w1 * c * 1e-15)
    return (v[t] * 1e-3 * action(t, 0.7)) ** 2 / (4 * X)


out = dict(what=__doc__.split("\n")[0], action_source=src, arms_noise_source=csrc, noise_mV_one_slot=dict(A_at_the_strip=eA_strip, B_at_the_input=eB, C_W_per_Hz=3e-19), table=[], wanted=[], converter=[])
print("noise in one slot (70 GHz), referred to one strip: A %.2f mV, B %.2f mV (into 50 ohm), C %.1f nW ; action of the strip from: %s ; arms' noise: %s" % (eA_strip, eB, 3e-19 * B * 1e9, src, csrc))
FIX = {"0.85": 0.067, "0.40": 0.077}


def spread(t, K, N, reader, M=1, load=0.5):
    """(reader's spread, arms' spread) in counts for a read over N slots with M taps"""
    k = max(1, K // M)
    if reader == "A":
        r = eA_strip / math.sqrt(2) / signal(t, k, load)
    elif reader == "B":
        r = eB / math.sqrt(2) / signalB(t, k)
    else:
        r = math.sqrt(3e-19 * B / powerC(t, k)) / math.sqrt(2)
    return r * math.sqrt(M) / math.sqrt(N), cell[t] * math.sqrt(K) / G3[t] / math.sqrt(N)


ETA = 0.002                                                                    # 1-THz power over supply power, best published near 1 THz (source 31)
bits_of = lambda K: math.log2(6.11 * 2 * K / math.sqrt(12))
# published energy per conversion step at the rate of the read (P7-3-41: 235 mW, 72 GS/s, 4.8 effective bits at fast inputs ; source 3 ; source 2 ; source 4, not checked)
FOM = [(1, 117e-15, "72 GS/s, 117 fJ per step (P7-3-41, from its power and effective bits)"), (4, 58e-15, "8.8 GS/s, 58 fJ (source 3)"), (40, 16.7e-15, "1.5 GS/s, 16.7 fJ (source 2)"), (1000, 2.5e-15, "8 MS/s, 2.5 fJ (source 4, not checked)")]


def conv(K, N):
    e = [f for n, f, _ in FOM if N >= n][-1]
    return e * 2 ** (bits_of(K) + 1)


def energy(t, K, N, reader, M=1):
    T = N * SLOT
    arms = 2 * K * PARM[t] * 1e-6 * WIN * N
    lo = {"A": 1.5e-3, "B": 1.5e-3, "C": 0.07e-3}[reader] * 2 * M * T
    am = {"A": 0.1 if N < 4 else 1e-3, "B": 55e-3, "C": 0.1 if N < 4 else 1e-3}[reader] * 2 * M * T
    cv = conv(K, N)
    return arms, lo, am, cv, arms + lo + am + cv


md = ["| reader, friction | K | " + " | ".join("%s: F, wrong per read, pJ per read" % n for n in ("1 slot (14.5 ps)", "10 slots (0.14 ns)", "100 slots (1.4 ns)", "10,000 slots (145 ns)")) + " | arms alone, F in one slot (3 periods) |", "|---|---|---|---|---|---|---|"]
fm = lambda p: "<1e-20" if p < 1e-20 else "%.0e" % p
for reader in ("A", "B", "C"):
    print("\nreader %s: F with parity (arms + reader ; with the fixed errors) and wrong reads, for a read over N slots ; one tap, load 0.5 fF for A" % reader)
    for t in ("0.85", "0.40"):
        for K in (1, 2, 4, 8, 16, 32):
            s = "  %s ps K %2d: signal %s |" % (t, K, "%.2f mV" % signal(t, K) if reader == "A" else "%.2f mV" % signalB(t, K) if reader == "B" else "%.2f nW" % (powerC(t, K) * 1e9))
            ce = []
            for N in (1, 10, 100, 1000, 10000):
                r, a = spread(t, K, N, reader)
                f0 = 1 / math.hypot(r, a)
                fx = FIX[t] * math.sqrt(K / 16)
                f1 = 1 / math.sqrt(r * r + a * a + fx * fx)
                en = energy(t, K, N, reader)
                out["table"].append(dict(reader=reader, friction_ps=t, K=K, slots=N, read_time_ps=N * 14.49, spread_reader=r, spread_arms=a, fixed=fx, F_parity=f0, wrong_per_read=erfc(f0 / math.sqrt(2)), F_parity_with_fixed=f1, wrong_with_fixed=erfc(f1 / math.sqrt(2)), F_plain=f0 / 2, wrong_plain=erfc(f0 / 2 / math.sqrt(2)), F_arms_only=1 / a, energy_pJ=[v * 1e12 for v in en], energy_per_product_fJ=en[-1] / K * 1e15))
                s += " N %d: %.1f (%s) ; %.1f (%s) ; %.2f pJ |" % (N, f0, fm(erfc(f0 / math.sqrt(2))), f1, fm(erfc(f1 / math.sqrt(2))), en[-1] * 1e12)
                if N != 1000:
                    ce.append("%.1f, %s, %.2g" % (f1, fm(erfc(f1 / math.sqrt(2))), en[-1] * 1e12))
            print(s)
            if reader == "A":
                md.append("| %s, %s ps | %d | " % (reader, t, K) + " | ".join(ce) + " | %.0f |" % (1 / spread(t, K, 1, reader)[1]))

print("\nslots needed for 1e-9 wrong per read (F = 6.11 with parity), without and with the fixed errors, and what one read then costs (pJ)")
md2 = ["| reader | friction | K | taps | slots for one wrong read in 10^9 | ns | arms | oscillator | amplifiers | converter | all, pJ | fJ per product | of it the arms | from the supply (0.2 % at 1 THz): pJ per product | J per token |", "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
for reader in ("A", "B", "C"):
    for t in ("0.85", "0.40"):
        for K, M in ((1, 1), (2, 1), (4, 1), (8, 1), (8, 2), (16, 1), (16, 4), (32, 8)):
            r1, a1 = spread(t, K, 1, reader, M)
            fx = FIX[t] * math.sqrt(K / 16)
            need = 1 / 6.11 ** 2                                              # 1e-9 wrong per read
            N0 = max(1.0, (r1 * r1 + a1 * a1) / need)
            N1 = max(1.0, (r1 * r1 + a1 * a1) / (need - fx * fx)) if need > fx * fx else None
            N = math.ceil(N1 if N1 else N0)
            T = N * SLOT
            arms, lo, am, cv, tot = energy(t, K, N, reader, M)
            sup = (arms + lo) / ETA + am + cv
            out["wanted"].append(dict(supply_pJ=sup * 1e12, supply_per_product_pJ=sup / K * 1e12, supply_per_token_J=sup / K * 8 * 25.6e9, reader=reader, friction_ps=t, K=K, taps=M, slots_without_fixed_errors=N0, slots=N, read_time_ns=T * 1e9, energy_pJ=dict(arms=arms * 1e12, local_oscillator=lo * 1e12, amplifiers=am * 1e12, converter=cv * 1e12, all=tot * 1e12), energy_per_product_fJ=tot / K * 1e15, arms_only_per_product_fJ=arms / K * 1e15))
            print("   %s %s ps K %2d, %d tap(s): N %6.1f (with fixed errors %s) ; %.2f ns ; arms %.3f, oscillator %.3f, amplifiers %.3f, converter %.2f, all %.2f pJ per read ; %.0f fJ per product (arms alone %.2f)" % (
                reader, t, K, M, N0, "%.1f" % N1 if N1 else "never", T * 1e9, arms * 1e12, lo * 1e12, am * 1e12, cv * 1e12, tot * 1e12, tot / K * 1e15, arms / K * 1e15))
            md2.append("| %s | %s | %d | %d | %d | %.2f | %.3f | %.2f | %.2f | %.2f | %.2f | %.0f | %.1f | %.1f | %.2f |" % (reader, t, K, M, N, T * 1e9, arms * 1e12, lo * 1e12, am * 1e12, cv * 1e12, tot * 1e12, tot / K * 1e15, arms / K * 1e15, sup / K * 1e12, sup / K * 8 * 25.6e9))

# how little oscillator power a mixer as quiet as A may take, so that a token costs 1.95 J at the supply (a whole graphics card; external, Part III, through lane arch)
out["break_even"] = []
print("\noscillator power per mixer at which a token costs 1.95 J at the supply (noise of A):")
for r in out["wanted"]:
    if r["reader"] == "A" and r["K"] <= 16:
        read = 1.95 / (8 * 25.6e9) * r["K"]                                    # J per read
        e = r["energy_pJ"]
        left = read - (e["amplifiers"] + e["converter"]) * 1e-12 - e["arms"] * 1e-12 / ETA
        p = left * ETA / (2 * r["taps"] * r["read_time_ns"] * 1e-9)
        out["break_even"].append(dict(friction_ps=r["friction_ps"], K=r["K"], taps=r["taps"], oscillator_mW=p * 1e3 if p > 0 else None))
        print("   %s ps K %2d, %d tap(s): %s" % (r["friction_ps"], r["K"], r["taps"], "%.2f mW" % (p * 1e3) if p > 0 else "never (the arms and the electronics alone take more)"))
# an ideal reader: one slot per read, only the clock of the arms, from the supply
out["ideal_reader_one_slot"] = {t: dict(clock_per_product_fJ=2 * PARM[t] * 1e-6 * WIN * 1e15, supply_per_product_pJ=2 * PARM[t] * 1e-6 * WIN / ETA * 1e12, supply_per_token_J=2 * PARM[t] * 1e-6 * WIN / ETA * 8 * 25.6e9) for t in PARM}
print("\nan ideal reader and one slot per read: the clock of the arms alone, from a supply with 0.2 %: " + " ; ".join("%s ps %.2f fJ per product at 1 THz, %.2f pJ from the supply, %.3f J per token" % (t, v["clock_per_product_fJ"], v["supply_per_product_pJ"], v["supply_per_token_J"]) for t, v in out["ideal_reader_one_slot"].items()))
print("\nconverter: effective bits so that its own error alone leaves F = 6.11 with parity: full scale 2 K counts, error (2 K) / (2^E root 12)")
for K in (1, 2, 4, 8, 16, 32):
    out["converter"].append(dict(K=K, valid_counts=K + 1, effective_bits=bits_of(K)))
    print("   K %2d: %2d valid counts, %.1f effective bits" % (K, K + 1, bits_of(K)))
print("published energy per step: " + " ; ".join(c for _, _, c in FOM))
out["converter_steps"] = [dict(from_slots=n, J_per_step=f, source=c) for n, f, c in FOM]
json.dump(out, open(os.path.join(HERE, "p3_reader8.json"), "w"), indent=1)
open(os.path.join(HERE, "p3_reader8_table.md"), "w", encoding="utf-8").write("\n".join(md) + "\n\n" + "\n".join(md2) + "\n")
print("written", time.strftime("%Y-%m-%d %H:%M:%S"))
