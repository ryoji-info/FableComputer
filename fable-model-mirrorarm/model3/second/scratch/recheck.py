# every count of result3_second.json again from the stored rows alone, slot by slot in plain loops, without ladder.py, read4.py and drive4.py (only json and math); prints the largest differences
import glob, json, math, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SLOT = 58.581193853837874; ENDS = [38.864, 42.864, 46.864]
rows = {}
for f in sorted(glob.glob(os.path.join(ROOT, "rows", "*.json"))):
    if os.path.basename(f).startswith(("choice", "ref")):
        continue
    for r in json.load(open(f))["rows"]:
        k = (r["set"], r["kind"], r["noise_scale"], r["clock"], r["group"], r["arm"]); assert k not in rows, k; rows[k] = r
res = json.load(open(os.path.join(ROOT, "result3_second.json"))); bad = 0; n_rows = 0
OUT = dict(MAJ=lambda j: j > 1, SUM=lambda j: j in (1, 3), CARRY=lambda j: j > 1, OR=lambda j: j > 0, bit0=lambda j: j in (1, 3, 5, 7), bit1=lambda j: j in (2, 3, 6, 7), bit2=lambda j: j > 3)


def groups(name, kind, scale, clock, arms):
    ks = sorted({k[4] for k in rows if k[:4] == (name, kind, scale, clock)}); return [[rows[name, kind, scale, clock, g, a] for a in arms] for g in ks]


def table(g, end, th):
    """[(group, slot, v, level, read before a loss)] of the counted slots"""
    c, s = math.cos(math.radians(th)), math.sin(math.radians(th)); e = ENDS.index(end); out = []
    for i, G in enumerate(g):
        for k in range(1, 17):
            ok = all(r["lost_at"] is None or k * SLOT + end < r["lost_at"] for r in G); v = sum(r["y"][k][e][0] * c + r["y"][k][e][1] * s for r in G) if ok else None; out.append((i, k, v, sum(r["bits"][k] for r in G), ok))
    return out


def rule(g0, end, n):
    """scan of the single-arm rule"""
    e = ENDS.index(end); P = [(r["bits"][k], r["y"][k][e]) for G in g0 for r in G for k in range(1, 17)]; best = None
    for i in range(720):
        c, s = math.cos(math.radians(i / 2)), math.sin(math.radians(i / 2)); a = [y[0] * c + y[1] * s for b, y in P if b == 0]; b = [y[0] * c + y[1] * s for b, y in P if b == 1]; a0, A0, a1, A1 = min(a), max(a), min(b), max(b)
        L, U = [j * a1 + (n - j) * a0 for j in range(n + 1)], [j * A1 + (n - j) * A0 for j in range(n + 1)]; m = [(L[j] - U[j - 1]) / 2 for j in range(1, n + 1)]
        if best is None or min(m) > min(best[2]):
            best = (i / 2, [(L[j] + U[j - 1]) / 2 for j in range(1, n + 1)], m, L, U)
    return best


for S in res["sets"]:
    if S["name"].startswith("C0") or "tests" not in S or S["name"] not in {k[0] for k in rows}:
        continue
    arms = [a["name"] for a in S["arms"]]; n = len(arms); worst = 0.0
    for c in S.get("clocks") or [S]:
        g0, g1 = groups(S["name"], "tune", 0, c["clock"], arms), groups(S["name"], "tune", 1, c["clock"], arms); th, cj, mj, L, U = rule(g0, 42.864, n); t0, t1 = table(g0, 42.864, th), table(g1, 42.864, th); assert [x[3] for x in t0] == [x[3] for x in t1]; n_rows += n * (len(g0) + len(g1))
        s = math.sqrt(sum((a[2] - b[2]) ** 2 for a, b in zip(t1, t0) if a[4]) / sum(a[4] for a in t1)); d = max([abs(th - c["theta_deg"])] + [abs(a - b) for a, b in zip(cj + mj + [s], c["thresholds"] + c["margins"] + [c["spread"]])]); inside = all(L[x[3]] - 1e-12 <= x[2] <= U[x[3]] + 1e-12 for x in t0); worst = max(worst, d); bad += (d > 1e-9) + (inside != c["occurred_levels_inside_bounds"])
        if c["clock"] == S["clock"]:
            keep = (th, cj, mj); wrong0 = sum(sum(x[2] > q for q in cj) != x[3] for x in t0)
    th, cj, mj = keep
    for t in S["tests"]:
        g = groups(S["name"], t["kind"], t["noise_scale"], S["clock"], arms); T = table(g, 42.864, th); n_rows += n * len(g); w = {o: 0 for o in t["wrong"]}; wl = 0; low = 9e9; first = [0, 0]; aw = ow = 0
        for i, k, v, lev, ok in T:
            if not ok:
                continue
            dec = sum(v > q for q in cj); wl += dec != lev
            for o in w:
                w[o] += OUT[o](dec) != OUT[o](lev)
            if dec == lev:
                j = min(range(n), key=lambda q: abs(v - cj[q])); low = min(low, abs(v - cj[j]) / mj[j])
            if t["kind"].startswith("program"):
                a, b, p = (r["bits"][k] for r in g[i]); want = (a and b) if p == 0 else (a or b); err = int((dec >= 2) != bool(want)); aw += err * (p == 0); ow += err * (p == 1)
                if g[i][2]["bits"][k - 1] != p:
                    first[0] += 1; first[1] += err
        lost = sum(r["lost_at"] is not None for G in g for r in G); same = wl == t["wrong_level"] and w == t["wrong"] and lost == t["rows_lost"] and sum(x[4] for x in T) == t["slots_read"] and len(g) == t["groups"] and abs(low - t["lowest_right"]) < 1e-9 and ("wrong_AND" not in t or (aw == t["wrong_AND"] and ow == t["wrong_OR"] and first == [t["first_slots_after_a_change"]["slots"], t["first_slots_after_a_change"]["wrong"]])); bad += not same
        print("%-6s %-15s scale %d: %3d groups, wrong level %d, wrong %s, lost rows %d, lowest right %.4f%s: %s" % (S["name"], t["kind"], t["noise_scale"], len(g), wl, w, lost, low, "" if "wrong_AND" not in t else ", AND %d OR %d, first slots %d wrong %d" % (aw, ow, *first), "same" if same else "NOT THE SAME"))
    print("%-6s thresholds, margins, spread: largest difference %.1e; wrong levels without noise %d" % (S["name"], worst, wrong0))
print("arm rows used %d; differences found: %d" % (n_rows, bad)); sys.exit(bad > 0)
