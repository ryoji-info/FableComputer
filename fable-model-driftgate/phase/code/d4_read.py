# D4 read. usage:
#   d4_read.py fix  d4_<noisefree>.json design_index read_index_S read_index_C  -> runs\d4_rule_<tag>.json (axes, thresholds)
#   d4_read.py apply d4_rule_<tag>.json d4_<noisy>.json                       -> counts
# Rule (written into NOTES.md before any noisy run):
#  SUM (interferometer cell S): v_S = Re(Z_S exp(-i th_S)); SUM = 1 if |v_S| > c_S.
#    th_S = angle of the mean of Z_S over the noise-free (1,0) slots; c_S = midpoint between the largest |v_S| of the
#    noise-free (0,0)/(1,1) slots and the smallest |v_S| of the noise-free (1,0)/(0,1) slots.
#  CARRY (chain cell Cb): v_C = Re(Z_Cb exp(-i th_C)); CARRY = 1 if v_C > c_C. th_C (1-degree scan) maximises the
#    noise-free gap between the (1,1) slots and the rest; c_C = midpoint of that gap.
#  SUM from the chain (second reading, reported apart): v_X = Re(Z_Cb exp(-i th_X)); SUM = 1 if v_X > c_X, chosen the
#    same way for the (1,0)/(0,1) slots against the rest.
#  Every slot counts (also slot 0). A slot is wrong if the decision differs from the truth.
import sys, os, json, math
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); RUNS = os.path.join(HERE, "..", "runs")


def Z(c, cell, k, ri):
    z = c["cells"][cell]["slots"][k]["Z"][ri]
    return complex(*z)


def best_axis(zs, pos):
    zs = np.array(zs); pos = np.array(pos, bool)
    best = None
    for a in np.arange(0, 360, 0.5):
        v = (zs * np.exp(-1j * math.radians(a))).real
        gap = v[pos].min() - v[~pos].max()
        if best is None or gap > best[0]:
            best = (gap, a, 0.5 * (v[pos].min() + v[~pos].max()))
    return best


if sys.argv[1] == "fix":
    D = json.load(open(sys.argv[2])); di = int(sys.argv[3]); rS = int(sys.argv[4]); rC = int(sys.argv[5])
    c = D["circuits"][di]; bits = [tuple(b) for b in D["bits"]]; NS = len(bits)
    zS = [Z(c, "S", k, rS) for k in range(NS)]; zC = [Z(c, "Cb", k, rC) for k in range(NS)]
    xor = [a ^ b for a, b in bits]; andb = [a & b for a, b in bits]
    th = math.degrees(np.angle(np.mean([zS[k] for k in range(NS) if bits[k] == (1, 0)])))
    v = [(z * np.exp(-1j * math.radians(th))).real for z in zS]
    lo1 = min(abs(v[k]) for k in range(NS) if xor[k]); hi0 = max(abs(v[k]) for k in range(NS) if not xor[k])
    gC, aC, cC = best_axis(zC, andb); gX, aX, cX = best_axis(zC, xor)
    rule = dict(src=sys.argv[2], design=di, read_S=rS, read_C=rC, read_end_S=D["read_ends"][rS], read_end_C=D["read_ends"][rC],
                th_S=th, c_S=0.5 * (lo1 + hi0), S_one_min=lo1, S_zero_max=hi0,
                th_C=aC, c_C=cC, C_gap=gC, th_X=aX, c_X=cX, X_gap=gX,
                level_S_one=float(np.mean([abs(v[k]) for k in range(NS) if xor[k]])),
                level_C=float(np.mean([abs(z) for z in zC])))
    tag = os.path.basename(sys.argv[2]).replace(".json", "")
    json.dump(rule, open(os.path.join(RUNS, "d4_rule_%s_d%d.json" % (tag, di)), "w"), indent=1)
    print(json.dumps(rule, indent=1))
else:
    R = json.load(open(sys.argv[2])); D = json.load(open(sys.argv[3])); bits = [tuple(b) for b in D["bits"]]; NS = len(bits)
    res = {}
    for c in D["circuits"]:
        key = "noise %.5f A_clk %.4f" % (c["noise"], c["A_clk"])
        r = res.setdefault(key, dict(slots=0, wrong_SUM=0, wrong_CARRY=0, wrong_SUMchain=0, low_right_S=1e9, low_right_C=1e9,
                                     low_right_X=1e9, umax=0.0))
        for k in range(NS):
            a, b = bits[k]; xr, an = a ^ b, a & b
            vS = (Z(c, "S", k, R["read_S"]) * np.exp(-1j * math.radians(R["th_S"]))).real
            vC = (Z(c, "Cb", k, R["read_C"]) * np.exp(-1j * math.radians(R["th_C"]))).real
            vX = (Z(c, "Cb", k, R["read_C"]) * np.exp(-1j * math.radians(R["th_X"]))).real
            dS = int(abs(vS) > R["c_S"]); dC = int(vC > R["c_C"]); dX = int(vX > R["c_X"])
            r["slots"] += 1; r["wrong_SUM"] += dS != xr; r["wrong_CARRY"] += dC != an; r["wrong_SUMchain"] += dX != xr
            # lowest right level: distance from the threshold of a right decision, in units of the threshold's distance in the
            # noise-free run (1 = as noise-free, 0 = at the threshold)
            if dS == xr:
                r["low_right_S"] = min(r["low_right_S"], abs(abs(vS) - R["c_S"]) / abs(R["S_one_min"] - R["c_S"]))
            if dC == an:
                r["low_right_C"] = min(r["low_right_C"], abs(vC - R["c_C"]) / (0.5 * R["C_gap"]))
            if dX == xr:
                r["low_right_X"] = min(r["low_right_X"], abs(vX - R["c_X"]) / (0.5 * R["X_gap"]))
        r["umax"] = max(r["umax"], max(c["cells"][nm]["umax"] for nm in c["cells"]))
    print(json.dumps(res, indent=1))
    json.dump(res, open(sys.argv[3].replace(".json", "_counts.json"), "w"), indent=1)
