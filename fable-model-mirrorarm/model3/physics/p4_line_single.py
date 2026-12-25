# How far do thresholds and axis that were set from single arms at the nominal clock (amendment A2) miss on a real clock line?  Uses the functions of p4_line.py (imported by text, its main part cut off).
import os; import itertools, math, json, time
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "p4_line.py"), encoding="utf-8").read().split("\nout = []\n")[0]
exec(compile(src.replace("os.path.abspath(__file__)", repr(os.path.join(os.path.dirname(os.path.abspath(__file__)), "p4_line.py"))), "p4_line_part", "exec"))
res = []
for tau in (0.85, 0.40):
    P, Y, s, V = data(tau)
    M, th = abs(P[1] - P[0]) / 2, np.angle(P[1] - P[0])
    for n in (2, 3, 7):
        for Z0, t, feed in ((5, 0, "end"), (10, 0, "end"), (25, 0, "end"), (50, 0, "end"), (0, 50, "middle"), (10, 50, "middle")):
            r = RHO / (WC * 1e-6 * t * 1e-9) * 1e-6 if t else 0.0
            pats = list(itertools.product((0, 1), repeat=n))
            vs = [line(p, Y, Z0, r, feed)[0] for p in pats]
            sc = np.mean([np.abs(v).mean() for v in vs]); ph = np.angle(np.mean([v.mean() for v in vs]))   # size and phase of the reference: right on the mean of all patterns
            left = 9
            for p, v in zip(pats, vs):
                v = v / sc * np.exp(-1j * ph)
                rd = (sum((P[b] + s[b] * (abs(u) - 1)) * np.exp(1j * np.angle(u)) for b, u in zip(p, v)) * np.exp(-1j * th)).real
                j = sum(p)
                ideal = (((n - j) * P[0] + j * P[1]) * np.exp(-1j * th)).real
                d = (rd - ideal) / M
                if j < n: left = min(left, 1 - d)
                if j > 0: left = min(left, 1 + d)
            res.append(dict(friction_ps=tau, arms=n, source_ohm_per_half=Z0, metal_nm=t or None, feed=feed, margin_left_with_single_arm_thresholds=left))
            print("%.2f ps, n %d, %2d ohm, metal %s: margin left with axis and thresholds from single arms at the nominal clock %.2f" % (tau, n, Z0, t or "ideal", left))
json.dump(dict(what="axis and thresholds from single arms at the nominal clock (amendment A2), arms on one real clock line whose mean size and phase over all patterns are right", rows=res, written=time.strftime("%Y-%m-%d %H:%M:%S")), open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "p4_line_single.json"), "w"), indent=1)