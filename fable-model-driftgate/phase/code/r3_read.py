# Round 3 read rules: BRIEF4 Section 4 (SUM, CARRY) and BRIEF5 Section 3 (OR), fixed by the briefs before any run.
# Library + "A" mode: reads job A (R1 grid with E6, EH check, D2 tuning, R2 counts, R4 scan) and writes
# r3\runs\read_A.json, r3\runs\rec_A.json (records for r3.json) and r3\runs\md_A.md (tables).
import sys, os, json, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np
import p6core as P
R3D = os.path.join(HERE, "..", "r3"); RUNS = os.path.join(R3D, "runs")
VF = 0.429
UMAX_OK = 0.386
PAIRS = None


def truth(bA, bB):
    a = np.array(bA[1:]); b = np.array(bB[1:])
    return a, b, (a ^ b), (a & b), (a | b)


def scan_gap(v_hi_sel, v_lo_sel, Zc):
    best = None
    for th_deg in np.arange(0.0, 360.0, 0.5):
        v = np.real(Zc * np.exp(-1j * math.radians(th_deg)))
        gap = v[v_hi_sel].min() - v[v_lo_sel].max()
        if best is None or gap > best[0]:
            best = (float(gap), float(th_deg), float(0.5 * (v[v_hi_sel].min() + v[v_lo_sel].max())))
    return best


def axes_from_nf(ZD, ZP, a, b):
    """ZD, ZP: complex (16,) difference and sum port (or output-cell phasors) of the noise-free row at one read end."""
    m10 = (a == 1) & (b == 0)
    thS = float(np.angle(ZD[m10].mean()))
    vS = np.real(ZD * np.exp(-1j * thS))
    one_min = float(np.abs(vS[a != b]).min()); zero_max = float(np.abs(vS[a == b]).max())
    c11 = (a == 1) & (b == 1); c00 = (a == 0) & (b == 0)
    gC, thC, cC = scan_gap(c11, ~c11, ZP)
    gO, thO, cO = scan_gap(~c00, c00, ZP)
    return dict(th_S=math.degrees(thS), c_S=0.5 * (one_min + zero_max), m_S=0.5 * (one_min - zero_max), one_min=one_min,
                zero_max=zero_max, th_C=thC, c_C=cC, m_C=0.5 * gC, th_O=thO, c_O=cO, m_O=0.5 * gO)


def values(ZD, ZP, ax):
    vS = np.real(ZD * np.exp(-1j * math.radians(ax["th_S"])))
    vC = np.real(ZP * np.exp(-1j * math.radians(ax["th_C"])))
    vO = np.real(ZP * np.exp(-1j * math.radians(ax["th_O"])))
    return vS, vC, vO


def judge(v, ax, tr):
    """v = (vS, vC, vO); tr = (S, C, O) truths. Returns wrong counts, lowest right levels, wrong slot indices."""
    vS, vC, vO = v; S, C, O = tr
    dec = (np.abs(vS) > ax["c_S"], vC > ax["c_C"], vO > ax["c_O"])
    lev = (np.abs(np.abs(vS) - ax["c_S"]) / ax["m_S"] if ax["m_S"] > 0 else np.full(16, np.nan),
           np.abs(vC - ax["c_C"]) / ax["m_C"] if ax["m_C"] > 0 else np.full(16, np.nan),
           np.abs(vO - ax["c_O"]) / ax["m_O"] if ax["m_O"] > 0 else np.full(16, np.nan))
    out = []
    for d, l, t in zip(dec, lev, tr):
        ok = d == (t == 1)
        out.append(dict(wrong=int((~ok).sum()), lowest=(float(l[ok].min()) if ok.any() else None),
                        bad=[int(k) + 1 for k in np.where(~ok)[0]]))
    return out


def load_rows(path):
    d = json.load(open(path))
    rows = {}
    for r in d["rows"]:
        Z = np.array([[complex(*z) for z in zk] for zk in r["Z"]])
        rows.setdefault(r["group"], {}).setdefault((r["kind"], r["row"]), {})[r["arm"]] = dict(r, Zc=Z)
    return d, rows


def ports(A, B, j):
    ZA = A["Zc"][1:17, j]; ZB = B["Zc"][1:17, j]
    return ZA - ZB, ZA + ZB


def make_cell(spec):
    if spec == "G1":
        return P.G1()
    if isinstance(spec, dict) and "stack" in spec:
        d = spec["stack"]
        return P.make_cell("st%g_%g_%g" % tuple(d), d_top=d[0] * 1e-9, d_S=d[1] * 1e-9, d_back=d[2] * 1e-9, frac=P.FRAC0)
    if isinstance(spec, dict) and "st_nm" in spec:
        return P.make_cell("G1fix", d_top=5e-9, d_S=5e-9, d_back=5e-9, frac=P.FRAC0, st_fixed=tuple(spec["st_nm"]))
    raise ValueError(spec)


