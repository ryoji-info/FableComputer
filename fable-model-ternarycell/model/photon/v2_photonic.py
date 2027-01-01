# -*- coding: utf-8 -*-
"""v2_photonic.py (lane photon, Part VIII): V2, the arithmetic of the cloud record on a photonic read again, with a program of my own.
Written from the record's printed inputs, from physics and from the published values in sources.md, BEFORE any program of the record was open (it was not on this computer; see notes.md).
Label: design arithmetic (one program); for the record's numbers it is the second program.
Part A  the record's numbers from the record's inputs: which set of assumptions gives them
Part B  the same with this study's inputs (spaces between the arms, noise of hot arms, light only while the read lasts)
Part C  the most that light can do with these modulators
Part D  the record's items 2, 3, 4 ; Part E  the strip's resistance
written: v2_photonic.json ; usage: PY_VENV -B -X utf8 v2_photonic.py > v2_photonic.out"""
import itertools
import json
import math
import os
import time

import numpy as np

import photlib as P

OUT = dict(what="V2: the record's arithmetic again", made_by="lane photon, v2_photonic.py", label="design arithmetic (one program; the second program on the record)", time=time.strftime("%Y-%m-%d %H:%M:%S"))
say = lambda *a: print(*a)
PS = P.PS
say(OUT["what"], OUT["time"])
R2 = math.sqrt(2)

# ---------------------------------------------------------------------------------------------------------------- A
say("\nA. the record's numbers from its own inputs")
REC = dict(V={"0.85": 1.79e-3, "0.40": 1.23e-3}, L=21.95, C_own=32 * P.F8["arm_source_fF"], arms={"0.85": 1 / 12, "0.40": 1 / 8})
P2 = 2 * 10 ** 0.8 * 1e-3                                                     # W in the two slots
E_pub = P2 * P.SLOT                                                           # J per read if the light is on for a whole slot of the study
Nin = E_pub / P.HNU
tr = 10 ** (-0.5 * REC["L"] / 10)
say("  light: 8 dBm in each of two slots for one slot of 14.49 ps = %.4f pJ = %.4g photons into the slots ; slot loss %.2f dB leaves %.4f" % (E_pub * 1e12, Nin, 0.5 * REC["L"], tr))
cand = {}
for nm, x in (("slots alone", 1.0), ("and the converter behind them (1.7 dB)", 10 ** -0.17), ("and half of the light on one detector", 10 ** -0.17 * 0.5), ("half of the light, no converter", 0.5)):
    cand[nm] = Nin * tr * x
    say("     photons counted, %-42s %.4g" % (nm + ":", cand[nm]))
Nrec = cand["and half of the light on one detector"]
say("  -> the record's 3.85e4 is the last but one: slot loss, one converter of 1.7 dB, and the one half of the light that a single output gets at the half-way point (%.4g)" % Nrec)
# which assumptions give 9.5 / 14 counts and 114 / 112 times?
fits = []
for (cn, CL), act, (kn, k) in itertools.product((("no load", 0.0), ("1.5 fF", 1.5), ("1.65 fF", 3 * REC["L"] / 20 / 2), ("1.87 fF", 3.4 * REC["L"] / 20 / 2), ("3 fF", 3.0), ("3.29 fF", 3 * REC["L"] / 20), ("3.4 fF", 3.4), ("6 fF", 6.0)), (False, True), (("1", 1.0), ("root 2", R2), ("2", 2.0))):
    s = {}
    for t in PS:
        sh = REC["C_own"] / (REC["C_own"] + CL)
        v = REC["V"][t] * sh * (P.action(t, sh) / P.action(t, 1.0) if act else 1.0)
        s[t] = k / (math.sqrt(Nrec) * math.pi * v * REC["L"] / 130.0)
    dev = max(abs(s["0.85"] / 9.5 - 1), abs(s["0.40"] / 14.0 - 1))
    fits.append(dict(load_per_strip=cn, action_of_the_strip=act, k=kn, counts=s, times_the_arms={t: s[t] / REC["arms"][t] for t in PS}, largest_difference=dev))
