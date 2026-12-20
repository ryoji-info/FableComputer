# writes the job files of round 3 (seed ranges of r3\NOTES3.md)
import json, os, sys
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "r3", "runs")
PTS = [("G01", 0.7, "src", -0.10, 0.10, 0.0197), ("G02", 0.7, "src", -0.10, 0.10, 0.040), ("G03", 0.7, "src", -0.10, 0.30, 0.0197),
       ("G04", 0.7, "src", -0.10, 0.30, 0.040), ("G05", 0.7, "src", -0.05, 0.30, 0.040), ("G06", 0.7, "both", 0.00, 0.40, 0.040),
       ("G07", 0.5, "src", -0.20, 0.20, 0.030), ("G08", 0.5, "src", -0.20, 0.20, 0.060), ("G09", 0.5, "src", -0.20, 0.40, 0.060),
       ("G10", 0.5, "src", -0.10, 0.40, 0.060)]
D1 = dict(f=0.5, gates="src", s0=-0.20, s1=0.40, A_clk=0.060, mode="tg", cell="G1")
D2 = dict(f=0.6, gates="src", s0=-0.05, s1=0.40, A_clk=0.075, mode="tg", cell="G1")
G01 = dict(f=0.7, gates="src", s0=-0.10, s1=0.10, A_clk=0.0197, mode="tg", cell="G1")
BITB = [0, 0, 1, 0, 0, 0, 1, 1, 1, 0, 1, 1, 0, 0, 1, 1, 0]
LONG = {"st_nm": [137.417, 86.143, 137.417]}


def pt(i, **kw):
    n, f, g, s0, s1, a = PTS[i - 1]
    d = dict(group=n, f=f, gates=g, s0=s0, s1=s1, A_clk=a, mode="tg", cell="G1"); d.update(kw); return d


def nf():
    return [dict(kind="nf", row=0, mult=0)]


def rows(base, spec):
    """spec: list of (first, last, mult, kind)"""
    out = []
    for a, b, m, k in spec:
        out += [dict(kind=k, row=r, mult=m, seedbase=base + 10 * r) for r in range(a, b + 1)]
    return out


if __name__ == "__main__":
    what = sys.argv[1]
    if what == "A":
        G = []
        for i in range(1, 11):        # R1: the grid again, E6, round 2's tuning seeds
            G.append(pt(i, rows=nf() + rows(100000 + 1000 * i, [(1, 8, 1, "th")])))
        G.append(pt(6, group="G06_EH", edge="EH", rows=nf()))         # EH reproduces round 2
        G.append(pt(9, group="G09_EH", edge="EH", rows=nf()))
        G.append(dict(D2, group="D2", rows=nf() + rows(3010000, [(1, 8, 1, "th")])))
        spec4 = [(1, 64, 1, "th"), (101, 164, 2, "th2"), (201, 232, 3, "th3"), (301, 332, 4, "th4")]
        G.append(dict(D1, group="D1_test", rows=rows(3100000, spec4)))
        G.append(dict(D2, group="D2_test", rows=rows(3200000, spec4)))
        G.append(dict(G01, group="G01_test", rows=rows(3300000, [(1, 20, 1, "th"), (101, 110, 2, "th2")])))
        G.append(dict(D1, group="D1_R3", traces=True,
                      rows=nf() + rows(3400000, [(1, 4, 1, "th"), (101, 120, 1, "th"), (201, 210, 2, "th2")])))
        ds = [round(-0.04 + 0.01 * k, 3) for k in range(15)]
        G.append(dict(D1, group="R4_scan", arms=[dict(arm="B%+.3f" % d, bits=BITB, cell=LONG, doff=d) for d in ds], rows=nf()))
        json.dump(dict(tag="A", dev="cuda", graph=True, m=1751, groups=G), open(os.path.join(R, "cfg_A.json"), "w"), indent=1)
    if what == "B":                   # r3_mkcfg.py B <coarse best d of R4>
        dc = float(sys.argv[2])
        BITA = [0, 0, 0, 0, 1, 0, 1, 0, 0, 1, 0, 1, 1, 1, 1, 1, 0]
        L = json.load(open(os.path.join(R, "links_R3.json")))
        G = []
        # R4 (b) refinement and (c): three candidates d = dc - 0.005, dc, dc + 0.005; the noise-free pairs decide, the noisy
        # rows of the chosen candidate are its tuning and test rows (those of the others are not read)
        for k, dd in enumerate((dc - 0.005, dc, dc + 0.005)):
            dd = round(dd, 4)
            G.append(dict(D1, group="R4c_%d" % k, arms=[dict(arm="A", bits=BITA), dict(arm="B", bits=BITB, cell=LONG, doff=dd)],
                          rows=nf() + rows(3500000 + 1000 * k, [(1, 8, 1, "th"), (101, 120, 1, "th"), (201, 210, 2, "th2")])))
        # R5: slot scale
        for i, x in ((1, 0.5), (2, 0.75), (3, 1.5)):
            G.append(dict(D1, group="R5_x%g" % x, x=x, rows=nf() + rows(3600000 + 100000 * i, [(1, 8, 1, "th")])))
        # R6: control curve, single cells held in one state, 5 slots, noise-free, traces
        arms = [dict(arm="s%+.2f" % s, l1=[s] * 5, l2=[0.0] * 5) for s in [round(-0.30 + 0.05 * k, 2) for k in range(17)]]
        arms += [dict(arm="d%+.2f" % s, l1=[0.0] * 5, l2=[s] * 5) for s in (-0.20, -0.10, 0.10, 0.20, 0.40)]
        G.append(dict(D1, group="R6", nslot=5, traces=True, arms=arms, rows=nf()))
        # R3: output cells fed by links from the stored arm waves (job A, group D1_R3)
        rte = [L["t_r"] + L["Tc"] + o for o in (-8.0, -4.0, 0.0, 4.0, 8.0)]
        G.append(dict(group="R3_out", f=0.5, gates="src", s0=0.0, s1=0.0, A_clk=0.0, mode="none", cell="G1", read_ends=rte,
                      arms=[dict(arm="XS", l1=[0.0] * 17), dict(arm="XC", l1=[0.0] * 17)],
                      rows=[dict(kind=im["kind"], row=im["row"], mult=im["mult"], seedbase=3450000 + 10 * im["row"],
                                 ext=[im["iS"], im["iC"]]) for im in L["imap"]]))
        # B3: D1's settings on my 10/2/2 cut (J_th from round 1 runs\d56_lin.json)
        G.append(dict(D1, group="B3", cell={"stack": [10, 2, 2]}, J_th=0.11439679819793089,
                      rows=nf() + rows(3900000, [(1, 8, 1, "th"), (101, 120, 1, "th"), (201, 210, 2, "th2")])))
        json.dump(dict(tag="B", dev="cuda", graph=True, m=1783, groups=G,
                       ext=dict(npz=os.path.abspath(os.path.join(R, "links_R3.npz")))),
                  open(os.path.join(R, "cfg_B.json"), "w"), indent=1)
