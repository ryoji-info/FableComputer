# writes the job files of round 2 (seed ranges of NOTES2.md)
import json, os, sys
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "r2", "runs")
PTS = [("G01", 0.7, "src", -0.10, 0.10, 0.0197), ("G02", 0.7, "src", -0.10, 0.10, 0.040), ("G03", 0.7, "src", -0.10, 0.30, 0.0197),
       ("G04", 0.7, "src", -0.10, 0.30, 0.040), ("G05", 0.7, "src", -0.05, 0.30, 0.040), ("G06", 0.7, "both", 0.00, 0.40, 0.040),
       ("G07", 0.5, "src", -0.20, 0.20, 0.030), ("G08", 0.5, "src", -0.20, 0.20, 0.060), ("G09", 0.5, "src", -0.20, 0.40, 0.060),
       ("G10", 0.5, "src", -0.10, 0.40, 0.060)]


def point(i, **kw):
    n, f, g, s0, s1, a = PTS[i - 1]
    d = dict(point=n, f=f, gates=g, s0=s0, s1=s1, A_clk=a, mode="tg", cell="G1")
    d.update(kw)
    return d


def tune_rows(p, base=100000):
    return [dict(kind="nf", row=0)] + [dict(kind="th", row=r, seedbase=base + 1000 * p + 10 * r) for r in range(1, 9)]


def test_rows(p):
    return [dict(kind="th", row=r, seedbase=500000 + 1000 * p + 10 * r) for r in range(1, 21)] + \
           [dict(kind="th2", row=r, seedbase=500000 + 1000 * p + 10 * r) for r in range(21, 31)]


if __name__ == "__main__":
    what = sys.argv[1]
    if what == "tune":
        P = [point(i, rows=tune_rows(i)) for i in range(1, 11)]
        json.dump(dict(tag="tune", dev="cuda", graph=True, points=P), open(os.path.join(R, "cfg_tune.json"), "w"), indent=1)
    if what == "f34":             # r2_mkcfg.py f34 G09: F4 (clock at the clamp) + G01 at the clamp (5.4 check); F3 (10/2/2)
        names = [p[0] for p in PTS]; b = names.index(sys.argv[2]) + 1
        F4 = [point(b, mode="clamp", rows=tune_rows(4, base=700000)),
              point(1, mode="clamp", rows=[dict(kind="nf", row=0)])]
        F4[0]["point"] += "_clamp"; F4[1]["point"] += "_clamp"
        json.dump(dict(tag="f4", dev="cuda", graph=True, m=1751, points=F4), open(os.path.join(R, "cfg_f4.json"), "w"), indent=1)
        F3 = [point(b, cell={"stack": [10, 2, 2]}, J_th=0.11439679819793089, rows=tune_rows(3, base=700000))]
        F3[0]["point"] += "_10_2_2"
        json.dump(dict(tag="f3", dev="cuda", graph=True, points=F3), open(os.path.join(R, "cfg_f3.json"), "w"), indent=1)
    if what == "extra":           # one-code probes of the F1 map's suggestion (tuning rows only), seeds 705000+, 706000+
        X = [dict(point="X1", f=0.4, gates="src", s0=-0.20, s1=0.50, A_clk=0.060, mode="tg", cell="G1", rows=tune_rows(5, base=700000)),
             dict(point="X2", f=0.5, gates="src", s0=-0.30, s1=0.50, A_clk=0.060, mode="tg", cell="G1", rows=tune_rows(6, base=700000))]
        json.dump(dict(tag="extra", dev="cuda", graph=True, points=X), open(os.path.join(R, "cfg_extra.json"), "w"), indent=1)
    if what == "test":            # r2_mkcfg.py test G09   (best point by the rule) -> test rows of it and of G01, m of the tuning run
        names = [p[0] for p in PTS]
        best = sys.argv[2]
        P = [point(names.index(n) + 1, rows=test_rows(names.index(n) + 1)) for n in sorted(set(["G01", best]))]
        json.dump(dict(tag="test", dev="cuda", graph=True, m=1751, points=P), open(os.path.join(R, "cfg_test.json"), "w"), indent=1)