fits.sort(key=lambda f: f["largest_difference"])
say("  shot noise in counts for 3.85e4 photons, 130 V um, the best four of %d sets of assumptions (record: 9.5 / 14, 114 / 112 times the arms' own 1/12 and 1/8):" % len(fits))
for f in fits[:4]:
    say("     load on a strip %-8s strip's action %-5s k = %-6s: %.2f / %.2f counts ; %.0f / %.0f times ; within %.1f %%" % (f["load_per_strip"], f["action_of_the_strip"], f["k"], f["counts"]["0.85"], f["counts"]["0.40"], f["times_the_arms"]["0.85"], f["times_the_arms"]["0.40"], 100 * f["largest_difference"]))
best = fits[0]
OUT["A"] = dict(E_published_light_pJ=E_pub * 1e12, photons_into_the_slots=Nin, slot_transmission=tr, photons=cand, fits=fits[:8])
# F of 6 on 17 valid counts
A6 = {}
for nm, s, tlist in (("130 V um", {"0.85": 9.5, "0.40": 14.0}, PS), ("40 V um", {"0.85": 40 / 12, "0.40": 40 / 8}, PS)):
    for t in tlist:
        al = math.sqrt(1 / 36 - REC["arms"][t] ** 2)
        x = (s[t] / al) ** 2
        A6["%s, %s ps" % (nm, t)] = dict(shot_noise_allowed=al, times_the_light=x, photons=x * 3.85e4, pJ_into_the_slots=x * E_pub * 1e12, J_per_token_into_the_slots=x * E_pub * 1.28e10, VpiL_needed=(130.0 if nm.startswith("130") else 40.0) / (s[t] / al), wave_larger=s[t] / al)
        a = A6["%s, %s ps" % (nm, t)]
        say("  F 6 with the arms' noise inside, %-9s %s ps: %.0f times the light, %.2g photons, %.0f pJ, %.2f J per token into the slots ; or %.2f V um ; or a wave %.0f times larger" % (nm, t, x, a["photons"], a["pJ_into_the_slots"], a["J_per_token_into_the_slots"], a["VpiL_needed"], a["wave_larger"]))
OUT["A_F6"] = A6
lo, hi = A6["40 V um, 0.85 ps"]["J_per_token_into_the_slots"], A6["130 V um, 0.40 ps"]["J_per_token_into_the_slots"]
w = dict(low=lo / 11, high=hi / 990)
say("  from the wall: the record's 11 and 990 J ask for %.1f %% and %.1f %% of the wall's energy in the slots ; a laser of 30 %% and 10 %% behind a coupler of 2.5 dB and a converter of 1.7 dB gives %.1f %% and %.1f %% (%.1f and %.0f J)" % (100 * w["low"], 100 * w["high"], 100 * P.wall(0.30), 100 * P.wall(0.10), lo / P.wall(0.30), hi / P.wall(0.10)))
OUT["A_wall"] = dict(record_must_have_taken=w, a_set_that_gives_it={"laser 30 %, 4.2 dB": lo / P.wall(0.30), "laser 10 %, 4.2 dB": hi / P.wall(0.10)}, mine={"laser 18 %, 4.2 dB": P.wall(0.18)})

