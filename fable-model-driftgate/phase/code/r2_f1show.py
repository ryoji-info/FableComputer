# F1 tables: linear prediction against the tuning rows; the linear map (figure of merit per unit clock).
import os, json, math, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
R2D = os.path.join(HERE, "..", "r2")
VPS = 272.518    # mV per unit sigma (5 nm, parallel plates)
g = {r["point"]: r for r in json.load(open(os.path.join(R2D, "grid.json")))}
f1 = json.load(open(os.path.join(R2D, "runs", "f1_grid.json")))
bu = json.load(open(os.path.join(R2D, "runs", "f1_burst.json"))) if os.path.exists(os.path.join(R2D, "runs", "f1_burst.json")) else {}
L = ["## F1 (a) linear prediction against the tuning rows\n",
     "| point | F_pred | F_S | F_C | margin pred |T1-T0|A/2 | m_S | m_C | spread pred sqrt(N0^2+N1^2) | spread_S | spread_C | dphase lin (deg) |",
     "|---|---|---|---|---|---|---|---|---|---|---|"]
for p in f1["points"]:
    r = g[p["point"]]
    T0 = complex(*p["states"]["s0"]["Ttg"]); T1 = complex(*p["states"]["s1"]["Ttg"])
    mp = abs(T1 - T0) * p["A_clk"] / 2; sp = math.sqrt(p["N0"] ** 2 + p["N1"] ** 2)
    L.append("| %s | %.2f | %.2f | %.2f | %.4f | %.4f | %.4f | %.4f | %.4f | %.4f | %.1f |" % (
        p["point"], p["F_pred"], r["F_S"], r["F_C"], mp, r["m_S"], r["m_C"], sp, r["spread_S"], r["spread_C"], p["dphase_deg"]))
if bu:
    L += ["\n## F1 (b) where the levels differ: steady linear level, linear burst at t_r, time-domain noise-free level\n",
          "| point | state | decay rate | steady lin |T|A | lin burst at t_r | burst factor | TD mean | compression TD/lin burst | memory range / mean |",
          "|---|---|---|---|---|---|---|---|---|---|"]
    for n in sorted(bu):
        for lab in ("s0", "s1"):
            s = bu[n]["states"][lab]
            L.append("| %s | %s (%+.2f) | %.4f | %.4f | %.4f | %.3f | %.4f | %.3f | %.3f |" % (
                n, lab, s["s"], s["sigma"], s["steady"], s["burst_at_tr"], s["burst_factor"], s["td_mean"], s["compression"], s["memory_range"]))
