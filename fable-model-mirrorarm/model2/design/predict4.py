# -*- coding: utf-8 -*-
"""predict4.py (lane C, round 2): predictions for the sets of stage A from this lane's own rows with noise (rows17.py; thermal noise smoothed over 15 nm, W = 0.686 um), made before any count of the two codes is known here.
usage: predict4.py <out.json> <rows stem> [<rows stem> ...]

How (as predict3.py of round 1, with the rules of PLAN2 1.6):
- wave, axes, thresholds, margins from the noise-free pair (Part VI, Appendix C, rules 1 to 5; read of PLAN2 1.5);
- noise of one arm in bit b along the axis of the unequal bits: root mean square over all counted slots of all own rows that lived, clock on;
- expected wrong outputs in 64 pairs = 64 x sum over the 16 slots of the chance that Gaussian noise carries the noise-free value of the slot over the threshold;
- F = margin / spread from all own pairs;  read end = largest smaller F of SUM and CARRY;
- admissible clock: outputs right without noise, speed at most 0.36, lowest density at least 0.45, no tuning row with noise lost;  the best of them by the smaller F of SUM and CARRY;
- chance of each clock: 4,000 draws of 8 own pairs per clock (with replacement), each decided by the same rule;
- at noise 2: from own rows at noise 2 where there are any, else twice the noise at 1 (said);
- an expected number under 1e-6 is written as 0: so far out nothing is known about the shape of the noise."""
import json, math, os, sys, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rules
from par import READS

H = os.path.dirname(os.path.abspath(__file__))
Qf = lambda d: 0.5 * math.erfc(d / math.sqrt(2))
AB = rules.AB
ONE = dict(SUM=rules.SUM, CARRY=rules.CAR, OR=rules.ORR)
NOM = json.loads(os.environ.get("NOMINAL", "{}"))
REN = json.loads(os.environ.get("RENAME", "{}"))


def values(ax, z):
    D, S = z[..., 0, :] - z[..., 1, :], z[..., 0, :] + z[..., 1, :]
    return {k: ((D if k == "SUM" else S) * np.exp(-1j * ax[k]["axis"])).real for k in ONE}


def expected(ax, zq, s):
    v0, out = values(ax, zq), {}
    for k in v0:
        c, v, p = ax[k]["c"], v0[k], 0.0
        for i in range(16):
            sg = math.hypot(s[AB[i, 0]], s[AB[i, 1]])
            above = Qf((c - v[i]) / sg) + (Qf((c + v[i]) / sg) if k == "SUM" else 0.0)
            below = Qf((v[i] - c) / sg) - (Qf((c + v[i]) / sg) if k == "SUM" else 0.0)
            p += below if ONE[k][i] else above
        out[k] = float(64 * p) if 64 * p >= 1e-6 else 0.0                  # so deep in the tail a Gaussian says nothing: written as 0
    return out


class Set:
    def __init__(self):
        self.q, self.info = {}, None

    def add(self, x, P, name):
        self.info = {k: x[k] for k in ("name", "arm", "law", "friction_ps")}
        self.info["kappa"] = x.get("kappa", 0.45)
        Z, um, hm, dead = P[name + "_Z"].astype(complex), P[name + "_umax"], P[name + "_hmin"], np.isfinite(P[name + "_dead"])
        sc = sorted(x.get("pairs", {}).items())
        per = 2 * (1 + sum(n for _, n in sc))
        for c, A in enumerate(x["clocks"]):
            s = slice(c * per, (c + 1) * per)
            pr = lambda v: np.stack([v[s][0::2], v[s][1::2]], 1)
            z, u, h, d = [pr(v) for v in (Z, um, hm, dead)]
            q = self.q.setdefault(round(A, 4), dict(quiet=z[0], speed=float(u[0].max()), hmin=float(h[0].min()), lost0=bool(d[0].any()), noisy={}))
            i = 1
            for k, n in sc:
                q["noisy"].setdefault(float(k), []).append((z[i:i + n], d[i:i + n], u[i:i + n], h[i:i + n]))
                i += n

    def close(self):
        for q in self.q.values():
            q["noisy"] = {k: [np.concatenate([w[i] for w in v]) for i in range(4)] for k, v in q["noisy"].items()}
            q["ax"] = [rules.axes(q["quiet"][0, 1:, j], q["quiet"][1, 1:, j]) for j in range(5)]


