# -*- coding: utf-8 -*-
"""C3, second sitting: predictions for the sets of lanes A and B, made from this lane's own noisy rows (nr_M, nr_C, nr_Q; mir3.py, noisy2.py), before any count of A or B is known to this lane (lane C).
usage: predict.py <out.json>

How:  wave, thresholds and margins from the noise-free pair;  noise of one arm in bit b along the axis of the unequal bits from the noisy rows with the clock on (mean square over all slots and pairs);
      expected number of wrong outputs in 64 pairs = 64 x sum over the 16 slots of the chance that Gaussian noise carries the noise-free projection of that slot over the threshold
          SUM: 1 if |v| > c;   CARRY, OR: 1 if v > c;   variance of a port = s_a^2 + s_b^2 of the two arms' bits;  noise scale n multiplies s by n (assumed linear; checked where rows with scale 2 exist)
      F = margin / spread, as Appendix C (spread over all slots);  read end = largest smaller F of SUM and CARRY;  clock by rule 9 with the plan's part B: outputs right without noise, no row failed, speed of the
      noise-free pair at most 0.36, then the largest smaller F of SUM and CARRY."""
import json, math, os, sys, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rules
from par import READS

H = os.path.dirname(os.path.abspath(__file__))
Q = lambda d: 0.5 * math.erfc(d / math.sqrt(2))
AB = rules.AB


def expected(ax, ZA, ZB, s, scale):
    """expected wrong SUM, CARRY, OR in 64 pairs; s = noise of one arm (bit 0, bit 1) along the axis"""
    out = {}
    for k, one, Z in (("SUM", rules.SUM, ZA - ZB), ("CARRY", rules.CAR, ZA + ZB), ("OR", rules.ORR, ZA + ZB)):
        x = ax[k]
        v = (Z * np.exp(-1j * x["axis"])).real
        p = 0.0
        for i in range(16):
            sg = scale * math.hypot(s[AB[i, 0]], s[AB[i, 1]])
            if k == "SUM":
                above = Q((x["c"] - v[i]) / sg) + Q((x["c"] + v[i]) / sg)
            else:
                above = Q((x["c"] - v[i]) / sg)
            p += (1 - above) if one[i] else above
        out[k] = 64 * p
    return out


