# -*- coding: utf-8 -*-
"""T9: the final arm at its nominal clock on twice the grid cells (half the time step) against the normal grid: noise-free pair, tuning rows, 64 test pairs.   usage: cmp_t9.py [set]      -> logs\\t9_<set>.md, t9_<set>.json"""
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import drive3 as D

n = sys.argv[1] if len(sys.argv) > 1 else "A85-G-85"; S = D.sets(); st = S[n]; R = D.stored(); c = st["nominal"]; s = D.one_set(R, st); P = []; p = P.append
a = [x for x in s["clocks"] if x["clock"] == c][0]; f = D.point(R, st, c, "Z", "finetune"); ta = [y for y in s["tests"] if y["variant"] == "" and y["clock"] == c and y["noise_scale"] == 1][0]; tf = [y for y in s["tests"] if y["variant"] == "twice the cells" and y["noise_scale"] == 1]; tf = tf[0] if tf else None
nf = [[R[D.key(r)] for r in D.rows_of(st, w, 0, c)] for w in ("tune", "finetune")]; cells = [x[0]["cells"] for x in nf]; w = [[D.bits_of(x[1], j)[2]["wave_unequal"] for j in range(5)] for x in nf]; O = D.OUTPUTS; three = D.three
p("%s, clock %.3f; %d cells (%.2f nm) and %d cells (%.2f nm)\n\n| | %d cells | %d cells | ratio |\n|---|---|---|---|" % (n, c, cells[0], 2 * sum(st["lengths"]) / cells[0], cells[1], 2 * sum(st["lengths"]) / cells[1], *cells)); row = lambda t, x, y, d=4: p("| %s | %.*f | %.*f | %.4f |" % (t, d, x, d, y, y / x))
for j, e in enumerate(D.RT):
    row("wave for unequal bits without noise, read end %.3f" % e, w[0][j], w[1][j])
row("largest speed without noise", a["speed_noise_free"], f["speed_noise_free"]); row("lowest density without noise", a["density_min_noise_free"], f["density_min_noise_free"]); p("| read end chosen from the tuning rows | %.3f | %.3f | |" % (a["read_end"], f["read_end"])); F1, F2 = a["F"], three(f["F"])
for o in O:
    row("F %s, tuning (128 slots)" % o, F1[o], F2[o], 2)
out = dict(set=n, clock=c, cells=cells, wave=w, F_tuning=[F1, F2], rows_lost_tuning=[a["rows_lost_tuning"], f["rows_lost"]])
if tf:
    for o in O:
        row("F %s, test rows at scale 1 (1,024 slots)" % o, ta["F"][o], tf["F"][o], 2)
    p("| wrong SUM / CARRY / OR in the test rows | %s | %s | |" % (D.tr(ta["wrong"], "%d"), D.tr(tf["wrong"], "%d"))); p("| rows lost in the test rows | %d | %d | |" % (ta["rows_lost"], tf["rows_lost"])); q = {o: tf["F"][o] / ta["F"][o] for o in O}; ch = math.sqrt(2 / (2 * 1024)); ok = all(abs(v - 1) < 0.05 + 2 * ch for v in q.values()) and not tf["rows_lost"] and not f["rows_lost"]
    p("\nChance of one ratio of the test rows' F (one standard deviation): %.1f %%. Within 5 %% plus two deviations and no row lost: **%s**" % (100 * ch, "PASSED" if ok else "FAILED")); out.update(F_test=[ta["F"], tf["F"]], ratio=q, chance=ch, passed=ok, rows_lost=[ta["rows_lost"], tf["rows_lost"]], wrong=[ta["wrong"], tf["wrong"]])
if tf:                                                                      # like for like: both grids read at each of the three read ends inside the window, axes from the noise-free pair of the same grid
    p("\nBoth grids read at the same read end (axes and thresholds from the noise-free pair of the same grid):\n\n| read end | F SUM / CARRY / OR, %d cells | %d cells | ratios |\n|---|---|---|---|" % tuple(cells)); same = []
    for j in range(3):
        g = [dict(j=j, axes=D.axes(*D.ports(x[0], x[1], j))) for x in nf]; y = [D.read_test(R, st, c, g[0], "test", 1), D.read_test(R, st, c, g[1], "finetest", 1, nf_what="finetune")]; q = [y[1]["F"][o] / y[0]["F"][o] for o in O]; same.append(dict(read_end=D.RT[j], F=[v["F"] for v in y], ratio=q)); p("| %.3f | %s | %s | %s |" % (D.RT[j], D.tr(y[0]["F"], "%.2f"), D.tr(y[1]["F"], "%.2f"), " / ".join("%.3f" % v for v in q)))
    out.update(same_read_end=same)
json.dump(out, open(os.path.join(HERE, "t9_%s.json" % n), "w"), indent=1); t = "\n".join(P); open(os.path.join(HERE, "logs", "t9_%s.md" % n), "w", encoding="utf-8").write(t + "\n"); print(t)
