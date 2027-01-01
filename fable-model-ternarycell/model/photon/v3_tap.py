# -*- coding: utf-8 -*-
"""v3_tap.py (lane photon, Part VIII): V3, light as the reader of the unit as it now stands: a tap of 4 cells, sign input with parity (valid counts two steps apart), less than one wrong
read per token (F 6.71, normal estimate), hot arms, lane design's middle budget of fixed errors; beside the electronic reader (lane arch, second sitting) and Part IV's pumped pair (lane pump).
Label: design arithmetic (one program) on published devices, a field calculation and one kinetic program; the pumped pair: design arithmetic on in-model numbers, one program (lane pump).

Light: photlib.py.  Time: a slot gives a read three periods of the wave (3 ps, lane design); a clock that stays on for the whole read lets the light work all the time but 5 ps (as arch2).
At the published power (8 dBm in each slot) a read then lasts E / (12.6 mW) + 5 ps.  The arms' clock runs all that time and is paid for at the 1-THz source (0.2 % of the supply).
From the wall: laser 18 % (10 to 35 %), coupler 2.5 dB, converter in front of the slots 1.7 dB.  Converter behind the detectors: as arch2 (published energy per step at the rate of the read).
NOT in it: the way of the light to 6.4 billion taps, the detectors' bias (below 3 % of the light's price at 1 V), a light source in step with the clock, the slot itself as a field problem.
written: v3_tap.json ; usage: PY_VENV -B -X utf8 v3_tap.py > v3_tap.out"""
import hashlib
import json
import math
import os
import time
from statistics import NormalDist

import photlib as P

say = lambda *a: print(*a)
nd = NormalDist()
PS = P.PS
A2F, PUF = os.path.join(P.MOD, "arch2", "result_arch2.json"), os.path.join(P.MOD, "pump", "u4_table3.json")
A2, PU = json.load(open(A2F, encoding="utf-8")), json.load(open(PUF, encoding="utf-8"))
sha = lambda f: hashlib.sha256(open(f, "rb").read()).hexdigest()
MW = {(r["version"], r["friction_ps"], r["trimmed"]): r for r in A2["M3_versions"]["rows"]}
READS4 = MW[("D4", "0.85", True)]["reads_per_token"]
PROD = 25598361600
CLK = {t: A2["inputs"]["clock_of_a_cell_per_burst"]["value"][t] for t in PS}  # J per cell and burst at the gates
P_ARM = {t: CLK[t] / 2 / 10.4e-12 for t in PS}                                # W per arm while the clock is on
ETA = 0.002
OUT = dict(what="V3: three readers for a tap of 4 cells", made_by="lane photon, v3_tap.py", label="design arithmetic (one program)", time=time.strftime("%Y-%m-%d %H:%M:%S"), inputs_sha256={"arch2\\result_arch2.json": sha(A2F), "pump\\u4_table3.json": sha(PUF)}, pump_table_written=PU["written"])
say(OUT["what"], OUT["time"], "; pump table written", PU["written"])

FOM = [(1, 117e-15), (4, 58e-15), (40, 16.7e-15), (1000, 2.5e-15)]


def conv(K, N):
    return [f for n, f in FOM if N >= n][-1] * 2 ** (math.log2(6.11 * 2 * K / math.sqrt(12)) + 1)


def F_token(K):
    return -nd.inv_cdf(K / (PROD * 8) / 2)


def allowed(t, K, N, trim, F=None):
    """shot noise allowed (counts), N = read time in slots for the arms' noise (three periods in every slot)"""
    F = F or F_token(K)
    fx = P.FIX16["trimmed" if trim else "no trim"][t] * math.sqrt(K / 16)
    q = 1 / F ** 2 - fx ** 2 - (P.CELL3[t] ** 2) * K / N
    return math.sqrt(q) if q > 0 else None


KN = {"flashes on the crest (k 1)": 1.0, "steady light and a detector that follows 1 THz (k root 2)": math.sqrt(2), "two lasers 1 THz apart and a slow detector (k 2)": 2.0}