sets = []
for stem in ("nr_M", "nr_C", "nr_Q"):
    f = os.path.join(H, stem + ".json")
    if not os.path.exists(f):
        continue
    R, P = json.load(open(f)), np.load(os.path.join(H, stem + ".npz"))
    names = []
    for r in R["results"]:
        if r["set"] not in names:
            names.append(r["set"])
    for n in names:
        rr = [r for r in R["results"] if r["set"] == n]
        Z = P[n + "_Z"].astype(complex)
        per = Z.shape[0] // len(rr)
        cl = []
        for c, r in enumerate(rr):
            z = Z[c * per:(c + 1) * per]
            NP = r["pairs"]
            sc = sorted(float(k) for k in r["read_ends"][0]["noise"])
            best = None
            for j in range(5):
                e = r["read_ends"][j]
                q = e["noise"]["1"]
                m = min(e["margin"].values())
                F = min(q["SUM"]["F"], q["CARRY"]["F"]) if m > 0 else -1.0
                if best is None or F > best[0]:
                    best = (F, j)
            j = best[1]
            e, q = r["read_ends"][j], r["read_ends"][j]["noise"]["1"]
            ax = rules.axes(z[0, 1:, j], z[1, 1:, j])
            s = [q["one_arm"]["bit%d" % b]["along"] for b in (0, 1)]
            right = min(e["margin"].values()) > 0
            sp = r["speeds_1"]
            rec = dict(clock=r["clock"], read_end=READS[j], size0=e["size0"], size1=e["size1"], angle_deg=e["angle_deg"], wave_unequal=e["wave_unequal"], margin=e["margin"], F={k: q[k]["F"] for k in ("SUM", "CARRY", "OR")},
                       noise_one_arm_along_the_axis=s, speed_noise_free=r["speed_quiet"], speed_with_noise_largest=sp["largest"], speed_with_noise_40fs=sp["largest_40fs"], rows_failed=sp["rows_failed"], wrong_counted_in_own_rows={k: q[k]["wrong"] for k in ("SUM", "CARRY", "OR")},
                       own_slots=16 * NP, outputs_right_without_noise=right, admissible=bool(right and sp["rows_failed"] == 0 and r["speed_quiet"] <= 0.36),
                       expected_wrong_in_1024={"noise %g" % k: expected(ax, z[0, 1:, j], z[1, 1:, j], s, k) for k in (0.5, 1.0, 2.0)})
            for k in sc:
                if k != 1.0:
                    qq = e["noise"]["%g" % k]
                    rec["own_rows_noise_%g" % k] = dict(wrong={x: qq[x]["wrong"] for x in ("SUM", "CARRY", "OR")}, F={x: qq[x]["F"] for x in ("SUM", "CARRY", "OR")}, one_arm=[qq["one_arm"]["bit%d" % b]["along"] for b in (0, 1)], speeds=r["speeds_%g" % k])
            cl.append(rec)
        ok = [c for c in cl if c["admissible"]]
        ch = max(ok or cl, key=lambda c: min(c["F"]["SUM"], c["F"]["CARRY"]))
        old = [c for c in cl if c["outputs_right_without_noise"] and c["rows_failed"] == 0 and c["speed_with_noise_largest"] <= 0.386]
        old40 = [c for c in cl if c["outputs_right_without_noise"] and c["rows_failed"] == 0 and c["speed_with_noise_40fs"] <= 0.386]
        pick = lambda L: max(L, key=lambda c: min(c["F"]["SUM"], c["F"]["CARRY"]))["clock"] if L else None
        w1, w2 = ch["expected_wrong_in_1024"]["noise 1"], ch["expected_wrong_in_1024"]["noise 2"]
        sets.append(dict(name=n, expected_choice=ch["clock"], note="" if ok else "none admissible, best one anyway", choice_with_largest_noisy_speed_0p386=pick(old), choice_with_40fs_speed_0p386=pick(old40), clocks=cl,
                         expected_works="yes" if sum(w1.values()) < 0.2 else "no" if sum(w1.values()) > 3 else "open", cells=rr[0]["cells"]))
        print("%-6s chosen %.3f%s (by the largest noisy speed: %s, by the 40-fs speed: %s): D %.4f F %.1f %.1f %.1f read %.3f speed %.3f | wrong expected in 1,024 slots, noise 1: SUM %.2g CARRY %.2g OR %.2g; noise 2: %.2g %.2g %.2g; noise 0.5: %.1g" % (
            n, ch["clock"], "" if ok else " (none admissible)", pick(old), pick(old40), ch["wave_unequal"], ch["F"]["SUM"], ch["F"]["CARRY"], ch["F"]["OR"], ch["read_end"], ch["speed_noise_free"], w1["SUM"], w1["CARRY"], w1["OR"], w2["SUM"], w2["CARRY"], w2["OR"],
            sum(ch["expected_wrong_in_1024"]["noise 0.5"].values())))
        for c in cl:
            print("      A %.3f read %.3f sizes %.3f %.3f angle %.1f D %.4f margins %.4f %.4f %.4f F %.2f %.2f %.2f speed %.4f noisy %.3f 40fs %.3f failed %d ok %s | expected wrong noise 1: %.2g %.2g %.2g, noise 2: %.3g %.3g %.3g | one arm %.5f %.5f" % (
                c["clock"], c["read_end"], c["size0"], c["size1"], c["angle_deg"], c["wave_unequal"], *c["margin"].values(), *c["F"].values(), c["speed_noise_free"], c["speed_with_noise_largest"], c["speed_with_noise_40fs"], c["rows_failed"], c["admissible"],
                *c["expected_wrong_in_1024"]["noise 1"].values(), *c["expected_wrong_in_1024"]["noise 2"].values(), *c["noise_one_arm_along_the_axis"]))
json.dump(dict(note="Predictions of lane C for the sets with noise of lanes A and B. One program (mir3.py), thermal noise of the plan's section 4 with the read and the rules of its added parts A and B. No count of A or B was known to this lane.",
               made=time.strftime("%Y-%m-%d %H:%M:%S"), method=__doc__, W_um=0.686, sets=sets), open(sys.argv[1], "w", encoding="utf-8"), indent=1)
