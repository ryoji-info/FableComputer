# -*- coding: utf-8 -*-
"""Second sitting: as e2_chain_distance.py, for the rows e2_row_A85_more2.json and e2_row_A85_third.json (stage "centre": threshold of the stage where the arm's answer is at lam = 0.5).  writes e2_chain_distance2.json"""
from gtools import *

PAIRS = [("e2_row_A85_key.json", "e2_map_A85_85.json", 0.185, 1), ("e2_row_A85_more2.json", "e2_map_A85_85.json", 0.185, 1), ("e2_row_A85_third.json", "e2_map_A85_85.json", 0.185, 1), ("e2_row_A85_40_key.json", "e2_map_A85_40.json", 0.255, 1)]
out = []
for rowf, mapf, clock, j in PAIRS:
    p = os.path.join(HERE, rowf)
    if not os.path.exists(p):
        continue
    full = json.load(open(p, encoding="utf-8"))
    R = [r for r in json.load(open(os.path.join(HERE, mapf))) if abs(r["clock"] - clock) < 1e-9][0]["reads"][j]
    co, M, sig, lev = np.array(R["fit"]), R["M"], R["sigma"], np.array(R["sigma_by_level"])
    answer = lambda l1, l0: sum(c * l1 ** k for k, c in enumerate(co[:6])) + co[6] * l0 + co[7] * l0 ** 2 + co[8] * l0 * l1 + co[9] * l0 ** 2 * l1 + co[10] * l0 * l1 ** 2
    print("== %s, %.2f ps: %d arms done; M %.4f (full), %.4f (map), read noise %.4f, %.4f; answer at lam = 0.5: %+.3f M" % (rowf, full["tau_ps"], len(full["arms"]), full["calibration"]["M"], M, full["calibration"]["sigma"], sig, answer(0.5, 0.5) / M))
    for c, q in enumerate(full["arms"][0]):
        rng = np.random.default_rng(11)
        s, off = -1.0 if q["stage"] == "NOT" else 1.0, answer(0.5, 0.5) if q["stage"] == "centre" else 0.0
        want = rng.integers(0, 2, (6400, 17)).astype(bool)
        lam, dist, wrong = want.astype(float), [], []
        for a in range(8):
            l0 = np.concatenate([lam[:, :1], lam[:, :-1]], 1)
            x = answer(lam, l0) + np.interp(lam, [0.1, 0.3, 0.5, 0.7, 0.9], lev) * rng.standard_normal(lam.shape)
            dist.append(float(np.where(want, x, -x)[:, 1:].mean() / M))
            wrong.append(float(((x > 0) != want)[:, 1:].mean()))
            lam = np.clip(0.5 + s * q["g"] * (x - off + q["s_stage"] * sig * rng.standard_normal(x.shape)) / (2 * M), 0.0, 1.0)
            if s < 0:
                want = ~want
        f = [a[c] for a in full["arms"]]
        out.append(dict(row=rowf, tau_ps=full["tau_ps"], g=q["g"], s_stage=q["s_stage"], stage=q["stage"], full_distance=[v["mean"] for v in f], chain_distance=dist, full_wrong=[v["wrong"] for v in f], slots=f[-1]["slots"], full_lowest=[v["lowest"] for v in f], chain_wrong_expected=[w * f[-1]["slots"] for w in wrong], lost=[v["lost"] for v in f]))
        n = len(f)
        print("%-6s g %.2f s %.0f: full %s, wrong %d of %d, lowest %.2f | chain %s, wrong expected %.2f | largest difference %.3f" % (q["stage"], q["g"], q["s_stage"], " ".join("%.2f" % f[k]["mean"] for k in (0, 1, 3, 7) if k < n), f[-1]["wrong"], f[-1]["slots"], f[-1]["lowest"], " ".join("%.2f" % dist[k] for k in (0, 1, 3, 7)), wrong[n - 1] * f[-1]["slots"], max(abs(f[k]["mean"] - dist[k]) for k in range(n))))
dump(out, "e2_chain_distance2.json")
