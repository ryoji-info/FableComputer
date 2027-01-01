# -*- coding: utf-8 -*-
"""reader8.py: what a reader of published parts sees of a row of K cells (lane arch).
Rebuilt from Part VII's numbers alone; label: design arithmetic (one program) on Part VII's kinetic check, field calculation and arithmetic on published devices.

  level(K, load, ps)     mV on one strip per count (peak at 1 THz) for a row of K cells = 2K arms and a reader's capacitance in fF
  SRX                    noise of the receiver referred to one strip, mV, for a read in one slot, both strips used
  noise(K, load, ps)     (reader, arms) noise of one read of one slot, in steps (counts)
  slots(...)             how many slots a read must last so that its noise is small enough; noise of independent slots averages as one over the root
Sources: part7\\model3\\physics\\REPORT.md, P4 table 'difference of the bits, strip not held': 68.6 / 33.1 mV (0.85 ps) and 46.3 / 22.3 mV (0.40 ps) at 0 / 0.2 fF for one arm;
the same report, P2 (mixer 9.25 dB, amplifier 0.75 mV in 70 GHz, both strips); Part VII, Section 11.3 (F = 24 and 16 for two hot arms);
the strip's action on the arms: factor 1 - a / (1 + load / arms), a = 0.18 and 0.16, set by the cloud record's k2 (0.82, 0.91, 0.97 and 0.84, 0.92, 0.97) and met by Part VII's pairs (0.85, 0.88 and 0.87, 0.89)."""
import math

C_ARM = 0.1865
VC = {"0.85": 68.6 * C_ARM, "0.40": 46.3 * C_ARM}
ACT = {"0.85": 0.18, "0.40": 0.16}
SRX = 0.75 * 10 ** (9.25 / 20) / math.sqrt(2)
SIGMA_HOT = {"0.85": 0.5 / 24, "0.40": 0.5 / 16}


def level(K, load, ps, action=True):
    c = 2 * K * C_ARM
    return VC[ps] * ((1 - ACT[ps] / (1 + load / c)) if action else 1.0) / (c + load)


def noise(K, load, ps):
    return SRX / level(K, load, ps), SIGMA_HOT[ps] * math.sqrt(K)


def slots(K, load, ps, allowed_steps):
    a, b = noise(K, load, ps)
    n = (a * a + b * b) / allowed_steps ** 2
    return n, max(1, math.ceil(n - 1e-9))


def self_test():
    """against Part VII's own table; returns a list of (case, here, Part VII)"""
    r = [("level %s ps, %d arms, %.1f fF, mV" % (ps, n, l), VC[ps] / (n * C_ARM + l), w) for ps, n, l, w in
         (("0.85", 2, 0.2, 22.3), ("0.85", 2, 0.5, 14.7), ("0.85", 3, 0.5, 12.1), ("0.40", 2, 0.2, 15.1), ("0.40", 3, 0.2, 11.4))]
    Fa = {"0.85": 34.4, "0.40": 22.1}
    for ps, n, l, w in (("0.85", 1, 0.2, 10.3), ("0.85", 2, 0.2, 7.0), ("0.85", 2, 0.5, 4.7), ("0.85", 3, 0.5, 3.9), ("0.40", 2, 0.5, 3.2), ("0.40", 7, 0.5, 1.5)):
        fr = VC[ps] / (n * C_ARM + l) / 2 / SRX
        r.append(("F %s ps, %d arms, %.1f fF" % (ps, n, l), 1 / math.sqrt(n / Fa[ps] ** 2 + 1 / fr ** 2), w))
    for ps, l, w in (("0.85", 0.0, 1.79), ("0.85", 6, 0.98), ("0.85", 30, 0.35), ("0.40", 0.0, 1.23), ("0.40", 6, 0.66), ("0.40", 30, 0.23)):
        r.append(("row of 16, %s ps, %g fF, mV per count (cloud record, k2)" % (ps, l), level(16, l, ps), w))
    return r


if __name__ == "__main__":
    for c, a, b in self_test():
        print("%-62s %.3f  (%.3g)" % (c, a, b))
