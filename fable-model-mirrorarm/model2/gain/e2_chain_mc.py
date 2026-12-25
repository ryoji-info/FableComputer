# -*- coding: utf-8 -*-
"""E2(ii), second step: the row of eight arms as a chain of numbers.  Every arm is replaced by its measured answer x(lam now, lam before) and its measured noise (e2_map_*.json); very many slots, to see the share of wrong bits at the end against the gain g.
The key cases are run in the full program afterwards (e2_row.py).
usage: e2_chain_mc.py <map file> <clock> <read end index> [n=102400] [arms=8] [s=0,1,2,3] [g=0.8,0.9] [centre=0] [name=]     centre=1: the threshold of the stages (not of the final read) lies where the answer is at lam = 0.5"""
from gtools import *

opt = dict(a.split("=") for a in sys.argv[4:] if "=" in a)
rec = [r for r in json.load(open(os.path.join(HERE, sys.argv[1]))) if abs(r["clock"] - float(sys.argv[2])) < 1e-9][0]
R = rec["reads"][int(sys.argv[3])]
n, arms = int(opt.get("n", 102400)), int(opt.get("arms", 8))
co, M, sig = np.array(R["fit"]), R["M"], R["sigma"]
lev = np.array(R["sigma_by_level"])
rng = np.random.default_rng(11)
nr, ns = n // 16, 17


def answer(l1, l0):
    return sum(c * l1 ** k for k, c in enumerate(co[:6])) + co[6] * l0 + co[7] * l0 ** 2 + co[8] * l0 * l1 + co[9] * l0 ** 2 * l1 + co[10] * l0 * l1 ** 2


def noise_of(l1):
    return np.interp(l1, [0.1, 0.3, 0.5, 0.7, 0.9], lev)


shift = answer(0.5, 0.5) if opt.get("centre", "0") == "1" else 0.0


def row(g, s, sgn, scale=1.0):
    """share of wrong bits at the read of every arm;  scale: factor on the arm's noise"""
    b = rng.integers(0, 2, (nr, ns)).astype(bool)
    want, lam, out = b.copy(), b.astype(float), []
    for a in range(arms):
        l0 = np.concatenate([lam[:, :1], lam[:, :-1]], 1)
        x = answer(lam, l0) + scale * noise_of(lam) * rng.standard_normal(lam.shape)
        out.append(float(((x > 0) != want)[:, 1:].mean()))
        lam = np.clip(0.5 + sgn * g * (x - shift + s * sig * rng.standard_normal(x.shape)) / (2 * M), 0.0, 1.0)
        if sgn < 0:
            want = ~want
    return out


G_ = [float(v) for v in opt["g"].split(",")] if "g" in opt else (0.6, 0.7, 0.75, 0.8, 0.85, 0.9, 0.95, 1.0, 1.05, 1.1, 1.2, 1.3, 1.5, 2.0, 3.0, 6.0, 1000.0)
S_ = [float(v) for v in opt["s"].split(",")] if "s" in opt else (0.0, 1.0, 2.0, 3.0)
print("%s, %.2f ps, clock %.3f, read end %.3f: M %.4f, noise %.4f, F %.2f; %d slots per case, %d arms" % (rec["arm"], rec["tau_ps"], rec["clock"], R["read_end"], M, sig, M / sig, nr * 16, arms))
out = dict(map=sys.argv[1], clock=rec["clock"], read_end=R["read_end"], M=M, sigma=sig, F=M / sig, slots=nr * 16, arms=arms, stage_threshold_at_lam_half=bool(shift), cases=[])
for sgn, nm in ((1.0, "plain"), (-1.0, "NOT")):
    for s in S_:
        w = [row(g, s, sgn) for g in G_]
        e = [x[-1] * 1024 for x in w]
        ok = [g for g, v in zip(G_, e) if v < 0.5]
        one = 0.5 * math.erfc(M / sig / math.sqrt(2) / math.sqrt(1 + s * s))
        out["cases"].append(dict(stage=nm, s_stage=s, g=G_, wrong_share_at_the_end=[x[-1] for x in w], by_arm=w, expected_wrong_in_1024=e, smallest_g_below_half_a_wrong_bit=min(ok) if ok else None, one_hard_decision=one))
        print("  %-5s s_stage %.0f: wrong bits in 1,024 slots at the end: %s | smallest g with less than half a wrong bit: %s | hard decisions would give 8 x %.1e" % (nm, s, "  ".join("g %.3g: %.3g" % (g, v) for g, v in zip(G_, e)), min(ok) if ok else "none", one), flush=True)
nm = opt.get("name", "%s_c%g_r%s" % (sys.argv[1].replace("e2_map_", "").replace(".json", ""), rec["clock"], sys.argv[3]))
dump(out, "e2_chain_%s.json" % nm)