# ---------------------------------------------------------------------------------------------------------------- B
say("\nB. the same with this study's inputs, row of 16 (2 x 8 dBm)")
B = {}
for dev in (P.HENI, P.CLASS40):
    for t in PS:
        for nm, sp, T, k, q, arms in (("as the record (arms side by side, light for a whole slot, one output)", False, P.SLOT, R2, 0.5, REC["arms"][t]),
                                      ("as drawn (200 nm between the arms), light for a whole slot, one output, hot arms' noise of three periods", True, P.SLOT, R2, 0.5, 4 * P.CELL3[t]),
                                      ("as drawn, light only for the three periods that a slot gives to a read, both outputs", True, 3e-12, R2, 1.0, 4 * P.CELL3[t]),
                                      ("the same with one period", True, 1e-12, R2, 1.0, 4 * P.CELL1[t])):
            L, C = P.geometry(16, sp)
            E = P2 * T
            s, N = P.shot(t, 16, dev, E, k, q, spaces=sp)
            v, sh = P.volts(t, 16, dev, sp)
            r = dict(length_um=L, mV_per_count_loaded=v * 1e3, share=sh, phase_mrad=1e3 * P.phase(t, 16, dev, sp), loss_dB=-10 * math.log10(P.transmission(16, dev, sp)), photons_counted=N, shot_counts=s, arms_counts=arms, times_the_arms=s / arms)
            al2 = 1 / 36 - arms ** 2
            if al2 > 0:
                n, e = P.light_for(t, 16, dev, math.sqrt(al2), k, q, spaces=sp)
                r.update(photons_for_F6=n, pJ_for_F6=e * 1e12, times_the_light=e / E, J_per_token=e * 12799180800, J_per_token_wall_18=e * 12799180800 / P.wall(0.18), J_per_token_wall_10_35=[e * 12799180800 / P.wall(x) for x in (0.35, 0.10)], VpiL_needed_at_the_published_light=dev["VpiL"] / math.sqrt(e / E), power_per_slot_W=e / 2 / T)
            B["%s | %s ps | %s" % (dev["name"].split(" (")[0], t, nm)] = r
            say("  %-8s %s ps  %s" % (dev["name"].split(" (")[0], t, nm))
            say("       %.2f um, %.2f mV per count under load, %.3f mrad ; loss %.1f dB ; %.3g photons counted ; shot noise %.1f counts = %.0f times the arms' %.3f" % (L, v * 1e3, r["phase_mrad"], r["loss_dB"], N, s, s / arms, arms))
            if al2 > 0:
                say("       F 6: %.2g photons, %.0f pJ into the slots, %.0f times the light ; %.1f J per token into the slots, %.0f J from the wall (18 %% laser; %.0f to %.0f with 35 to 10 %%) ; or %.2f V um" % (r["photons_for_F6"], r["pJ_for_F6"], r["times_the_light"], r["J_per_token"], r["J_per_token_wall_18"], *r["J_per_token_wall_10_35"], r["VpiL_needed_at_the_published_light"]))
            else:
                say("       F 6 is out of reach at any light: the arms' own noise alone gives F %.2f" % (1 / arms))
OUT["B"] = B

# ---------------------------------------------------------------------------------------------------------------- C
say("\nC. the most favourable optics for a row of 16: both outputs, a perfect detector, flashes on the crest of every period (k = 1), no converter behind the slots")
C_ = {}
for dev0 in (P.HENI, P.CLASS40, P.PROJ):
    dev = dict(dev0, conv_out=0.0)
    for t in PS:
        al = math.sqrt(1 / 36 - (4 * P.CELL3[t]) ** 2)
        n, e = P.light_for(t, 16, dev, al, 1.0, 1.0)
        C_["%s, %s ps" % (dev["name"].split(" (")[0], t)] = dict(photons=n, pJ=e * 1e12, J_per_token=e * 12799180800, times_2x8dBm_for_a_whole_slot=e / E_pub, J_per_token_wall_18=e * 12799180800 / P.wall(0.18), slots_at_2x8dBm=e / E_pub)
        say("  %-10s %s ps: %.2g photons, %.2f pJ, %.3g times the published light of a whole slot ; %.3g J per token into the slots, %.3g J from the wall" % (dev["name"].split(" (")[0], t, n, e * 1e12, e / E_pub, e * 12799180800, e * 12799180800 / P.wall(0.18)))
OUT["C"] = C_