def light_read(t, K, dev, k, trim=True, q=1.0, eta=1.0, laser=0.18, power=None):
    """a read at the published power per slot; solved for the time, because the arms' noise falls with it"""
    P2 = 2 * (power or dev["P"])
    T = 14.49e-12
    for _ in range(80):
        s = allowed(t, K, max(1.0, T / P.SLOT), trim)
        if s is None:
            T *= 2
            continue
        n, e = P.light_for(t, K, dev, s, k, q, eta)
        T = 0.5 * T + 0.5 * (e / P2 + 5e-12)
    N = T / P.SLOT
    arms = 2 * K * P_ARM[t] * T
    cv = conv(K, max(1.0, N))
    reads = PROD * 8 / K
    w = P.wall(laser)
    r = dict(K=K, friction_ps=t, modulator=dev["name"], k=k, trimmed=trim, shot_noise_allowed=s, photons_counted=n, light_into_the_slots_pJ=e * 1e12, read_time_ps=T * 1e12, slots=N, arms_1_THz_pJ=arms * 1e12, converter_pJ=cv * 1e12,
             at_the_devices_pJ=(e + arms + cv) * 1e12, light_from_the_wall_pJ=e / w * 1e12, from_the_supply_pJ=(e / w + arms / ETA + cv) * 1e12, reads_per_token=reads)
    r["J_per_token"] = dict(light_into_the_slots=e * reads, light_from_the_wall=e / w * reads, arms_from_the_supply=arms / ETA * reads, converters=cv * reads, all_devices=(e + arms + cv) * reads, all_from_the_supply=(e / w + arms / ETA + cv) * reads)
    return r


# ------------------------------------------------------------------ one slot: what the published light gives, and what one slot would need
say("\n1. a tap of 4 cells (6.89 um) in ONE slot, light only while the read lasts")
L4, C4 = P.geometry(4)
ONE = {}
for dev in (P.HENI, P.CLASS40):
    for t in PS:
        v, sh = P.volts(t, 4, dev)
        ph = P.phase(t, 4, dev)
        for nm, T in (("three periods (3 ps)", 3e-12), ("clock stays on, 9.5 ps", P.SLOT - 5e-12)):
            s, n = P.shot(t, 4, dev, 2 * dev["P"] * T, 2.0)
            al = allowed(t, 4, 1.0, True)
            nn, e = P.light_for(t, 4, dev, al, 2.0)
            key = "%s | %s ps | %s" % (dev["name"].split(" (")[0], t, nm)
            ONE[key] = dict(mV_per_count_loaded=v * 1e3, share=sh, phase_mrad=ph * 1e3, loss_dB=-10 * math.log10(P.transmission(4, dev)), shot_counts_at_the_published_light=s, F_at_the_published_light=1 / math.sqrt(s * s + 4 * P.CELL3[t] ** 2 + (P.FIX16["trimmed"][t] / 2) ** 2),
                            shot_noise_allowed=al, times_the_published_light=(s / al) ** 2, light_needed_pJ=e * 1e12, dBm_per_slot_needed=10 * math.log10(e / T / 2 * 1e3), VpiL_needed=dev["VpiL"] / (s / al))
            r = ONE[key]
            say("  %-8s %s ps, %-24s: %.2f mV per count, %.2f mrad, loss %.1f dB ; at 8 dBm shot noise %.1f counts (F %.2f) ; allowed %.3f ; so %.0f times the light (%.0f pJ, %.0f dBm per slot), or %.1f V um" % (dev["name"].split(" (")[0], t, nm, v * 1e3, ph * 1e3, r["loss_dB"], s, r["F_at_the_published_light"], al, r["times_the_published_light"], e * 1e12, r["dBm_per_slot_needed"], r["VpiL_needed"]))
OUT["one_slot"] = ONE

# ------------------------------------------------------------------ long reads at the published power
say("\n2. a tap of 4 cells, read at the published power for as long as it takes (k 2: two lasers 1 THz apart, both outputs, perfect detectors)")
LG = []
for dev in (P.HENI, P.CLASS40, P.PROJ):
    for t in PS:
        for trim in (True, False):
            for kn, k in KN.items():
                r = light_read(t, 4, dev, k, trim)
                r["how"] = kn
                LG.append(r)
                if trim:
                    j = r["J_per_token"]
                    say("  %-10s %s ps %-58s: %.2g photons, %.3g pJ into the slots, %.0f slots (%.2f ns) ; J per token: light %.3g (wall %.3g), arms from the supply %.3g, converters %.3f ; all from the supply %.3g" % (dev["name"].split(" (")[0], t, kn, r["photons_counted"], r["light_into_the_slots_pJ"], r["slots"], r["read_time_ps"] / 1e3, j["light_into_the_slots"], j["light_from_the_wall"], j["arms_from_the_supply"], j["converters"], j["all_from_the_supply"]))
OUT["long_reads"] = LG