# map
mp = [x for x in os.listdir(os.path.join(R2D, "runs")) if x.startswith("f1_map") and x.endswith(".json")]
if mp:
    d = json.load(open(os.path.join(R2D, "runs", mp[0])))
    st = d["states"]
    L += ["\n## F1 (c) linear map: figure of merit per unit clock, |T(s1)-T(s0)| / (2 sqrt(N0^2+N1^2)), thermal noise 0.00384\n",
          "Pairs s0 < s1 on the source-side gate (drain gate 0); usable = slowest wave >= v_F and decay rate < 0 in both states.",
          "Map: f = 0.4 ... 0.8, s = -0.30 ... +0.50 in steps of 0.05 (r2\\runs\\f1_map_*.json); a best pair on the edge s = +0.50 or",
          "-0.30 means the optimum may lie outside the map.",
          "Speed = decay rate of the slower state (per time unit). Swing in mV: 5-nm gate, parallel plates.\n",
          "| f | best pair (s0, s1) | FoM per unit clock | swing mV | dphase deg | |T0|, |T1| | slower decay rate | best with swing <= 0.2: pair, FoM, rate | best with swing <= 0.4: pair, FoM, rate |",
          "|---|---|---|---|---|---|---|---|---|"]
    allpairs = []
    for f in d["fs"]:
        S = [x for x in st if abs(x["f"] - f) < 1e-9]
        S.sort(key=lambda x: x["s1"])
        pairs = []
        for i in range(len(S)):
            for j in range(i + 1, len(S)):
                a, b = S[i], S[j]
                if a["slowest_vF"] < 1.0 or b["slowest_vF"] < 1.0 or a["sigma"] >= 0 or b["sigma"] >= 0:
                    continue       # outside the Landau ceiling, or past the cell's own threshold
                T0 = complex(*a["Ttg"]); T1 = complex(*b["Ttg"])
                N0 = a["N_per_A"] * 0.00384; N1 = b["N_per_A"] * 0.00384
                fom = abs(T1 - T0) / (2 * math.sqrt(N0 ** 2 + N1 ** 2))
                pairs.append(dict(f=f, s0=a["s1"], s1=b["s1"], fom=fom, sw=b["s1"] - a["s1"], dph=math.degrees(np.angle(T1 / T0)),
                                  G0=abs(T0), G1=abs(T1), rate=max(a["sigma"], b["sigma"])))
        allpairs += pairs
        best = max(pairs, key=lambda x: x["fom"])
        def bw(lim):
            q = [x for x in pairs if x["sw"] <= lim + 1e-9]
            if not q:
                return "-"
            b_ = max(q, key=lambda x: x["fom"])
            return "(%+.2f, %+.2f), %.0f, %.4f" % (b_["s0"], b_["s1"], b_["fom"], b_["rate"])
        L.append("| %.1f | (%+.2f, %+.2f) | %.0f | %.0f | %.1f | %.2f, %.2f | %.4f | %s | %s |" % (
            f, best["s0"], best["s1"], best["fom"], best["sw"] * VPS, best["dph"], best["G0"], best["G1"], best["rate"], bw(0.2), bw(0.4)))
    # at a fixed largest output (the drain wave of the stronger state), which sets the compression and the fluid speed
    L += ["\nAt a fixed largest output: FoM per unit drain amplitude of the stronger state, FoM / max(|T0|, |T1|) (the clock that",
          "gives a drain amplitude Y then gives F = this x Y)\n",
          "| f | best pair | FoM per unit output | swing mV | slower decay rate | FoM per unit clock |", "|---|---|---|---|---|---|"]
    for f in d["fs"]:
        q = [x for x in allpairs if abs(x["f"] - f) < 1e-9]
        b = max(q, key=lambda x: x["fom"] / max(x["G0"], x["G1"]))
        L.append("| %.1f | (%+.2f, %+.2f) | %.2f | %.0f | %.4f | %.0f |" % (f, b["s0"], b["s1"], b["fom"] / max(b["G0"], b["G1"]),
                 b["sw"] * VPS, b["rate"], b["fom"]))
    # trade: at each swing, best fom over all f
    L += ["\nTrade (all biases): the best FoM per unit clock for each swing, with its bias and speed\n",
          "| swing (sigma) | mV | best FoM per unit clock | f | pair | slower decay rate | fastest pair within 90 % of that FoM: f, pair, rate |", "|---|---|---|---|---|---|---|"]
    for sw in (0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.8):
        q = [x for x in allpairs if abs(x["sw"] - sw) < 1e-6]
        if not q:
            continue
        b = max(q, key=lambda x: x["fom"])
        q9 = [x for x in q if x["fom"] >= 0.9 * b["fom"]]
        fa = min(q9, key=lambda x: x["rate"])
        L.append("| %.1f | %.0f | %.0f | %.1f | (%+.2f, %+.2f) | %.4f | %.1f, (%+.2f, %+.2f), %.4f |" % (
            sw, sw * VPS, b["fom"], b["f"], b["s0"], b["s1"], b["rate"], fa["f"], fa["s0"], fa["s1"], fa["rate"]))
    # per bias: unshifted state numbers
    L += ["\nPer bias, unshifted state: |T_tg|, N per unit noise amplitude, decay rate\n", "| f | |T_tg| | N/A | decay rate | |T|/(N/A) |", "|---|---|---|---|---|"]
    for f in d["fs"]:
        x = [s for s in st if abs(s["f"] - f) < 1e-9 and abs(s["s1"]) < 1e-9][0]
        L.append("| %.1f | %.3f | %.3f | %.4f | %.2f |" % (f, abs(complex(*x["Ttg"])), x["N_per_A"], x["sigma"], abs(complex(*x["Ttg"])) / x["N_per_A"]))
txt = "\n".join(L) + "\n"
open(os.path.join(R2D, "F1.md"), "w", encoding="utf-8").write(txt)
print(txt)
