# Blind recount of the second code, Part VIII round 1: every count of PLAN8.md Section 2 from the stored arm rows.
# Written from PLAN8.md (Sections 1.2, 1.3, 2), result_schema8.md and second\ROWS8.md alone, before any reader, result
# file or report of the driver was opened. Rule for lost rows: PLAN2.md of Part VII, rule 1.6 (wrong reads are counted
# over the slots read before the loss; lost rows and reads are given beside them).
# Run: PY_VENV -B -X utf8 recount8.py       writes recount8_second.json
import json, math, os, sys, time, platform
os.environ.setdefault("OMP_NUM_THREADS", "2"); os.environ.setdefault("MKL_NUM_THREADS", "2"); os.environ.setdefault("OPENBLAS_NUM_THREADS", "2")
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.optimize import brentq
import rows_in as R

HERE = os.path.dirname(os.path.abspath(__file__))
E = 1                                   # read end 42.864 (index in read_ends)
CS = slice(1, 17)                       # counted slots 1..16
FR = {"85": (0.85, 0.260), "40": (0.40, 0.375)}

SETS = {}
for f in ("85", "40"):
    SETS["R-SG-" + f] = dict(axis="R-SG-" + f, unit=1, parity=True, K=[1, 2, 4, 8, 16, 32, 64], base={"test1": 16, "test2": 8},
                             full={"test1": 64, "test2": 32}, weights="resident", input="sign")
    SETS["R-OO-" + f] = dict(axis="R-OO-" + f, unit=1, parity=False, K=[1, 2, 4, 8, 16, 32, 64], base={"test1": 16, "test2": 8},
                             full={"test1": 64, "test2": 32}, weights="resident", input="on or off")
    SETS["U-" + f] = dict(axis="R-SG-" + f, unit=1, parity=True, K=[1, 2, 4, 8, 16, 32], base={"test1": 8}, full={"test1": 32},
                          weights="resident", input="sign")
    SETS["S-SG-" + f] = dict(axis="S-SG-" + f, unit=1, parity=True, K=[1, 2, 4, 8, 16, 32, 64], base={"test1": 8, "test2": 4},
                             full={"test1": 32, "test2": 16}, weights="swapped", input="sign")
    SETS["B2-SG-" + f] = dict(axis="R-SG-" + f, unit=3, parity=True, K=[1, 2, 4, 8, 16], base={"test1": 8}, full={"test1": 32},
                              weights="resident", input="two bits per slot, signed sizes")
    SETS["B2-OO-" + f] = dict(axis="R-OO-" + f, unit=3, parity=False, K=[1, 2, 4, 8, 16], base={"test1": 4}, full={"test1": 16},
                              weights="resident", input="two bits per slot, sizes from zero")
ORDER = ["R-SG-85", "R-SG-40", "R-OO-85", "R-OO-40", "U-85", "U-40", "S-SG-85", "S-SG-40", "B2-SG-85", "B2-SG-40",
         "B2-OO-85", "B2-OO-40"]
SCALE = {"test1": 1, "test2": 2}


def cx(z):
    return [float(np.real(z)), float(np.imag(z))]


def step_axis(p, end=E):
    """a_X, S, theta, s and the zeros of 1.3 from the noise-free tuning rows of a Part."""
    a, cnt = {}, {}
    for kn, ki in R.KIND.items():
        for lv in "HL":
            m = (p.state[:, :, ki, CS] == lv) & (np.abs(p.g[:, :, ki, CS]) == 1.0)
            vals = p.y[:, :, ki, CS, end][m] / p.g[:, :, ki, CS][m]
            a[kn + lv] = complex(vals.mean())
            cnt[kn + lv] = int(m.sum())
    S = ((a["PH"] + a["NL"]) - (a["PL"] + a["NH"])) / 2
    th, s = float(np.angle(S)), float(abs(S))
    rot = np.exp(-1j * th) / s
    return dict(a=a, counted=cnt, theta=th, s=s, rot=rot,
                zeros={"H": cx((a["PH"] + a["NH"]) * rot), "L": cx((a["PL"] + a["NL"]) * rot)})