# ------------------------------------------------------------------ cells per tap that suit light best
say("\n3. how many cells one modulator should read (light alone, k 2, trimmed, F for less than one wrong read per token, arms' noise of 10 slots): J per token into the slots")
SC = []
for dev in (P.HENI, P.CLASS40):
    for t in PS:
        row = {}
        for K in (1, 2, 3, 4, 5, 6, 8, 12, 16):
            s = allowed(t, K, 10, True)
            n, e = P.light_for(t, K, dev, s, 2.0)
            row[K] = e * PROD * 8 / K
        b = min(row, key=row.get)
        SC.append(dict(modulator=dev["name"], friction_ps=t, J_per_token_into_the_slots=row, best_K=b))
        say("  %-8s %s ps: %s ; best %d" % (dev["name"].split(" (")[0], t, ", ".join("%d: %.2f" % x for x in row.items()), b))
OUT["cells_per_modulator"] = SC

# ------------------------------------------------------------------ the three readers
say("\n4. three readers for the same tap and the same share of wrong reads (less than one per token), trimmed")
T3 = {}
for t in PS:
    m = MW[("D4", t, True)]["targets"]["less than one wrong read per token"]
    p = {k: x / READS4 for k, x in m["J_per_token_by_part"].items()}
    e = dict(slots=m["slots"], F=m["F"], devices_pJ={k: x * 1e12 for k, x in p.items() if k != "adders"}, reader_at_the_devices_pJ=(p["oscillator"] + p["amplifiers"] + p["converter"]) * 1e12, with_the_arms_at_the_devices_pJ=(p["arms"] + p["oscillator"] + p["amplifiers"] + p["converter"]) * 1e12,
             reader_from_the_supply_pJ=(p["oscillator"] / ETA + p["amplifiers"] + p["converter"]) * 1e12, arms_from_the_supply_pJ=p["arms"] / ETA * 1e12)
    e["all_from_the_supply_pJ"] = e["reader_from_the_supply_pJ"] + e["arms_from_the_supply_pJ"]
    e["J_per_token_from_the_supply"] = e["all_from_the_supply_pJ"] * 1e-12 * READS4
    v = [x for x in PU["versions"] if x["version"] == "held, taps of 4, trimmed"][0][t]
    reads = READS4
    pr, la, pu = v["J"]["reader_pairs"] / reads, v["J"]["latches"] / reads, v["pump_J_at_2THz"]["readers"] / reads
    ar = 2 * 4 * P_ARM[t] * 10.4e-12 * v["slots_per_read"]
    pp = dict(slots=v["slots_per_read"], F=v["F_of_a_decision"], pairs_pJ=pr * 1e12, latches_pJ=la * 1e12, pump_at_2_15_THz_pJ=pu * 1e12, reader_at_the_devices_pJ=(pr + la + pu) * 1e12, arms_from_the_supply_pJ=ar / ETA * 1e12, with_the_arms_at_the_devices_pJ=(pr + la + pu + ar) * 1e12)
    for nm, eta in (("pump without loss", 1.0), ("pump source of 0.2 %, as the best near 1 THz (none exists at 2.15 THz)", 0.002), ("published kind of pump source, 0.8e-6", 0.8e-6)):
        x = (pr + la + pu / eta) * 1e12
        pp[nm] = dict(reader_from_the_supply_pJ=x, all_from_the_supply_pJ=x + pp["arms_from_the_supply_pJ"], J_per_token=(x + pp["arms_from_the_supply_pJ"]) * 1e-12 * reads)
    li = {}
    for dev in (P.HENI, P.CLASS40, P.PROJ):
        for kn, k in KN.items():
            r = light_read(t, 4, dev, k, True)
            lo_, hi_ = light_read(t, 4, dev, k, True, laser=0.35), light_read(t, 4, dev, k, True, laser=0.10)
            li["%s | %s" % (dev["name"].split(" (")[0], kn)] = dict(slots=r["slots"], photons=r["photons_counted"], light_into_the_slots_pJ=r["light_into_the_slots_pJ"], reader_at_the_devices_pJ=r["light_into_the_slots_pJ"] + r["converter_pJ"], with_the_arms_at_the_devices_pJ=r["at_the_devices_pJ"], reader_from_the_supply_pJ=r["light_from_the_wall_pJ"] + r["converter_pJ"],
                                                                      arms_from_the_supply_pJ=r["arms_1_THz_pJ"] / ETA, all_from_the_supply_pJ=r["from_the_supply_pJ"], J_per_token_from_the_supply=r["J_per_token"]["all_from_the_supply"], J_per_token_laser_35_and_10=[lo_["J_per_token"]["all_from_the_supply"], hi_["J_per_token"]["all_from_the_supply"]], converter_pJ=r["converter_pJ"])
    T3[t] = dict(electronic=e, pumped_pair=pp, light=li)
    say("  %s ps" % t)
    say("     electronic  : %d slots, F %.2f ; at the devices %.2f pJ (oscillators %.3f at 1 THz, amplifiers %.3f, converter %.2f) ; from the supply %.0f pJ, with the arms' clock %.0f pJ ; %.2f J per token" % (e["slots"], e["F"], e["reader_at_the_devices_pJ"], e["devices_pJ"]["oscillator"], e["devices_pJ"]["amplifiers"], e["devices_pJ"]["converter"], e["reader_from_the_supply_pJ"], e["all_from_the_supply_pJ"], e["J_per_token_from_the_supply"]))
    say("     pumped pair : %d slots, F %.2f ; at the devices %.2f pJ (pairs %.3f, latches %.3f, pump %.4f at 2.15 THz) ; from the supply: %s" % (pp["slots"], pp["F"], pp["reader_at_the_devices_pJ"], pp["pairs_pJ"], pp["latches_pJ"], pp["pump_at_2_15_THz_pJ"], " ; ".join("%s: %.3g pJ, with the arms' clock %.3g pJ, %.3g J per token" % (nm, pp[nm]["reader_from_the_supply_pJ"], pp[nm]["all_from_the_supply_pJ"], pp[nm]["J_per_token"]) for nm in pp if isinstance(pp[nm], dict))))
    for kn, r in li.items():
        say("     light %-70s: %.0f slots ; at the devices %.3g pJ (light %.3g) ; from the supply %.3g pJ, with the arms' clock %.3g pJ ; %.3g J per token (%.3g to %.3g with lasers of 35 to 10 %%)" % (kn, r["slots"], r["reader_at_the_devices_pJ"], r["light_into_the_slots_pJ"], r["reader_from_the_supply_pJ"], r["all_from_the_supply_pJ"], r["J_per_token_from_the_supply"], *r["J_per_token_laser_35_and_10"]))