# area
ar = dict(per_reader_um2=2 * 25 * 3.0, row_sheet_um2=16 * 0.80262, row_with_spaces_um2=16 * 1.39102, tap_with_spaces_um2=4 * 1.39102)
ar.update(rows_record=ar["per_reader_um2"] / ar["row_sheet_um2"], rows_study=ar["per_reader_um2"] / ar["row_with_spaces_um2"], taps_study=ar["per_reader_um2"] / ar["tap_with_spaces_um2"], cm2_all_rows=ar["per_reader_um2"] * 1599897600 / 1e8, cm2_all_taps=ar["per_reader_um2"] * 6399590400 / 1e8)
OUT["area"] = ar
say("\narea of one modulator as published (two phase shifters of 25 x 3 um): %.0f um2 = %.1f rows of bare sheet, %.1f rows with 200 nm of space, %.0f taps of 4 ; for all rows %.0f cm2, for all taps %.0f cm2 (the cells: 356 cm2)" % (ar["per_reader_um2"], ar["rows_record"], ar["rows_study"], ar["taps_study"], ar["cm2_all_rows"], ar["cm2_all_taps"]))

# ---------------------------------------------------------------------------------------------------------------- D
say("\nD. item 2: M rows before one detector")
rng = np.random.default_rng(20261227)
M = 8
D2 = dict(rule="M rows, each with its own modulator, their light on one pair of detectors: signal of a count N phi1, noise root(M N): to keep F every row needs M times the light")
phi1, N0 = 0.02, 2.0e5                                                        # a drawn test: Poisson light of 8 modulators on one balanced pair ; numbers chosen for speed, the ratio is what counts
s1 = []
for m, n in ((1, N0), (M, N0), (M, M * N0)):
    a = rng.poisson(m * n / 2 * (1 + phi1 / m), 400000).astype(float) - rng.poisson(m * n / 2 * (1 - phi1 / m), 400000)     # one row carries one count, the others zero: phase phi1 on 1/m of the light
    s1.append((a.mean(), a.std(), a.std() / a.mean()))
D2.update(noise_per_count_one_row=s1[0][2], noise_per_count_8_rows_same_light=s1[1][2], ratio_same_light=s1[1][2] / s1[0][2], noise_per_count_8_rows_8_times_the_light=s1[2][2], ratio_8_times=s1[2][2] / s1[0][2])
say("  drawn (Poisson, 400,000 reads): noise per count with 8 rows on one detector pair %.3f times that of one row at the same light per row (root 8 = %.3f) ; with 8 times the light per row %.3f times" % (D2["ratio_same_light"], math.sqrt(8), D2["ratio_8_times"]))
D2["in_series"] = dict(loss_dB_of_8_rows=8 * 0.5 * REC["L"], note="the other way, one light path through the slots of 8 rows one after another: the phases add without more noise, but the light then crosses 8 times the slot")
say("  the other way, one path through 8 rows in series: %.0f dB of slot loss: worse still" % D2["in_series"]["loss_dB_of_8_rows"])
OUT["D2"] = D2

bits = 1.27991808e10 * 5
conv = 0.667 / 90e9
D3 = dict(bits_per_token=bits, J_at_1_6_fJ=bits * 1.6e-15, J_at_2_fJ=bits * 2e-15, J_at_1_pJ=bits * 1e-12, converter_pJ_per_read=conv * 1e12, converter_J_per_token=conv * 1.27991808e10, converter_effective_bits=[(x - 1.76) / 6.02 for x in (33.0, 36.0)], bits_that_17_valid_counts_need=dict(information=math.log2(17), effective_bits_for_F6=math.log2(6 * 2 * 16 / math.sqrt(12))))
say("\nD. item 3: %.3g bits per token ; %.3g to %.3g J at 1.6 to 2 fJ per bit ; %.3f J at 1 pJ ; converter %.2f pJ per read, %.4f J per token ; it has %.1f to %.1f effective bits, a row of 16 with F 6 asks for %.1f" % (bits, D3["J_at_1_6_fJ"], D3["J_at_2_fJ"], D3["J_at_1_pJ"], D3["converter_pJ_per_read"], D3["converter_J_per_token"], *D3["converter_effective_bits"], D3["bits_that_17_valid_counts_need"]["effective_bits_for_F6"]))
OUT["D3"] = D3

