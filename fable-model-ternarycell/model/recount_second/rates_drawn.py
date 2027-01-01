# Rates of wrong reads with unequal arms from drawn rows, my own draw: 400,000 rows per friction time and K, drawn as the plan's 2.3 (c) draws a row
# (trits uniform, zero cells in turn zero-high and zero-low, lengths of both arms from the plan's five values, sign of the burst per cell), each with the
# probability that normal noise of the counted sets' size carries it over the threshold. Compared with u_rates8.json (rate_*_drawn: [rate, error]).
# Writes rates_drawn.json.
import json, math, os, time
import numpy as np
from scipy.special import erfc
import rows_in as R

HERE = os.path.dirname(os.path.abspath(__file__)); A = json.load(open(os.path.join(HERE, "recount8_second.json"), encoding="utf8")); B = json.load(open(os.path.join(R.SEC, "u_rates8.json"), encoding="utf8"))["rows"]
SEED = 2026122711; rng = np.random.default_rng(SEED); N = 400_000; E = (-0.02, -0.01, 0.0, 0.01, 0.02); T = {"+1": 0, "-1": 1, "0 zero-high": 2, "0 zero-low": 3}; val = np.array([1, -1, 0, 0]); out = dict(seed=SEED, rows_drawn=N, time=time.strftime("%Y-%m-%d %H:%M:%S"), rates=[])
for f, nm in ((0.85, "U-85"), (0.40, "U-40")):
    tab = np.zeros((4, 5, 5))
    for x in A["U"]["cells"]:
        if x["friction_ps"] == f and x["g"] == 1:
            tab[T[x["trit"]], E.index(round(x["eps_P"], 2)), E.index(round(x["eps_N"], 2))] = x["v"] - val[T[x["trit"]]]          # error of the cell at g = +1; at g = -1 it changes its sign (N = -P)
    s1 = [k for k in [s for s in A["U"]["counted"] if s["name"] == nm][0]["per_K"] if k["K"] == 1][0]["spread_against_table"]
    for K in (16, 32):
        e = np.zeros(N)
        for part in range(8):
            n = N // 8; t = rng.integers(0, 3, (n, K)); zero = t == 2
            for g0 in range(0, K, 16):                                    # the turn of the zero cells starts anew in every group of 16
                z = zero[:, g0:g0 + 16]; j = np.cumsum(z, 1) - 1; t[:, g0:g0 + 16] = np.where(z, 2 + j % 2, t[:, g0:g0 + 16])
            a, b = rng.choice(5, (n, K), p=np.array((1, 4, 6, 4, 1)) / 16), rng.choice(5, (n, K), p=np.array((1, 4, 6, 4, 1)) / 16); sg = 1 - 2 * rng.integers(0, 2, (n, K)); e[part * n:(part + 1) * n] = (tab[t, a, b] * sg).sum(1)
        s = math.sqrt(K) * s1 * math.sqrt(2); d = [x for x in B if x["friction_ps"] == f and x["K"] == K][0]
        for thr, key in ((0.5, "plain"), (1.0, "parity")):
            p = 0.5 * (erfc((thr - e) / s) + erfc((thr + e) / s)); m, er = float(p.mean()), float(p.std() / math.sqrt(N)); D = d["rate_%s_drawn" % key]; r = dict(friction_ps=f, K=K, decoding=key, mine=m, error=er, driver_drawn=D[0], driver_error=D[1], driver_from_the_sum=d["rate_" + key])
            r["difference_over_its_error"] = (m - D[0]) / math.hypot(er, D[1]); out["rates"].append(r); print("%.2f ps K %d %-6s mine %.3e (%.1e)  driver drawn %.3e (%.1e)  from the sum %.3e  difference %.1f errors" % (f, K, key, m, er, D[0], D[1], d["rate_" + key], r["difference_over_its_error"]))
# why the drawn rates lie a little above those from the sum: the first zero cell of a group is always zero-high, so of the zero cells more than half are zero-high.
# The sum again (cells independent, characteristic function), once with equal shares as the driver has it, once with the shares that the turn gives in a group of 16.
P = {-0.02: 1 / 16, -0.01: 4 / 16, 0.0: 6 / 16, 0.01: 4 / 16, 0.02: 1 / 16}; EZ = 16 / 3; odd = (1 - (1 - 2 / 3) ** 16) / 2; hi = (EZ + odd) / 2 / 16; lo = (EZ - odd) / 2 / 16
print("shares of the cells: zero-high %.4f, zero-low %.4f (equal shares: 0.1667)" % (hi, lo)); out["share_zero_high"], out["share_zero_low"], out["from_the_sum"] = hi, lo, []
for f, nm in ((0.85, "U-85"), (0.40, "U-40")):
    cells = [x for x in A["U"]["cells"] if x["friction_ps"] == f]; e = np.array([x["v"] - val[T[x["trit"]]] * x["g"] for x in cells]); s1 = [k for k in [s for s in A["U"]["counted"] if s["name"] == nm][0]["per_K"] if k["K"] == 1][0]["spread_against_table"]
    for K in (16, 32):
        for lab, W in (("equal shares", (1 / 3, 1 / 3, 1 / 6, 1 / 6)), ("shares of the turn", (1 / 3, 1 / 3, hi, lo))):
            w = np.array([W[T[x["trit"]]] * P[round(x["eps_P"], 2)] * P[round(x["eps_N"], 2)] / 2 for x in cells]); L = 40.0; k = np.arange(1, 6000) * math.pi / L; phi = (np.exp(1j * np.outer(k, e)) @ w) ** K * np.exp(-0.5 * k ** 2 * K * s1 ** 2)
            tail = lambda a: float(1 - (a / L + (2 * phi.real * np.sin(k * a) / (k * L)).sum())); d = [x for x in out["rates"] if x["friction_ps"] == f and x["K"] == K]; r = dict(friction_ps=f, K=K, shares=lab, rate_plain=tail(0.5), rate_parity=tail(1.0)); out["from_the_sum"].append(r)
            print("%.2f ps K %d %-18s plain %.3e (drawn, mine %.3e +- %.1e; both draws together %.3e +- %.1e), parity %.3e" % (f, K, lab, r["rate_plain"], d[0]["mine"], d[0]["error"], (d[0]["mine"] + d[0]["driver_drawn"]) / 2, math.hypot(d[0]["error"], d[0]["driver_error"]) / 2, r["rate_parity"]))
json.dump(out, open(os.path.join(HERE, "rates_drawn.json"), "w", encoding="utf8", newline="\n"), indent=1)