OUT["three_readers"] = T3

# ------------------------------------------------------------------ what light would have to reach
say("\n5. what light would have to reach (k 2, both outputs, trimmed): the voltage-length product at which the read costs as much from the supply as the electronic one, and as the card's 1.95 J")
WANT = {}
for t in PS:
    el = T3[t]["electronic"]["J_per_token_from_the_supply"]
    for kn, k in (("k 2", 2.0), ("k 1", 1.0)):
        for nm, target in (("electronic reader", el), ("graphics card, 1.95 J less memory and host", 1.95 - 0.084)):
            a, b = 1.0, 400.0
            for _ in range(60):
                c = math.sqrt(a * b)
                dev = dict(P.CLASS40, VpiL=c)
                a, b = (c, b) if light_read(t, 4, dev, k, True)["J_per_token"]["all_from_the_supply"] < target else (a, c)
            r = light_read(t, 4, dict(P.CLASS40, VpiL=a), k, True)
            WANT["%s ps, %s, %s" % (t, kn, nm)] = dict(VpiL_V_um=a, slots=r["slots"], J=r["J_per_token"]["all_from_the_supply"])
            say("  %s ps, %s, %-44s: %.1f V um (%.0f slots per read)" % (t, kn, nm, a, r["slots"]))
OUT["wanted"] = WANT

# heat and stray light
say("\n6. light beside the arms' own power")
hs = {}
for t in PS:
    r = light_read(t, 4, P.HENI, 2.0, True)
    clk = 2 * 4 * P_ARM[t]
    hs[t] = dict(light_mW_per_tap=2 * P.HENI["P"] * 1e3, clock_uW_per_tap=clk * 1e6, ratio=2 * P.HENI["P"] / clk, share_of_the_light_that_equals_the_clock=clk / (2 * P.HENI["P"]))
    say("  %s ps: 12.6 mW of light in the two slots of a tap against %.0f uW of clock in its arms: %.0f times ; if %.1f %% of the light reached the sheet it would heat the electrons as much as the clock does (inferred)" % (t, clk * 1e6, hs[t]["ratio"], 100 * hs[t]["share_of_the_light_that_equals_the_clock"]))
OUT["light_beside_the_clock"] = hs
json.dump(OUT, open(os.path.join(P.HERE, "v3_tap.json"), "w", encoding="utf-8"), indent=1)
say("\nwritten", time.strftime("%Y-%m-%d %H:%M:%S"))