def slowest(cellspec, J, s, gates="src", s2=None):
    cell = make_cell(cellspec)
    g = P.grid(cell, 240)
    if s2 is None:
        s2 = s if gates == "both" else 0.0
    Hs, K, _, _ = P.profile(g, s, s2)
    return float(np.min(np.sqrt(K * Hs) - J / Hs)) / VF


def tune(nfrow, noisy, nRT, kinds=("th",)):
    """nfrow: dict arm -> row; noisy: list of dict arm -> row. Per read end: axes, spreads, F, wrong counts."""
    A, B = nfrow["A"], nfrow["B"]
    a, b, S, C, O = truth(A["bits"], B["bits"])
    per = []
    for j in range(nRT):
        ZD0, ZP0 = ports(A, B, j)
        ax = axes_from_nf(ZD0, ZP0, a, b)
        v0 = values(ZD0, ZP0, ax)
        j0 = judge(v0, ax, (S, C, O))
        dd = [[], [], []]; w = [0, 0, 0]; low = [[], [], []]
        for nv in noisy:
            ZD, ZP = ports(nv["A"], nv["B"], j)
            v = values(ZD, ZP, ax); jj = judge(v, ax, (S, C, O))
            for i in range(3):
                dd[i] += list(v[i] - v0[i]); w[i] += jj[i]["wrong"]
                if jj[i]["lowest"] is not None: low[i].append(jj[i]["lowest"])
        sp = [float(np.sqrt(np.mean(np.square(x)))) if x else None for x in dd]
        F = [ax[k] / s if s else None for k, s in zip(("m_S", "m_C", "m_O"), sp)]
        per.append(dict(j=j, **ax, spread_S=sp[0], spread_C=sp[1], spread_O=sp[2], F_S=F[0], F_C=F[1], F_O=F[2],
                        Fmin=(min(F[0], F[1]) if F[0] is not None else None),
                        wrong_nf=[x["wrong"] for x in j0], wrong_tune=w, n_tune=16 * len(noisy),
                        lowest_tune=[min(x) if x else None for x in low], v_nf=[x.tolist() for x in v0]))
    if noisy:
        jb = int(np.argmax([p["Fmin"] for p in per]))
    else:
        jb = int(np.argmax([min(p["m_S"], p["m_C"]) for p in per]))
    return per, jb


def test(nfrow, noisy_by_kind, ax, j):
    A, B = nfrow["A"], nfrow["B"]
    a, b, S, C, O = truth(A["bits"], B["bits"])
    ZD0, ZP0 = ports(A, B, j); v0 = values(ZD0, ZP0, ax)
    out = {}
    for kind, sel in noisy_by_kind.items():
        w = [0, 0, 0]; low = [[], [], []]; dd = [[], [], []]; um = 0.0; bad = []
        for key, nv in sel:
            ZD, ZP = ports(nv["A"], nv["B"], j)
            v = values(ZD, ZP, ax); jj = judge(v, ax, (S, C, O))
            for i, nm in enumerate(("SUM", "CARRY", "OR")):
                dd[i] += list(v[i] - v0[i]); w[i] += jj[i]["wrong"]
                if jj[i]["lowest"] is not None: low[i].append(jj[i]["lowest"])
                for k in jj[i]["bad"]:
                    bad.append(dict(row=key[1], slot=k, pair=[int(a[k - 1]), int(b[k - 1])], output=nm,
                                    v=float(v[i][k - 1]), v_nf=float(v0[i][k - 1])))
            um = max(um, nv["A"]["umax"], nv["B"]["umax"])
        out[kind] = dict(rows=len(sel), slots=16 * len(sel), noise=sel[0][1]["A"]["noise"], mult=sel[0][1]["A"]["mult"],
                         wrong_S=w[0], wrong_C=w[1], wrong_O=w[2],
                         lowest_S=min(low[0]) if low[0] else None, lowest_C=min(low[1]) if low[1] else None,
                         lowest_O=min(low[2]) if low[2] else None,
                         spread_S=float(np.sqrt(np.mean(np.square(dd[0])))), spread_C=float(np.sqrt(np.mean(np.square(dd[1])))),
                         spread_O=float(np.sqrt(np.mean(np.square(dd[2])))), umax=um, umax_margin=1 - um / VF, wrong_slots=bad)
    return out


def f(x, n=4):
    return "null" if x is None else ("%.*f" % (n, x))