def look(q, sc, j):
    zq, ax = q["quiet"][:, 1:, j], q["ax"][j]
    z, d, u, h = q["noisy"][sc]
    b = AB.T
    turn = np.exp(-1j * np.angle(np.concatenate([zq[0][b[0] == 1], zq[1][b[1] == 1]]).mean() - np.concatenate([zq[0][b[0] == 0], zq[1][b[1] == 0]]).mean()))
    live, ok = ~d, ~d.any(1)
    e = (z[:, :, 1:, j] - zq[None]) * turn
    s, sa = [], []
    for v in (0, 1):
        m = live[:, :, None] & (b == v)[None]
        s.append(float(np.sqrt((e.real[m] ** 2).mean())) if m.any() else None)
        sa.append(float(np.sqrt((e.imag[m] ** 2).mean())) if m.any() else None)
    v0, v1 = values(ax, zq), values(ax, z[ok][:, :, 1:, j])
    F, wrong, low = {}, {}, {}
    for k in v0:
        w = v1[k]
        F[k] = float(ax[k]["m"] / math.sqrt(((w - v0[k][None]) ** 2).mean())) if len(w) else None
        dec = np.abs(w) > ax[k]["c"] if k == "SUM" else w > ax[k]["c"]
        wrong[k] = int((dec != (ONE[k] == 1)[None]).sum())
    return dict(along=s, across=sa, F=F, wrong=wrong, pairs=len(ok), pairs_that_lived=int(ok.sum()), rows_lost=int(d.sum()), speed=float(u.max()), hmin=float(h.min()))


def rule(S, idx=None):
    best = None
    for A, q in sorted(S.q.items()):
        if 1.0 not in q["noisy"] or q["lost0"] or q["speed"] > 0.36 or q["hmin"] < 0.45:
            continue
        z, d, u, h = q["noisy"][1.0]
        k = np.arange(len(z)) if idx is None else idx[A]
        if d[k].any():
            continue
        for j in range(5):
            ax = q["ax"][j]
            if min(ax[x]["m"] for x in ONE) <= 0:
                continue
            sp = q.setdefault("sq", {})
            if j not in sp:
                v0, v1 = values(ax, q["quiet"][:, 1:, j]), values(ax, z[:, :, 1:, j])
                sp[j] = {x: ((v1[x] - v0[x][None]) ** 2).mean(1) for x in ("SUM", "CARRY")}
            F = min(ax[x]["m"] / math.sqrt(sp[j][x][k].mean()) for x in ("SUM", "CARRY"))
            if best is None or F > best[0]:
                best = (F, A, j)
    return best