def index_sets(n, K):
    """Lists of (group, cell) index arrays, one per read row of K cells. No arm row is used twice in a read."""
    out = []
    if K <= 16:
        for g in range(n):
            for c0 in range(0, 16, K):
                out.append((np.full(K, g), np.arange(c0, c0 + K)))
    else:
        m = K // 16
        for g0 in range(0, (n // m) * m, m):
            out.append((np.repeat(np.arange(g0, g0 + m), 16), np.tile(np.arange(16), m)))
    return out


def reads(p, K, ax, unit, end=E, y=None, groups=None):
    """v, w (in units of a step / unit), c, n of every read of K cells: arrays (read rows, 16 slots); eng: engine of a read row."""
    y = p.y[..., end] if y is None else y
    z = y[:, :, 0, CS] + y[:, :, 1, CS]
    t, q = p.trit[:, :, 0, CS], p.q[:, :, 0, CS]
    n = p.n if groups is None else min(groups, p.n)
    ix = index_sets(n, K)
    if not ix:
        return None
    Z = np.array([z[g, c].sum(0) for g, c in ix]) * ax["rot"]
    c = np.array([(t[g, cc] * q[g, cc]).sum(0) for g, cc in ix])
    nn = np.array([(t[g, cc] != 0).sum(0) for g, cc in ix])
    eng = []
    for g, cc in ix:
        lab = sorted(set(p.engine[np.unique(g)]))
        eng.append(lab[0] if len(lab) == 1 else "mixed")
    first = [(int(g[0]) + 1, int(cc[0]) + 1) for g, cc in ix]
    return dict(v=unit * Z.real, w=unit * Z.imag, c=c, n=nn, eng=np.array(eng), first=first)


def dec_plain(v):
    return np.floor(v + 0.5)


def dec_parity(v, n):
    return n - 2 * np.floor((n - v) / 2 + 0.5)


def tally(r, parity, sel=None):
    """Counts and sizes over the finite reads of r (rows chosen by sel)."""
    v, c, n = r["v"], r["c"], r["n"]
    if sel is not None:
        v, c, n = v[sel], c[sel], n[sel]
    ok = np.isfinite(v)
    e = (v - c)[ok]
    N = int(ok.sum())
    if N == 0:
        return None
    vp, cp, np_ = v[ok], c[ok], n[ok]
    wp = dec_plain(vp) != cp
    out = dict(reads=N, reads_lost=int((~ok).sum()), wrong_plain=int(wp.sum()))
    right = ~wp
    out["lowest_right_plain"] = float(((0.5 - np.abs(e[right])) / 0.5).min()) if right.any() else None
    if parity:
        wq = dec_parity(vp, np_) != cp
        out["wrong_parity"] = int(wq.sum())
        rq = ~wq
        out["lowest_right_parity"] = float((1.0 - np.abs(e[rq])).min()) if rq.any() else None
    else:
        out["wrong_parity"] = None
        out["lowest_right_parity"] = None
    out.update(mean_v_minus_c=float(e.mean()), rms_v_minus_c=float(np.sqrt((e ** 2).mean())),
               largest_abs_v_minus_c=float(np.abs(e).max()), std_v_minus_c=float(e.std()),
               chance_error_of_rms=float(np.sqrt((e ** 2).mean()) / math.sqrt(2 * N)))
    return out


def wrong_list(r, parity, limit=400):
    v, c, n = r["v"], r["c"], r["n"]
    out = []
    ok = np.isfinite(v)
    wp = ok & (dec_plain(np.where(ok, v, 0)) != c)
    wq = ok & (dec_parity(np.where(ok, v, 0), n) != c) if parity else np.zeros_like(wp)
    for i, s in zip(*np.nonzero(wp | wq)):
        out.append(dict(group=r["first"][i][0], first_cell=r["first"][i][1], slot=int(s) + 1, v=round(float(v[i, s]), 6),
                        c=float(c[i, s]), n=int(n[i, s]), plain_wrong=bool(wp[i, s]), parity_wrong=bool(wq[i, s])))
    return out if len(out) <= limit else {"number": len(out), "first": out[:limit]}


def counted_set(D, name, axes):
    d = SETS[name]
    ax, unit, par = axes[d["axis"]], d["unit"], d["parity"]
    f = name.split("-")[-1]
    tune0, tune1 = D.get((name, "tune0")), D.get((name, "tune1"))
    tests = {pt: D[(name, pt)] for pt in ("test1", "test2") if (name, pt) in D}
    sizes = {pt: tests[pt].n for pt in tests}
    size = "full" if all(sizes[pt] == d["full"][pt] for pt in d["full"]) else (
        "base" if all(sizes.get(pt) == d["base"][pt] for pt in d["base"]) else "between")
    out = dict(name=name, friction_ps=FR[f][0], clock=FR[f][1], weights=d["weights"], input=d["input"], size=size,
               groups={"tune0": tune0.n if tune0 else 0, "tune1": tune1.n if tune1 else 0, **sizes},
               axis_from=d["axis"], theta_deg=math.degrees(ax["theta"]), step=ax["s"],
               a={k: cx(v) for k, v in ax["a"].items()}, slots_behind_a=ax["counted"], zeros=ax["zeros"])
    if unit == 3:
        out["unit"] = "third of a step"
    allparts = [p for p in (tune0, tune1, D.get((name, "twin1")), *tests.values()) if p is not None]
    out["arm_rows"] = int(sum(p.n * 32 for p in allparts))
    out["rows_lost"] = int(sum(p.lost.sum() for p in allparts))
    out["rows_lost_by_part"] = {p.part: int(p.lost.sum()) for p in allparts}
    out["slots_lost_by_part"] = {p.part: int(np.isnan(p.y[:, :, :, CS, E].real).sum()) for p in allparts}
    out["rows_by_part_and_engine"] = {p.part: {str(e): int((p.engine == e).sum()) * 32 for e in sorted(set(p.engine))} for p in allparts}
    # seconds per arm row, by engine, over all rows of the set
    sec, cnt = {}, {}
    for p in allparts:
        for h, e in zip(p.head, p.engine):
            for r in h["runs"]:
                k = r.get("rows_of_this_file", r["rows"])
                sec[e] = sec.get(e, 0.0) + r["seconds"] * k / r["rows"]
                cnt[e] = cnt.get(e, 0) + k
    out["seconds_per_arm_row_by_engine"] = {str(e): sec[e] / cnt[e] for e in sorted(sec)}
    if tune0 is not None:
        out["speed_noise_free"], out["density_min_noise_free"] = float(tune0.umax.max()), float(tune0.dmin.min())
        g0 = tune0.g[..., CS] == 0
        if g0.any():
            y0 = np.abs(tune0.y[..., CS, E][g0])
            out["largest_y_at_g_0"] = float(y0.max())
            out["largest_y_at_g_0_in_steps"] = float(y0.max() / ax["s"])
            out["slots_at_g_0"] = int(g0.sum())
        else:
            out["largest_y_at_g_0"] = None
    perK = []
    for K in d["K"]:
        kk = dict(K=K)
        r0 = r1 = None
        if tune0 is not None:
            r0, r1 = reads(tune0, K, ax, unit), reads(tune1, K, ax, unit)
        if r0 is not None:
            dv = r1["v"] - r0["v"]; dw = r1["w"] - r0["w"]; ok = np.isfinite(dv)
            sp = float(np.sqrt((dv[ok] ** 2).mean()))
            kk.update(tuning_reads=int(ok.sum()), spread=sp, spread_across=float(np.sqrt((dw[ok] ** 2).mean())), F_plain=0.5 / sp,
                      F_parity=(1.0 / sp) if par else None)
            t = tally(r0, par)
            kk["noise_free"] = dict(source="tune0", reads=t["reads"], wrong_plain=t["wrong_plain"], wrong_parity=t["wrong_parity"],
                                    largest_abs_v_minus_c=t["largest_abs_v_minus_c"], rms_v_minus_c=t["rms_v_minus_c"], mean_v_minus_c=t["mean_v_minus_c"],
                                    largest_abs_w=float(np.abs(r0["w"]).max()))
        else:
            kk.update(tuning_reads=0, spread=None, F_plain=None, F_parity=None)
        kk["tests"] = []
        for pt in ("test1", "test2"):
            if pt not in tests:
                continue
            p = tests[pt]
            r = reads(p, K, ax, unit)
            if r is None or r["v"].size < 64 and K > 16:
                continue
            t = tally(r, par)
            t = dict(noise_scale=SCALE[pt], groups=(p.n // max(1, K // 16)) * max(1, K // 16), **t,
                     speed_with_noise=float(p.umax.max()), density_min_with_noise=float(p.dmin.min()), rows_lost=int(p.lost.sum()))
            t["by_engine"] = {str(e): tally(r, par, r["eng"] == e) for e in sorted(set(r["eng"]))}
            nb = d["base"][pt]
            rb = reads(p, K, ax, unit, groups=nb)
            t["base_groups_only"] = dict(groups=nb, **tally(rb, par)) if rb is not None else None
            t["wrong_reads"] = wrong_list(r, par)
            clip = np.clip(dec_plain(np.nan_to_num(r["v"])), -K * unit if d["input"] != "on or off" else -K, K * unit)
            t["wrong_plain_if_clipped_to_range"] = int(((clip != r["c"]) & np.isfinite(r["v"])).sum())
            kk["tests"].append(t)
        tw = D.get((name, "twin1"))
        if tw is not None:
            r = reads(tw, K, ax, unit)
            if r is not None:
                t = tally(r, par)
                kk["noise_free_twins"] = dict(source="twin1", reads=t["reads"], wrong_plain=t["wrong_plain"], wrong_parity=t["wrong_parity"],
                                              largest_abs_v_minus_c=t["largest_abs_v_minus_c"], rms_v_minus_c=t["rms_v_minus_c"])
        perK.append(kk)
    # works (PLAN8, end of the table of Section 2)
    col = "wrong_parity" if par else "wrong_plain"
    for kk in perK:
        nf = [kk[x][col] for x in ("noise_free", "noise_free_twins") if x in kk]
        t1 = [t for t in kk["tests"] if t["noise_scale"] == 1]
        if name.startswith("U-") or not nf or not t1:
            kk["works"] = None
        else:
            lost1 = sum(int(p.lost.sum()) for p in (tune0, tune1, tests["test1"]))
            kk["works"] = bool(sum(nf) == 0 and t1[0][col] == 0 and lost1 == 0)
    out["per_K"] = perK
    return out


# ------------------------------------------------------------------ T0
def held_axis(f):
    """Step and axis from T0's own held rows: a_X = mean of y / g over the slots 1 to 3 of the rows with g = +1 and g = -1."""
    b = {}
    for r in R.raw_many("t0_held_%s_*.json" % f):
        b.setdefault(r["state"], []).extend(complex(*r["y"][k][E]) / r["g"][k] for k in (1, 2, 3))
    a = {X: complex(np.mean(v)) for X, v in b.items()}
    S = ((a["PH"] + a["NL"]) - (a["PL"] + a["NH"])) / 2
    th, s = float(np.angle(S)), float(abs(S))
    rot = np.exp(-1j * th) / s
    return dict(a=a, counted={X: len(v) for X, v in b.items()}, theta=th, s=s, rot=rot,
                zeros={"H": cx((a["PH"] + a["NH"]) * rot), "L": cx((a["PL"] + a["NL"]) * rot)})


def t0(f, ax, source):
    fr, clock = FR[f]
    rot, s = ax["rot"], ax["s"]
    H = {}
    held = R.raw_many("t0_held_%s_*.json" % f)
    for r in held:
        H[(r["state"], r["g"][3])] = np.array([complex(*r["y"][k][E]) for k in range(4)])
    out = dict(friction_ps=fr, clock=clock, step_and_axis_from=source, step=s, theta_deg=math.degrees(ax["theta"]),
               a={k: cx(v) for k, v in ax["a"].items()}, zeros=ax["zeros"])
    out["mirror"] = {lv: float(max(abs(H[("N" + lv, 1.0)][k] + H[("P" + lv, 1.0)][k]) for k in (1, 2, 3)) / s) for lv in "HL"}
    out["mirror_g_minus"] = {lv: float(max(abs(H[("N" + lv, -1.0)][k] + H[("P" + lv, -1.0)][k]) for k in (1, 2, 3)) / s) for lv in "HL"}
    # histories: slot 0 has g = 1; slots 1..3 are the three slots of the history; the third is slot 3
    his = {}
    for r in R.raw_many("t0_history_%s_*.json" % f):
        y3, g3 = complex(*r["y"][3][E]), r["g"][3]
        ref = 0.0 if g3 == 0 else H[(r["state"], g3)][3]
        dz = (y3 - ref) * rot
        h = his.setdefault(r["code"], dict(rows=0, hist=set(), al=[], ac=[]))
        h["rows"] += 1; h["hist"].add((r["state"], tuple(r["g"][1:]))); h["al"].append(abs(dz.real)); h["ac"].append(abs(dz.imag))
    out["histories"] = {c: dict(rows=h["rows"], different=len(h["hist"]), largest_along=float(max(h["al"])), largest_across=float(max(h["ac"])))
                        for c, h in his.items()}
    # a weight that changes: arm rows held at 'before' for slots 0..2 and at 'state' in slot 3
    CH = {}
    for r in R.raw_many("t0_change_%s_*.json" % f):
        CH[(r["before"], r["state"], r["g"][3])] = complex(*r["y"][3][E]) - H[(r["state"], r["g"][3])][3]
    cellst = {"+1": ("H", "L"), "-1": ("L", "H"), "0 zero-high": ("H", "H"), "0 zero-low": ("L", "L")}
    out["weight_change"] = {}
    for g, nm in ((1.0, "g_plus"), (-1.0, "g_minus")):
        al, ac, pairs = [], [], 0
        for b in cellst:
            for a in cellst:
                dz = 0.0
                for i, kd in enumerate("PN"):
                    if cellst[b][i] != cellst[a][i]:
                        dz += CH[(kd + cellst[b][i], kd + cellst[a][i], g)]
                dz = dz * rot
                al.append(abs(dz.real)); ac.append(abs(dz.imag)); pairs += 1
        out["weight_change"][nm] = dict(largest_along=float(max(al)), largest_across=float(max(ac)), pairs_of_cell_states=pairs)
    # clock sizes: a +1 cell held (P at H, N at L)
    T = {}
    for r in R.raw_many("t0_size_%s_*.json" % f):
        T[(r["state"], round(r["g"][3], 6))] = np.array([complex(*r["y"][k][E]) for k in range(4)])
    gs = sorted({k[1] for k in T})
    def table(slot):
        z = [((T[("PH", g)][slot] + T[("NL", g)][slot]).mean() if isinstance(slot, slice) else T[("PH", g)][slot] + T[("NL", g)][slot]) * rot for g in gs]
        return np.array(z)
    z3, zm = table(3), table(slice(1, 4))
    zmin = np.array([(T[("PL", g)][3] + T[("NH", g)][3]) * rot for g in gs])
    zh = np.array([(T[("PH", g)][3] + T[("NH", g)][3]) * rot for g in gs]); zl = np.array([(T[("PL", g)][3] + T[("NL", g)][3]) * rot for g in gs])
    out["clock_sizes"] = dict(sizes=len(gs), g=gs, u=[float(x) for x in z3.real], w=[float(x) for x in z3.imag], slot="slot 3 (third counted slot)",
                              u_mean_of_three_slots=[float(x) for x in zm.real], w_mean_of_three_slots=[float(x) for x in zm.imag],
                              minus_cell_against_plus_cell_largest=float(np.abs(z3 + zmin).max()),
                              zero_cells_largest=float(max(np.abs(zh).max(), np.abs(zl).max())))
    rnd = {}
    for r in R.raw_many("t0_random_%s_*.json" % f):
        rnd[r["state"]] = r
    gr = rnd["PH"]["g"]
    same = all(rnd[X]["g"] == gr for X in rnd)
    dal, dac = [], []
    for k in range(1, 17):
        zz = (complex(*rnd["PH"]["y"][k][E]) + complex(*rnd["NL"]["y"][k][E])) * rot
        i = gs.index(round(gr[k], 6))
        dal.append(abs(zz.real - z3[i].real)); dac.append(abs(zz.imag - z3[i].imag))
    out["clock_sizes"].update(changing_sizes=gr, changing_same_sizes_in_all_states=same, changing_largest_difference=float(max(dal)),
                              changing_largest_difference_across=float(max(dac)))
    pu = PchipInterpolator(gs, z3.real); pg = PchipInterpolator(z3.real, gs)
    out["clock_sizes"].update(monotone=bool(np.all(np.diff(z3.real) > 0)),
                              g_1_from_g_of_u=float(pg(1 / 3)), g_2_from_g_of_u=float(pg(2 / 3)),
                              g_1_from_u_of_g=float(brentq(lambda x: pu(x) - 1 / 3, 0, 1)), g_2_from_u_of_g=float(brentq(lambda x: pu(x) - 2 / 3, 0, 1)),
                              u_at_one_third=float(pu(1 / 3)), u_at_two_thirds=float(pu(2 / 3)))
    # inner gate alone
    I = {}
    for r in R.raw_many("t0_inner_%s_*.json" % f):
        I[(r["outer_level"], r["state"])] = np.array([complex(*r["y"][k][E]) for k in range(4)])
        assert set(r["outer"]) == {r["outer_level"]} and set(r["inner"]) == {1.0 if r["state"][1] == "H" else -0.2}
    out["inner_only"] = []
    for lv in sorted({k[0] for k in I}):
        b = {X: I[(lv, X)][1:].mean() for X in ("PH", "PL", "NH", "NL")}
        S = ((b["PH"] + b["NL"]) - (b["PL"] + b["NH"])) / 2
        out["inner_only"].append(dict(outer_level=lv, step_fraction=float(abs(S) / s), angle_deg=math.degrees(float(np.angle(S * np.exp(-1j * ax["theta"])))),
                                      zeros={"H": cx((b["PH"] + b["NH"]) * rot), "L": cx((b["PL"] + b["NL"]) * rot)},
                                      arm_swing=float(abs(b["PH"] - b["PL"]) / s)))
    allr = [r for pat in ("held", "history", "change", "size", "random", "inner") for r in R.raw_many("t0_%s_%s_*.json" % (pat, f))]
    out["rows"] = len(allr)
    out["speed"] = float(max(r["umax"] for r in allr)); out["density_min"] = float(min(r["density_min"] for r in allr))
    out["speed_held"] = float(max(r["umax"] for r in held)); out["density_min_held"] = float(min(r["density_min"] for r in held))
    out["rows_lost"] = int(sum(bool(r["lost"]) for r in allr))
    return out, dict(g=gs, u=z3.real, pu=pu)


# ------------------------------------------------------------------ U
def u_part(D, axes):
    tab, Y = [], {}
    for f in ("85", "40"):
        for r in R.raw_many("u_table_%s_*.json" % f):
            y = complex(*r["y"][3][E])
            key = (f, r["kind"], r["states"][3], round(r["eps"], 6), r["g"][3])
            assert key not in Y
            Y[key] = y
            tab.append(dict(friction_ps=FR[f][0], kind=r["kind"], level_set=r["states"][3], eps=r["eps"], g=r["g"][3], y=cx(y), speed=r["umax"],
                            density_min=r["density_min"], lost=bool(r["lost"])))
    EPS = [-0.02, -0.01, 0.0, 0.01, 0.02]
    trits = {"+1": ("H", "L"), "-1": ("L", "H"), "0 zero-high": ("H", "H"), "0 zero-low": ("L", "L")}
    cells = []
    for f in ("85", "40"):
        rot = axes["R-SG-" + f]["rot"]
        for g in (1.0, -1.0):
            for tn, (lp, ln) in trits.items():
                nom = (Y[(f, "P", lp, 0.0, g)] + Y[(f, "N", ln, 0.0, g)]) * rot
                for ep in EPS:
                    for en in EPS:
                        z = (Y[(f, "P", lp, ep, g)] + Y[(f, "N", ln, en, g)]) * rot
                        cells.append(dict(friction_ps=FR[f][0], eps_P=ep, eps_N=en, trit=tn, g=int(g), v=float(z.real), w=float(z.imag),
                                          dv=float((z - nom).real), dw=float((z - nom).imag)))
    # trims
    trim = []
    for f in ("85", "40"):
        rot = axes["R-SG-" + f]["rot"]
        for ep in (-0.02, -0.01, 0.01, 0.02):
            pts = {"H": [], "L": []}
            last = {}
            for stage in (1, 2, 3):
                for r in R.raw_many("u_trim%d_%s_eps%+03d_*.json" % (stage, f, round(ep * 1000))):
                    lv = r["states"][3]
                    inner0 = 1.0 if lv == "H" else -0.2
                    assert r["kind"] == "P" and abs(r["eps"] - ep) < 1e-12 and max(abs(x - (inner0 + r["d"])) for x in r["inner"]) < 1e-12
                    y = complex(*r["y"][3][E])
                    if r["g"][3] == 1.0:
                        v0 = (y + Y[(f, "N", lv, 0.0, 1.0)]) * rot
                        pts[lv].append((r["d"], v0.real, v0.imag, r["umax"], r["density_min"], y, stage))
                    if stage == 3:
                        last[(lv, r["g"][3])] = r
            for lv, zn in (("H", "zero-high"), ("L", "zero-low")):
                P = sorted(pts[lv], key=lambda x: (x[0], x[6]))
                dd, vv = [], []
                for x in P:
                    if dd and abs(x[0] - dd[-1]) < 1e-9:
                        continue
                    dd.append(x[0]); vv.append(x[1])
                dd, vv = np.array(dd), np.array(vv)
                sign = np.nonzero(np.sign(vv[:-1]) != np.sign(vv[1:]))[0]
                e = dict(friction_ps=FR[f][0], eps_P=ep, zero=zn, points=len(P), v_at_the_ends_of_the_range=[float(vv[0]), float(vv[-1])],
                         range_run=[float(dd[0]), float(dd[-1])], sign_changes=len(sign))
                v_untrim = (Y[(f, "P", lv, ep, 1.0)] + Y[(f, "N", lv, 0.0, 1.0)]) * rot
                e["v_untrimmed"], e["w_untrimmed"] = float(v_untrim.real), float(v_untrim.imag)
                fin = [x for x in P if x[6] == 3]
                if len(sign) == 0:
                    e.update(d=None, w_left=None, speed=None, density_min=None, v_plus_cell=None, v_minus_cell=None,
                             smallest_abs_v_in_range=float(np.abs(vv).min()), d_there=float(dd[np.abs(vv).argmin()]))
                else:
                    first = np.array([(x[0], x[1]) for x in P if x[6] == 1])     # from the 11 points of the first scan alone
                    ip1 = PchipInterpolator(first[:, 0], first[:, 1])
                    keep = [j for j in range(len(dd)) if not any(abs(dd[j] - x[0]) < 1e-9 for x in fin)]
                    ip = PchipInterpolator(dd[keep], vv[keep])                 # without the driver's last point
                    fine = np.linspace(-0.25, 0.25, 5001)
                    def zeros(q):
                        w = q(fine); j = np.nonzero(np.sign(w[:-1]) * np.sign(w[1:]) < 0)[0]
                        return [float(brentq(lambda x: float(q(x)), fine[i], fine[i + 1])) for i in j]
                    e["all_zeros_in_range"] = zeros(ip)
                    e["d_by_my_interpolation"] = min(e["all_zeros_in_range"], key=abs)
                    e["d_from_the_first_scan_alone"] = min(zeros(ip1), key=abs)
                    x = fin[0]
                    e.update(d=float(x[0]), v_left=float(x[1]), w_left=float(x[2]), speed=float(x[3]), density_min=float(x[4]))
                    # +1 cell: P at H trimmed + N at L; -1 cell: P at L trimmed + N at H (each with the trim of its own level set)
                    if lv == "H":
                        z = (x[5] + Y[(f, "N", "L", 0.0, 1.0)]) * rot
                        e["v_plus_cell"], e["w_plus_cell"], e["v_minus_cell"] = float(z.real), float(z.imag), None
                    else:
                        z = (x[5] + Y[(f, "N", "H", 0.0, 1.0)]) * rot
                        e["v_minus_cell"], e["w_minus_cell"], e["v_plus_cell"] = float(z.real), float(z.imag), None
                    r = last.get((lv, -1.0))
                    if r is not None:
                        ym = complex(*r["y"][3][E])
                        e["v_left_g_minus"] = float(((ym + Y[(f, "N", lv, 0.0, -1.0)]) * rot).real)
                trim.append(e)
    # counted rows: noise-free reads built from the table
    counted = []
    for f in ("85", "40"):
        name = "U-" + f
        p = D[(name, "test1")]
        ax = axes["R-SG-" + f]
        s = counted_set(D, name, axes)
        yt = np.zeros((p.n, 16, 2, 17), complex)
        for gi in range(p.n):
            for c in range(16):
                for kn, ki in R.KIND.items():
                    for k in range(17):
                        yt[gi, c, ki, k] = Y[(f, kn, str(p.state[gi, c, ki, k]), round(float(p.eps[gi, c, ki]), 6), float(p.g[gi, c, ki, k]))]
        for kk in s["per_K"]:
            K = kk["K"]
            r0 = reads(p, K, ax, 1, y=yt)
            t = tally(r0, True)
            kk["noise_free"] = dict(source="table of 2.3 (a)", **t)
            r1 = reads(p, K, ax, 1)
            dv = r1["v"] - r0["v"]; ok = np.isfinite(dv)
            kk["spread_against_table"] = float(np.sqrt((dv[ok] ** 2).mean()))
            rb = reads(p, K, ax, 1, y=yt, groups=SETS[name]["base"]["test1"])
            kk["noise_free"]["base_groups_only"] = tally(rb, True) if rb is not None else None
            kk["noise_free"]["wrong_reads"] = wrong_list(r0, True, 60)
            t1 = kk["tests"][0]
            kk["works"] = bool(t["wrong_parity"] == 0 and t1["wrong_parity"] == 0 and p.lost.sum() == 0)
        s["eps_drawn"] = {"%+.2f" % e: int((np.abs(p.eps - e) < 1e-9).sum()) for e in EPS}
        counted.append(s)
    return dict(table=tab, cells=cells, trim=trim, counted=counted)


# ------------------------------------------------------------------ A8
def a8(D, f, axes):
    name = "A8-" + f
    ax = axes["R-SG-" + f]
    p1, p0 = D[(name, "test1")], D[(name, "twin1")]
    same = bool(np.array_equal(p1.g, p0.g) and np.array_equal(p1.trit, p0.trit) and np.array_equal(p1.state, p0.state) and np.array_equal(p1.q, p0.q))
    out = dict(name=name, friction_ps=FR[f][0], clock=FR[f][1], weights="resident", input="one slot per activation, not rounded",
               size="full" if p1.n == 16 else "base", groups=p1.n, axis_from="R-SG-" + f, step=ax["s"], theta_deg=math.degrees(ax["theta"]),
               twins_have_the_same_inputs=same, arm_rows=(p1.n + p0.n) * 32, rows_lost=int(p1.lost.sum() + p0.lost.sum()),
               speed_noise_free=float(p0.umax.max()), density_min_noise_free=float(p0.dmin.min()), speed_with_noise=float(p1.umax.max()),
               density_min_with_noise=float(p1.dmin.min()), per_K=[])

    def one(K, groups=None):
        r1, r0 = reads(p1, K, ax, 1, groups=groups), reads(p0, K, ax, 1, groups=groups)
        e1, e0, c = r1["v"] - r1["c"], r0["v"] - r0["c"], r1["c"]
        m = lambda x: float((x ** 2).mean())
        return dict(K=K, reads=int(e1.size), rms_sum=math.sqrt(m(c)), rms_e_noise_free=math.sqrt(m(e0)), rms_e_with_noise=math.sqrt(m(e1)),
                    ratio_dB_noise_free=10 * math.log10(m(c) / m(e0)), ratio_dB_with_noise=10 * math.log10(m(c) / m(e1)),
                    mean_e_noise_free=float(e0.mean()), mean_e_with_noise=float(e1.mean()), largest_abs_e_noise_free=float(np.abs(e0).max()),
                    largest_abs_e_with_noise=float(np.abs(e1).max()), rms_of_noise_alone=math.sqrt(m(r1["v"] - r0["v"])),
                    chance_error_dB=float(10 / math.log(10) * math.sqrt(2 / e1.size) * math.sqrt(2)))
    for K in (1, 2, 4, 8, 16, 32, 64):
        o = one(K)
        if K in (16, 64):
            o["base_groups_only"] = one(K, 4)
        o["in_the_plan"] = K in (16, 64)
        out["per_K"].append(o)
    return out


def without_table(D, name, tab):
    """B2 rows with g = |d| / 3 in place of the table, by arithmetic from the table: 3 v' = 3 sum t sign(d) u(|d| / 3)."""
    d = SETS[name]
    out = {}
    u = {0: 0.0, 1: float(tab["pu"](1 / 3)), 2: float(tab["pu"](2 / 3)), 3: 1.0}
    out["u_of_sizes"] = [u[1], u[2], u[3]]
    for part in ("tune0", "test1"):
        p = D[(name, part)]
        lst = []
        for K in d["K"]:
            ix = index_sets(p.n, K)
            q = p.q[:, :, 0, CS]; t = p.trit[:, :, 0, CS]
            uu = np.vectorize(lambda x: math.copysign(u[int(abs(x))], x) if x else 0.0)(q)
            v = np.array([3 * (t[g, c] * uu[g, c]).sum(0) for g, c in ix])
            c_ = np.array([(t[g, c] * q[g, c]).sum(0) for g, c in ix]); n = np.array([(t[g, c] != 0).sum(0) for g, c in ix])
            wp = int((dec_plain(v) != c_).sum()); wq = int((dec_parity(v, n) != c_).sum()) if d["parity"] else None
            lst.append(dict(K=K, reads=int(v.size), largest_error_thirds=float(np.abs(v - c_).max()), wrong_plain=wp, wrong_parity=wq))
        out[part] = lst
    return out


def other_ends(D):
    """The same axis rule and counts at the two other stored read ends (reported beside the plan's read end 42.864)."""
    out = {}
    for name in ("R-SG-85", "R-SG-40", "R-OO-85", "R-OO-40", "S-SG-85", "S-SG-40"):
        d = SETS[name]
        out[name] = []
        for e in (0, 1, 2):
            ax = step_axis(D[(name, "tune0")], e)
            row = dict(read_end=R.ENDS[e], step=ax["s"], theta_deg=math.degrees(ax["theta"]), zeros=ax["zeros"], per_K=[])
            for K in (1, 4, 16, 64):
                r0, r1 = reads(D[(name, "tune0")], K, ax, 1, e), reads(D[(name, "tune1")], K, ax, 1, e)
                o = dict(K=K)
                if r0 is not None:
                    dv = r1["v"] - r0["v"]; o["spread"] = float(np.sqrt((dv ** 2).mean())); o["F_plain"] = 0.5 / o["spread"]
                    o["noise_free_largest"] = float(np.abs(r0["v"] - r0["c"]).max())
                t = tally(reads(D[(name, "test1")], K, ax, 1, e), d["parity"])
                o.update(reads=t["reads"], wrong_plain=t["wrong_plain"], wrong_parity=t["wrong_parity"], rms_v_minus_c=t["rms_v_minus_c"],
                         mean_v_minus_c=t["mean_v_minus_c"])
                row["per_K"].append(o)
            out[name].append(row)
    return out


def clean(o):
    if isinstance(o, dict):
        return {str(k): clean(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [clean(v) for v in o]
    if isinstance(o, (np.floating, float)):
        x = float(o)
        return x if math.isfinite(x) else None
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, (np.bool_,)):
        return bool(o)
    if isinstance(o, (str, int, bool)) or o is None:
        return o
    raise TypeError(type(o))


def main(outname="recount8_second.json"):
    import scipy
    t00 = time.time()
    D = R.load_all()
    axes = {n: step_axis(D[(n, "tune0")]) for n in ("R-SG-85", "R-SG-40", "R-OO-85", "R-OO-40", "S-SG-85", "S-SG-40")}
    T, tabs = [], {}
    for f in ("85", "40"):
        o, _ = t0(f, held_axis(f), "T0's own held rows (g = +1 and -1, slots 1 to 3)")
        o2, tabs[f] = t0(f, axes["R-SG-" + f], "noise-free tuning rows of R-SG-" + f)
        o["with_the_axis_of_R_SG"] = o2
        T.append(o)
    U = u_part(D, axes)
    sets = []
    for n in ORDER:
        if n.startswith("U-"):
            continue
        s = counted_set(D, n, axes)
        if n.startswith("B2"):
            f = n.split("-")[-1]
            p = D[(n, "test1")]
            sizes = sorted({round(abs(float(x)), 15) for x in np.unique(p.g)})
            s["clock_sizes_used"] = sizes
            s["g_1"], s["g_2"] = [x for x in sizes if 0 < x < 0.4][0], ([x for x in sizes if 0.4 < x < 0.99] or [None])[0]
            s["without_table"] = without_table(D, n, tabs[f])
        sets.append(s)
    for f in ("85", "40"):
        sets.append(a8(D, f, axes))
    out = dict(code="second", made_by="recount", what="Blind recount of the stored arm rows of the second code, from the plan alone",
               time=time.strftime("%Y-%m-%d %H:%M:%S"), python=platform.python_version(), libraries=dict(numpy=np.__version__, scipy=scipy.__version__),
               device="processor (counting only; no arm row was run)", read_end=42.864, tests=[], T0=T, sets=sets, U=U, other_read_ends=other_ends(D),
               arm_rows=int(sum(p.n * 32 for p in D.values())), files=int(sum(p.n for p in D.values())))
    out = clean(out)
    path = os.path.join(HERE, outname)
    with open(path, "w", encoding="utf8", newline="\n") as fo:
        json.dump(out, fo, indent=1, allow_nan=False)
    print("written", path, "seconds %.1f" % (time.time() - t00), "sha256", R.sha(path))
    return out


if __name__ == "__main__":
    main(*(sys.argv[1:] or ["recount8_second.json"]))
