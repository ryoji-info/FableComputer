# Blind recount of the second code: the same counts a second time, in plain Python loops, straight from the JSON files.
# Shares no code with rows_in.py or recount8.py. Written from PLAN8.md and ROWS8.md alone. Compares itself with a recount file.
# Run: PY_VENV -B -X utf8 plain8.py <recount json>
import cmath, glob, json, math, os, sys

SEC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "second", "rows")
HERE = os.path.dirname(os.path.abspath(__file__))


def group(st, part, g):
    p = os.path.join(SEC, "%s_%s_g%02d.json" % (st, part, g))
    if not os.path.exists(p):
        return None
    with open(p, encoding="utf8") as f:
        d = json.load(f)
    return {(r["cell"], r["kind"]): r for r in d["rows"]}


def number_of_groups(st, part):
    return len(glob.glob(os.path.join(SEC, "%s_%s_g*.json" % (st, part))))


def axis(st):
    tot, num = {}, {}
    for g in range(1, number_of_groups(st, "tune0") + 1):
        for (c, k), r in group(st, "tune0", g).items():
            for s in range(1, 17):
                f = r["g"][s]
                if f == 1.0 or f == -1.0:
                    x = k + r["states"][s]
                    re, im = r["y"][s][1]
                    tot[x] = tot.get(x, 0) + complex(re, im) / f
                    num[x] = num.get(x, 0) + 1
    a = {x: tot[x] / num[x] for x in tot}
    S = (a["PH"] + a["NL"] - a["PL"] - a["NH"]) / 2
    return cmath.phase(S), abs(S), a


def nearest(x):                  # nearest integer, halves up
    return math.floor(x + 0.5)


def read_values(st, part, K, theta, s, unit):
    """list of (v or None, c, n) in the order group, run of cells, slot"""
    G = number_of_groups(st, part)
    rows = {g: group(st, part, g) for g in range(1, G + 1)}
    runs = []
    if K <= 16:
        for g in range(1, G + 1):
            c = 1
            while c + K - 1 <= 16:
                runs.append([(g, x) for x in range(c, c + K)])
                c += K
    else:
        m = K // 16
        g = 1
        while g + m - 1 <= G:
            runs.append([(h, x) for h in range(g, g + m) for x in range(1, 17)])
            g += m
    out = []
    turn = cmath.exp(-1j * theta)
    for run in runs:
        for slot in range(1, 17):
            Z, c, n, lost = 0j, 0.0, 0, False
            for (g, x) in run:
                P, N = rows[g][(x, "P")], rows[g][(x, "N")]
                yp, yn = P["y"][slot][1], N["y"][slot][1]
                if yp[0] is None or yn[0] is None:
                    lost = True
                    continue
                Z += complex(*yp) + complex(*yn)
                c += P["trit"][slot] * P["q"][slot]
                n += 1 if P["trit"][slot] != 0 else 0
            out.append((None if lost else (Z * turn).real / s * unit, c, n))
    return out


def count(vals, parity):
    N = wp = wq = 0
    e1 = e2 = big = 0.0
    lp = lq = None
    for v, c, n in vals:
        if v is None:
            continue
        N += 1
        e = v - c
        e1 += e; e2 += e * e; big = max(big, abs(e))
        if nearest(v) != c:
            wp += 1
        else:
            d = 1 - 2 * abs(e); lp = d if lp is None else min(lp, d)
        if parity:
            if n - 2 * nearest((n - v) / 2) != c:
                wq += 1
            else:
                d = 1 - abs(e); lq = d if lq is None else min(lq, d)
    return dict(reads=N, wrong_plain=wp, wrong_parity=wq if parity else None, mean_v_minus_c=e1 / N, rms_v_minus_c=math.sqrt(e2 / N),
                largest_abs_v_minus_c=big, lowest_right_plain=lp, lowest_right_parity=lq)


def main(path):
    with open(path, encoding="utf8") as f:
        ref = json.load(f)
    refs = {s["name"]: s for s in ref["sets"] + ref["U"]["counted"]}
    worst, compared, bad = 0.0, 0, []

    def cmp(tag, a, b):
        nonlocal worst, compared
        compared += 1
        if a is None or b is None:
            if a is not b:
                bad.append((tag, a, b))
            return
        if isinstance(a, int) and isinstance(b, int):
            if a != b:
                bad.append((tag, a, b))
        else:
            worst = max(worst, abs(a - b))
            if abs(a - b) > 1e-9:
                bad.append((tag, a, b))

    AX = {n: axis(n) for n in ("R-SG-85", "R-SG-40", "R-OO-85", "R-OO-40", "S-SG-85", "S-SG-40")}
    for name, S in refs.items():
        if name.startswith("A8"):
            f = name[-2:]
            th, s, _ = AX["R-SG-" + f]
            for K in (16, 64):
                a1, a0 = read_values(name, "test1", K, th, s, 1), read_values(name, "twin1", K, th, s, 1)
                mc = sum(c * c for _, c, _ in a1) / len(a1)
                m1 = sum((v - c) ** 2 for v, c, _ in a1) / len(a1); m0 = sum((v - c) ** 2 for v, c, _ in a0) / len(a0)
                r = [k for k in S["per_K"] if k["K"] == K][0]
                cmp((name, K, "reads"), len(a1), r["reads"]); cmp((name, K, "rms1"), math.sqrt(m1), r["rms_e_with_noise"])
                cmp((name, K, "rms0"), math.sqrt(m0), r["rms_e_noise_free"])
                cmp((name, K, "dB1"), 10 * math.log10(mc / m1), r["ratio_dB_with_noise"]); cmp((name, K, "dB0"), 10 * math.log10(mc / m0), r["ratio_dB_noise_free"])
            continue
        parity = "SG" in name or name.startswith("U-")
        unit = 3 if name.startswith("B2") else 1
        src = name if name[:2] in ("R-", "S-") else ("R-OO-" if "OO" in name else "R-SG-") + name[-2:]
        th, s, _ = AX[src]
        cmp((name, "step"), s, S["step"]); cmp((name, "theta"), math.degrees(th), S["theta_deg"])
        for kk in S["per_K"]:
            K = kk["K"]
            if number_of_groups(name, "tune0") * 16 >= K:
                v0, v1 = read_values(name, "tune0", K, th, s, unit), read_values(name, "tune1", K, th, s, unit)
                d2 = [(a[0] - b[0]) ** 2 for a, b in zip(v1, v0) if a[0] is not None and b[0] is not None]
                sp = math.sqrt(sum(d2) / len(d2))
                cmp((name, K, "spread"), sp, kk["spread"]); cmp((name, K, "tuning reads"), len(d2), kk["tuning_reads"])
                q = count(v0, parity)
                for key in ("reads", "wrong_plain", "wrong_parity", "largest_abs_v_minus_c"):
                    cmp((name, K, "noise free", key), q[key], kk["noise_free"][key])
            for t in kk["tests"]:
                q = count(read_values(name, "test%d" % t["noise_scale"], K, th, s, unit), parity)
                for key in q:
                    cmp((name, K, t["noise_scale"], key), q[key], t[key])
    print("compared", compared, "numbers with", os.path.basename(path), "; differences:", len(bad), "; largest difference of a real number %.2e" % worst)
    for b in bad[:40]:
        print("  ", b)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "recount8_second.json"))