def main():
    rng = np.random.default_rng(24)
    sets, order = {}, []
    for stem in sys.argv[2:]:
        J, P = json.load(open(os.path.join(H, stem + ".json"))), np.load(os.path.join(H, stem + ".npz"))
        for x in J["input"]:
            nm = REN.get(x["name"], x["name"])                        # rows of a candidate that became a set
            if nm is None:
                continue
            if nm not in sets:
                sets[nm] = Set()
                order.append(nm)
            sets[nm].add(x, P, x["name"])
            sets[nm].info["name"] = nm
            sets[nm].cells = J["cells"]
    out = []
    for name in order:
        S = sets[name]
        S.close()
        b = rule(S)
        n1 = {A: len(q["noisy"][1.0][0]) for A, q in S.q.items() if 1.0 in q["noisy"]}
        cnt, NDR = {}, 4000
        for _ in range(NDR):
            r = rule(S, {A: rng.integers(0, n, 8) for A, n in n1.items()})
            k = "none admissible" if r is None else "%.3f" % r[1]
            cnt[k] = cnt.get(k, 0) + 1
        nom = NOM.get(name)
        rec = dict(S.info, cells_per_half=S.cells, expected_choice=b[1] if b else None, expected_read_end=READS[b[2]] if b else None, chance_of_each_clock={k: v / NDR for k, v in sorted(cnt.items(), key=lambda t: -t[1])}, nominal_clock=nom, clocks=[])
        for A, q in sorted(S.q.items()):
            js = [j for j in range(5) if min(q["ax"][j][x]["m"] for x in ONE) > 0]
            if not js:
                rec["clocks"].append(dict(clock=A, read_end=None, note="an output is wrong without noise at every read end", speed_noise_free=q["speed"], density_min_noise_free=q["hmin"]))
                continue
            if 1.0 in q["noisy"]:
                f = [min(look(q, 1.0, j)["F"][x] or -1 for x in ("SUM", "CARRY")) for j in js]
                j = js[int(np.argmax(f))]
            else:
                j = js[int(np.argmax([min(q["ax"][j][x]["m"] for x in ("SUM", "CARRY")) for j in js]))]
            zq, ax = q["quiet"][:, 1:, j], q["ax"][j]
            z0 = np.concatenate([zq[0][AB[:, 0] == 0], zq[1][AB[:, 1] == 0]]).mean()
            z1 = np.concatenate([zq[0][AB[:, 0] == 1], zq[1][AB[:, 1] == 1]]).mean()
            c = dict(clock=A, read_end=READS[j], size0=float(abs(z0)), size1=float(abs(z1)), angle_deg=float(math.degrees(np.angle(z1 / z0))), wave_unequal=float(abs(z1 - z0)), margin={k: float(ax[k]["m"]) for k in ax}, speed_noise_free=q["speed"], density_min_noise_free=q["hmin"],
                     admissible_without_noise=bool(q["speed"] <= 0.36 and q["hmin"] >= 0.45 and not q["lost0"]), noise={})
            l1 = look(q, 1.0, j) if 1.0 in q["noisy"] else None
            for sc in (1.0, 2.0):
                if sc in q["noisy"]:
                    l = look(q, sc, j)
                    ok = None not in l["along"]
                    c["noise"]["%g" % sc] = dict(l, source="own rows at this noise", expected_wrong_in_1024=expected(ax, zq, l["along"]) if ok else None, expected_rows_lost_of_128=128 * l["rows_lost"] / (2 * l["pairs"]))
                elif l1 and None not in l1["along"]:
                    c["noise"]["%g" % sc] = dict(source="twice the noise at 1, not run", F={k: v / 2 if v else None for k, v in l1["F"].items()}, expected_wrong_in_1024=expected(ax, zq, [2 * v for v in l1["along"]]), expected_rows_lost_of_128=None)
            rec["clocks"].append(c)
        rec["at_the_nominal_clock"] = next((c for c in rec["clocks"] if nom is not None and abs(c["clock"] - nom) < 1e-6), None)
        rec["at_the_expected_choice"] = next((c for c in rec["clocks"] if b and abs(c["clock"] - b[1]) < 1e-6), None)
        n = rec["at_the_nominal_clock"]
        if n and n.get("noise", {}).get("1"):
            e = n["noise"]["1"]
            t = sum(e["expected_wrong_in_1024"].values()) if e["expected_wrong_in_1024"] else None
            rec["expected_works"] = None if t is None else ("no, rows are lost" if e["expected_rows_lost_of_128"] > 3 else "yes" if t < 0.2 and e["expected_rows_lost_of_128"] == 0 else "no" if t > 3 else "open")
        out.append(rec)
        print("== %s: chosen by the rule %s at %s, nominal %s | chance with 8 pairs: %s | works: %s" % (name, rec["expected_choice"], rec["expected_read_end"], nom, " ".join("%s %.2f" % t for t in rec["chance_of_each_clock"].items()), rec.get("expected_works")))
        fm = lambda x: "none" if x is None else " ".join("-" if v is None else "%.3g" % v for v in x.values())
        for c in rec["clocks"]:
            if c["read_end"] is None:
                print("   %.3f: %s" % (c["clock"], c["note"]))
                continue
            print("   %.3f read %.3f wave %.4f (%.3f %.3f, %.1f deg) margins %s speed %.4f density %.4f%s" % (c["clock"], c["read_end"], c["wave_unequal"], c["size0"], c["size1"], c["angle_deg"], " ".join("%.4f" % v for v in c["margin"].values()), c["speed_noise_free"], c["density_min_noise_free"],
                  "".join(" | noise %s (%s): F %s, wrong expected %s%s" % (k, "run" if v["source"].startswith("own") else "scaled", fm(v["F"]), fm(v["expected_wrong_in_1024"]), ", own wrong %s of %d, lost %d of %d, speed %.3f density %.3f" % ("/".join(map(str, v["wrong"].values())), 16 * v["pairs_that_lived"], v["rows_lost"], 2 * v["pairs"], v["speed"], v["hmin"]) if "wrong" in v else "") for k, v in c["noise"].items())))
    grid = {}
    for f in ("chk200.json", "chk200_M.json"):
        for r in json.load(open(os.path.join(H, f)))["rows"]:
            if r["part"] == "grid":
                grid[(r["arm"], r.get("law", "G"), r["friction_ps"], r["clock"], r["cells"])] = r
    for r in out:
        a = "A85" if r["name"].startswith("A") else r["name"].split("-")[0]
        g = {n: grid.get((a, r["law"], r["friction_ps"], r["nominal_clock"], n)) for n in (100, 200)}
        if g[100] and g[200]:
            r["grid_at_the_nominal_clock"] = dict({"%d cells per half" % n: {k: g[n][k] for k in ("wave", "speed", "density_min")} for n in g}, wave_200_over_100=g[200]["wave"] / g[100]["wave"], how="two slots, both changes of the bit, no noise")
    for new, old in json.loads(os.environ.get("ALIAS", "{}")).items():      # a set that is the same rows as another one
        r = json.loads(json.dumps(next(x for x in out if x["name"] == old)))
        out.append(dict(r, name=new, the_same_rows_as=old))
    want = ["M220-M-85", "MC2-M-85", "M220-G-85", "MC2-G-85", "A85-G-85", "A40-G-40", "MC2-G-40", "A85-G-40"]
    out.sort(key=lambda r: want.index(r["name"]) if r["name"] in want else 99)
    J = dict(note="Predictions of lane C (round 2) for the sets of stage A of PLAN2.md. One program. No count of the two codes was known to this lane when this was written; their folders were not opened.", made=time.strftime("%Y-%m-%d %H:%M:%S"), from_files=sys.argv[2:], method=__doc__, W_um={"scale 1": 0.686, "scale 2": 0.1715}, sets=out)
    if sys.argv[1] != "-":
        tmp = os.path.join(H, sys.argv[1] + ".tmp")
        json.dump(J, open(tmp, "w", encoding="utf-8"), indent=1, allow_nan=False)
        os.replace(tmp, os.path.join(H, sys.argv[1]))
        print("written", sys.argv[1], J["made"])


if __name__ == "__main__":
    main()
