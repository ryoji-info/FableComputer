# -*- coding: utf-8 -*-
"""Are the noises of the arms of one group independent?  For every analogue set with noise: deviation d_i = u_i - g_i s_i x_i of each arm (minus the mean deviation of all reads with the same x of that arm, so that the
systematic part of the uncorrected variant drops out); correlation of d_A and d_B over the counted reads, correlation of d_A in following slots, and the reads with the largest |d_A| + |d_B|.  For the loop sets: the same with
the arms' outputs on the set's axis minus their mean for the same bit.  Reads stored rows only.   -> logs\\c2_arms_independent.md
Subagent of part 2 that took the folder over at 17:46 (Claude Opus 5.6)."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import numpy as np
import c2_analogue as Q
import c2_count as K
import c2_state as S
import c2_tables as TB

T = TB.Tables(); D = Q.stored(); C = Q.cases(); out = ["| set | case, variant | scale | reads | standard deviation of the arms (units of u; loop sets: of the read) | correlation between the arms of a group in the same slot (chance: 1/sqrt(reads)) | correlation of one arm in following slots | kurtosis - 3 of the arms, largest deviation in standard deviations |", "|---|---|---|---|---|---|---|---|"]


def line(name, case, sc, d, ok):
    """d[group][arm][slot]"""
    n = d.shape[1]; k = ok; sd = [float(d[:, i][k].std()) for i in range(n)]; c = [float(np.corrcoef(d[:, i][k], d[:, j][k])[0, 1]) for i in range(n) for j in range(i)]; k2 = k[:, 1:] & k[:, :-1]; f = [float(np.corrcoef(d[:, i][:, 1:][k2], d[:, i][:, :-1][k2])[0, 1]) for i in range(n)]
    ku = [float(np.mean(((d[:, i][k] - d[:, i][k].mean()) / sd[i]) ** 4) - 3) for i in range(n)]; big = [float(np.abs(d[:, i][k] / sd[i]).max()) for i in range(n)]
    out.append("| %s | %s | %d | %d | %s | %s (%.3f) | %s | %s; %s |" % (name, case, sc, k.sum(), ", ".join("%.5f" % x for x in sd), ", ".join("%+.3f" % x for x in c), 1 / np.sqrt(k.sum()), ", ".join("%+.3f" % x for x in f), ", ".join("%+.2f" % x for x in ku), ", ".join("%.1f" % x for x in big))); return c, int(k.sum())


allc = []
for name in Q.S_NO:
    q = Q.kind_of(name)
    if q == "Q1":
        continue
    for ci, (w, sB) in enumerate(Q.CASE[q]):
        for v in Q.VARIANTS[q]:
            for sc in (1, 2):
                if sc not in Q.READS[q]:
                    continue
                a = K.analogue_rows(D, name, ci, v, sc)
                if a is None:
                    continue
                arm = Q.arm_of(name); f = Q.friction_of(name); W = Q.WID[w]; u = np.stack([T[arm, W[i], f].u(np.nan_to_num(a["y"][:, i])) for i in (0, 1)], 1); k = a["counted"] & a["ok"]; d = np.zeros_like(u)
                for i in (0, 1):
                    for x in np.unique(a["x"][:, i]):
                        m = a["x"][:, i] == x; d[:, i][m] = u[:, i][m] - u[:, i][m & k].mean()
                allc += [(c, line(name, "w %.1f, %+d, %s" % (w, sB, v), sc, d, k)[1]) for c in line(name, "w %.1f, %+d, %s" % (w, sB, v), sc, d, k)[0]]; out.pop()
E = S.stored()
for name, s in S.SETS.items():
    if not os.path.exists(os.path.join(S.OUT, "c2_choice_%s.json" % name)):
        continue
    th = np.exp(-1j * np.deg2rad(S.frozen(name)["theta_deg"]))
    for kind, scs, sts in ((("toggle", (1, 2), (0, 1)), ("hold", (1, 2), (0, 1)), ("hold_96", (1, 2), (1,))) if s["rule"] == "ACC" else (("words", (1, 2), (0, 1)),)):
        for sc in scs:
            for st in sts:
                G = S.groups_of(E, name, kind, sc, st, dict(toggle=S.NTOGGLE, hold=S.NHOLD, hold_96=S.N96, words=S.NWORDS)[kind])
                if G is None:
                    continue
                y = np.array([[(np.nan_to_num(r["y"][:, 1]) * th).real for r in g] for g in G]); b = np.array([[r["bits"] for r in g] for g in G]); ok = np.array([np.all([K.readable(r) for r in g], 0) for g in G]); ok[:, 0] = False; d = np.zeros_like(y)
                for i in range(y.shape[1]):
                    for x in (0, 1):
                        m = b[:, i] == x
                        if (m & ok).any():
                            d[:, i][m] = y[:, i][m] - y[:, i][m & ok].mean()
                c, n = line(name, "%s, s_stage %d" % (kind, st), sc, d, ok); allc += [(x, n) for x in c]
if allc:
    c, n = np.array([x[0] for x in allc]), np.array([x[1] for x in allc]); z = c * np.sqrt(n); out.append("\n%d correlations between two arms: in units of their chance (1/sqrt(reads)) mean %+.2f, root mean square %.2f, largest %.2f (independent arms: 0, 1)." % (len(z), z.mean(), np.sqrt((z ** 2).mean()), np.abs(z).max()))
open(os.path.join(Q.HERE, "logs", "c2_arms_independent.md"), "w", encoding="utf-8").write("\n".join(out) + "\n"); print("\n".join(out))