say("\nD. item 4: the sheet's absorption at 1.55 um (interband, 0.8 eV), graphene with the density and the temperature of the hot arm")
HV = 1.054571817e-34 / P.QE * 1e6                                             # eV m: hbar v
kT = lambda T: P.KB * T / P.QE


def fd(x):
    return 1 / (np.exp(np.clip(x, -700, 700)) + 1)


def net_density(mu, T):
    """electrons minus holes, 1/m2"""
    e = np.linspace(0, 3.0, 60001)
    g = 2 * e / (math.pi * HV ** 2)
    y = g * (fd((e - mu) / kT(T)) - fd((e + mu) / kT(T)))
    return float(np.sum((y[1:] + y[:-1]) / 2) * (e[1] - e[0]))


def mu_of(n, T):
    a, b = 0.0, 1.5
    for _ in range(60):
        c = (a + b) / 2
        a, b = (c, b) if net_density(c, T) < n else (a, c)
    return (a + b) / 2


def absorption(n, T, ev=P.HNU / P.QE):
    """share of the full interband absorption (2.3 % of light that crosses the sheet once)"""
    m = mu_of(n, T)
    return float(fd((-ev / 2 - m) / kT(T)) - fd((ev / 2 - m) / kT(T))), m


D4 = []
for t, step, TL, TH in (("0.85", 0.5556, 568.0, 619.0), ("0.40", 0.3747, 624.0, 726.0)):
    for lev, n0, T in (("L (2.0 units under the strip)", 2.0, TL), ("H (1.2 units under the strip)", 1.2, TH)):
        a0, m0 = absorption(n0 * 1e16, T)
        ap, _ = absorption((n0 + step / 2) * 1e16, T)
        am, _ = absorption((n0 - step / 2) * 1e16, T)
        d = dict(friction_ps=t, level=lev, T_K=T, mu_meV=m0 * 1e3, share_absorbed=a0, change_per_count_percent=100 * (am - ap) / a0, change_of_the_light_crossing_once=0.0229 * (am - ap))
        D4.append(d)
        say("  %s ps, %s, %.0f K: mu %.0f meV, %.4f of the full absorption ; one count (%.4f units) changes it by %.2f %% ; that is %.1e of the light that crosses once" % (t, lev, T, d["mu_meV"], a0, step, d["change_per_count_percent"], d["change_of_the_light_crossing_once"]))
OUT["D4"] = D4

# ---------------------------------------------------------------------------------------------------------------- E
say("\nE. the strip as a line at 1 THz")
E_ = {}


def line(r, l_pH, c_fF):
    g = np.sqrt((r + 1j * P.W1 * l_pH * 1e-12) * 1j * P.W1 * c_fF * 1e-15)
    return dict(decay_um=1 / g.real, quarter_wave_um=math.pi / 2 / g.imag)


c_side, c_sp = P.F8["arm_source_fF"] / 0.686, (P.F8["arm_source_fF"] + P.F8["space_200nm_fF"]) / 0.886
for nm, r, l, c, pitch in (("the record's: 46 x 1 nm, 2.0e-8 ohm m, arms side by side", 2.0e-8 / (46e-9 * 1e-9) * 1e-6, 0.0, c_side, 0.686), ("the drawing's: 46 x 20 nm, 54 ohm per um, 0.4 pH per um, 200 nm of space (lane physics)", 54.0, 0.4, c_sp, 0.886), ("a head of 300 x 150 nm, 0.9 ohm per um, 0.25 pH per um (lane physics)", 0.889, 0.25, None, 0.886)):
    if c is None:
        hB = P.F8["strip_with_head"][1]
        c = (hB["source_fF_per_arm"] + 0.2 * (hB["extra_fF_per_um"] + P.F8["space_200nm_fF"] / 0.2)) / 0.886
    d = line(r, l, c)
    d.update(ohm_per_um=r, kohm_over_21_95_um=r * 21.95 / 1e3, arms=d["decay_um"] / pitch, cells=d["decay_um"] / pitch / 2)
    E_[nm] = d
    say("  %-90s %.0f ohm per um, %.2f kohm over 21.95 um ; the voltage falls by e over %.2f um = %.1f arms = %.1f cells ; quarter wave %.1f um" % (nm, r, d["kohm_over_21_95_um"], d["decay_um"], d["arms"], d["cells"], d["quarter_wave_um"]))
