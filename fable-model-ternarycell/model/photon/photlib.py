# -*- coding: utf-8 -*-
"""photlib.py (lane photon, Part VIII): the arithmetic of a row or a tap that is read by light.  Own program, written from the record's printed inputs, from physics and from
the published values of sources.md; no program of the cloud record was open when it was written.
Label of its results: design arithmetic (one program; for the record's numbers it is the second program).

The set-up that the record names: each of the two strips of a row is one rail of a plasmonic slot; the two slots are the two arms of a Mach-Zehnder modulator at its half-way point.
  phase of one count      phi1 = pi V1 L / (Vpi L_pi), V1 = voltage of one count (peak at 1 THz) on ONE strip, the two strips carry opposite signs (push-pull, one slot per strip)
  V1 under load           V1 = Q1 / (C_own + C_slot) x action ; Q1 = charge of one count (field calculation), action = what the strip's voltage does back to the arms (kinetic runs)
  light                   P = power in one slot, two slots ; transmission of a slot 10^(-a L / 10), then a converter ; q = share of the transmitted light that is counted
                          (1 = both outputs, balanced ; 1/2 = one output) ; eta = quantum efficiency of the detector
  shot noise in counts    sigma = k / (sqrt(N) phi1), N = photons counted.  One output: signal N phi, noise root N, with N its own mean number; both outputs: the same formula with N = all
  k                       how the light is laid on the wave cos(w t):  root 2 = steady light and a detector that follows 1 THz ; 2 = light that beats at 1 THz (two lasers) and a slow detector ;
                          1 = short flashes on the crest of every period and a slow detector (the best that any light can do)
  F                       valid counts lie two steps apart, so F = 1 / total spread ; total^2 = shot^2 + arms^2 + fixed^2"""
import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
MOD = os.path.join(HERE, "..")
J = lambda *p: json.load(open(os.path.join(MOD, *p), encoding="utf-8"))
H, C0, KB, QE = 6.62607015e-34, 2.99792458e8, 1.380649e-23, 1.602176634e-19
PS = ("0.85", "0.40")
SLOT = 14.49e-12
W1 = 2 * math.pi * 1e12
ARM, SPACE = 0.686, 0.200                                                     # um: width of an arm's sheet along the strip, space between arms (Part VII)
HNU = H * C0 / 1.55e-6                                                        # J per photon at 1.55 um

F8 = J("physics", "p3_field8.json")
NS = J("physics", "p2_noise_summary.json")
CELL1 = {t: NS[t]["cell_spread_1_period"] for t in PS}
CELL3 = {t: NS[t]["cell_spread_3_periods"] for t in PS}
Q1 = {t: F8["held_current_uA_per_count"][t] * 1e-6 / W1 for t in PS}          # C per count, peak
FIX16 = {"trimmed": {"0.85": 0.067, "0.40": 0.077}, "no trim": {"0.85": 0.177, "0.40": 0.205}}   # lane design's middle budget for a row of 16, steps (as arch2 uses it)

ACT = {}
for _t, _f in (("0.85", "cl_k2_85.json"), ("0.40", "cl_k2_40.json")):
    _d = J("physics", _f)
    _n = _d["n_arms"] * _d["C_src_fF"]
    ACT[_t] = [(0.0, 1.0)] + sorted((_n / (_n + r["load"]), abs(complex(*r["read"])) / r["count"]) for r in _d["rows"] if r["comp"] == "A 4")


def action(t, share):
    a = ACT[t]
    for (x0, y0), (x1, y1) in zip(a[:-1], a[1:]):
        if x0 <= share <= x1 + 1e-12:
            return y0 + (y1 - y0) * (share - x0) / (x1 - x0)
    return a[-1][1]


def geometry(K, spaces=True):
    """length (um) and own capacitance of the strip (fF) of K cells"""
    n = 2 * K
    L = n * ARM + ((n - 1) * SPACE if spaces else 0.0)
    C = n * F8["arm_source_fF"] + ((n - 1) * F8["space_200nm_fF"] if spaces else 0.0)
    return L, C


# the published modulator (sources.md no. 1): one Mach-Zehnder modulator of two slots, about 3 fF at 20 um, so 0.075 fF per um and slot
HENI = dict(name="130 V um (measured device, 130-nm slot)", VpiL=130.0, loss=0.5, c_slot=3.0 / 2 / 20.0, conv_out=1.7, P=10 ** 0.8 * 1e-3)
CLASS40 = dict(name="40 V um (published for the class; its loss and capacitance not found: loss as above, capacitance x 130/80)", VpiL=40.0, loss=0.5, c_slot=3.0 / 2 / 20.0 * 130 / 80, conv_out=1.7, P=10 ** 0.8 * 1e-3)
PROJ = dict(name="10.4 V um (projection of the paper of the measured device: 80-nm slot, 1,000 pm/V)", VpiL=130.0 / 2 * 160 / 1000, loss=0.5, c_slot=3.0 / 2 / 20.0 * 130 / 80, conv_out=0.5, P=10 ** 0.8 * 1e-3)


def volts(t, K, dev, spaces=True, with_action=True):
    """voltage of one count (V, peak) on one strip with one slot of the modulator on it"""
    L, C = geometry(K, spaces)
    CL = dev["c_slot"] * L
    sh = C / (C + CL)
    return Q1[t] / ((C + CL) * 1e-15) * (action(t, sh) if with_action else 1.0), sh


def phase(t, K, dev, spaces=True, with_action=True):
    L, _ = geometry(K, spaces)
    v, _ = volts(t, K, dev, spaces, with_action)
    return math.pi * v * L / dev["VpiL"]


def transmission(K, dev, spaces=True):
    L, _ = geometry(K, spaces)
    return 10 ** (-(dev["loss"] * L + dev["conv_out"]) / 10)


def shot(t, K, dev, E_slots, k=math.sqrt(2), q=1.0, eta=1.0, spaces=True, with_action=True):
    """shot noise in counts for a light energy E_slots (J, both slots together, at their input)"""
    N = E_slots / HNU * transmission(K, dev, spaces) * q * eta
    return k / (math.sqrt(N) * phase(t, K, dev, spaces, with_action)), N


def light_for(t, K, dev, sigma, k=math.sqrt(2), q=1.0, eta=1.0, spaces=True, with_action=True):
    """photons counted and light energy into both slots (J) for a shot noise of sigma counts"""
    N = (k / (sigma * phase(t, K, dev, spaces, with_action))) ** 2
    return N, N * HNU / (transmission(K, dev, spaces) * q * eta)


def wall(laser, coupler_dB=2.5, conv_in_dB=1.7):
    """light into the slots per energy from the wall: laser, fibre or chip coupler, converter in front of the slots"""
    return laser * 10 ** (-(coupler_dB + conv_in_dB) / 10)


def two_q(F):
    return math.erfc(F / math.sqrt(2))