LN = P.J("physics", "p3_line8.json")
for r in LN["rows"]:
    if r["strip"].startswith("plain") and r["K"] in (4, 16):
        say("     lane physics' line, tap at the %-6s K %2d: error of a count %.3f steps rms" % (r["tap"], r["K"], r["rms_error_as_it_is_steps"]))
        E_["physics, tap at the %s, K %d" % (r["tap"], r["K"])] = r["rms_error_as_it_is_steps"]
# what light sees: the integral of the voltage along the strip
say("  a reader that sees the whole strip (light along it) sees the integral of the voltage.  Network of 2,816 pieces (row of 16 as drawn, open ends, one unit of current in the middle of one arm):")
npc = 2816
Lr = 28.152
dy = Lr / npc
z = (54.0 + 1j * P.W1 * 0.4e-12) * dy
y = 1j * P.W1 * c_sp * 1e-15 * dy
main = np.full(npc, y + 2 / z, complex)
main[0] = main[-1] = y + 1 / z
off = np.full(npc - 1, -1 / z, complex)
from scipy.linalg import solve_banded
ab = np.zeros((3, npc), complex)
ab[0, 1:], ab[1], ab[2, :-1] = off, main, off
wt_end, wt_int, wt_walk = [], [], []
pos = (np.arange(npc) + 0.5) * dy
for ng in (3.0,):
    for a in range(32):
        rhs = np.zeros(npc, complex)
        c0 = a * 0.886 + 0.343
        sel = np.abs(pos - c0) < 0.343
        rhs[sel] = 1.0 / sel.sum()
        V = solve_banded((1, 1), ab, rhs)
        wt_end.append(V[0]); wt_int.append(V.sum() * dy)
        wt_walk.append((V * np.exp(-1j * P.W1 * ng * pos * 1e-6 / P.C0)).sum() * dy)
wt_end, wt_int, wt_walk = map(np.array, (wt_end, wt_int, wt_walk))
rel = lambda w: (w.reshape(16, 2).mean(1))
ce, ci, cw = rel(wt_end), rel(wt_int), rel(wt_walk)
sp = float(np.abs(ci / ci.mean() - 1).max())
E_["light_along_the_strip"] = dict(weights_of_the_16_cells_spread=sp, end_reader_smallest_over_largest=float(np.abs(ce).min() / np.abs(ce).max()), walk_off_total_deg=float(np.degrees(np.angle(cw[-1] / cw[0]))) % 360, walk_off_per_cell_deg=360 * 1e12 * 3.0 * 1.772e-6 / P.C0,
                                   size_after_walk_off=[float(np.abs(cw).min() / np.abs(cw).mean()), float(np.abs(cw).max() / np.abs(cw).mean())])
say("     weight of the 16 cells in the integral: equal within %.1e ; at a reader at the row's end the farthest cell counts %.3f of the nearest" % (sp, E_["light_along_the_strip"]["end_reader_smallest_over_largest"]))
say("     so the strip's resistance does not hurt light that runs along the whole strip.  It has to run in step with the clock: with a group index of 3 (assumed) the wave turns by %.1f degrees from cell to cell ; the clock phase of every column has to follow; then the sizes of the weights lie between %.3f and %.3f" % (E_["light_along_the_strip"]["walk_off_per_cell_deg"], *E_["light_along_the_strip"]["size_after_walk_off"]))
OUT["E"] = E_
json.dump(OUT, open(os.path.join(P.HERE, "v2_photonic.json"), "w", encoding="utf-8"), indent=1)
say("\nwritten", time.strftime("%Y-%m-%d %H:%M:%S"))
