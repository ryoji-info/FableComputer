# -*- coding: utf-8 -*-
"""Lane B (Part VI's second code), Part VII model work, round 2, stage A: the half-adder sets of PLAN2.md, sections 1.6 and 3.

usage (through with_gpu.py, one hold of the card; a step that would end after the limit is not begun):
    drive3.py go <limit in s> <step> ...
        tune:<set>[:<clock>,...]   noise-free pair and 8 pairs with thermal noise per clock (clocks of the set and its nominal clock, or the ones named)
        freeze:<set>               rule 9; writes rows\\choice_<set>.json (clock, read end, axes, thresholds; the same for the nominal clock) before any test row of the set
        test:<set>[:1|2]           64 pairs at noise scale 1 and 64 at scale 2 at the chosen and at the nominal clock
        less:<set>                 step 4b (scale 0.5) at a clock where scale 1 shows a wrong output
        r1noise:<set>              64 pairs at scale 1 at the nominal clock with round 1's noise (not smoothed)
        kappa1:<set>               kappa = 1 at the nominal clock: noise-free pair, 64 pairs at scale 1 (read with axes of its own noise-free pair and with the frozen ones)
        fine:<set>[:1|2]           T9: twice the cells, half the time step, nominal clock: noise-free pair, 8 tuning pairs, 64 test pairs
        bridge:<set>               noise-free pair at the nominal clock with one change of the model at a time
without the card:
    drive3.py read                 everything stored -> result_second.json, held_second.json, logs\\tables.md
    drive3.py sets                 prints the sets as the program sees them (arms, clocks, seeds)
    drive3.py check                the reader against round 1's stored rows and results; all seeds
Layout of the row files: ROWS.md."""
import glob, hashlib, json, math, os, sys, time
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); MODEL2 = os.path.dirname(HERE); OUT = os.path.join(HERE, "rows")
PV = json.load(open(os.path.join(MODEL2, "common", "plan2_values.json"), encoding="utf-8")); DESIGN = os.path.join(MODEL2, "design", "design_choice2.json")
RT = [38.864, 42.864, 46.864, 50.864, 54.864]; NSLOT = 17; W1 = 0.686; UMAX, HMIN = PV["rules"]["speed_noise_free_at_most"], PV["rules"]["density_noise_free_at_least"]
A_BITS = np.array([0, 0, 0, 0, 1, 0, 1, 0, 0, 1, 0, 1, 1, 1, 1, 1, 0]); B_BITS = np.array([0, 0, 1, 0, 0, 0, 1, 1, 1, 0, 1, 1, 0, 0, 1, 1, 0]); BITS = dict(A=A_BITS, B=B_BITS)       # Part VI, Appendix C; slot 0 = warm-up
a_, b_ = A_BITS[1:], B_BITS[1:]; M10 = (a_ == 1) & (b_ == 0); MNE = a_ != b_; MEQ = a_ == b_; M11 = (a_ == 1) & (b_ == 1); MANY = ~((a_ == 0) & (b_ == 0)); TRUE = (MNE, M11, MANY); OUTPUTS = ("SUM", "CARRY", "OR")
READS = ("Z", "Z_plan", "Z_part6")                                          # Z: the read of PLAN2.md, 1.5 (it decides); Z_plan: round 1's main read; Z_part6: Part VI's y
NUM = {n: i for i, n in enumerate(("M220-M-85", "MC2-M-85", "M220-G-85", "MC2-G-85", "A85-G-85", "A40-G-40", "MC2-G-40", "A85-G-40"))}
KIND = {("tune", 1): 0, ("test", 1): 1, ("test", 2): 2, ("less", 0.5): 3, ("r1noise", 1): 4, ("kappa1", 1): 5, ("finetune", 1): 6, ("finetest", 1): 7, ("finetest", 2): 8}
PAIRS = {k: 8 if "tune" in k[0] else 64 for k in KIND}
say = lambda *a: print(time.strftime("[%H:%M:%S]"), *a, flush=True)
load = lambda *p: json.load(open(os.path.join(*p), encoding="utf-8"))
sha = lambda f: hashlib.sha256(open(f, "rb").read()).hexdigest()
three = lambda v: dict(zip(OUTPUTS, [None if x is None or (isinstance(x, float) and not math.isfinite(x)) else x for x in v]))


# ================================================================ arms and sets
def design_file():
    """design_choice2.json, if it is there and READY"""
    if os.path.exists(DESIGN):
        d = load(DESIGN)
        if str(d.get("status", "")).upper().startswith("READY"):
            return d
    return None


def arm_of(d):
    """an arm of plan2_values.json or of design_choice2.json in the terms of this program"""
    L = d["lengths_nm"]; lv = d["levels"]; c = d["contact"]; k = d.get("clock") or d.get("clock_electrodes"); e = k.get("electrodes", k) if isinstance(k, dict) else None
    st = tuple(L[x] for x in ("inner_S", "gap", "outer_S")) if isinstance(L, dict) else tuple(L)
    return dict(lengths=[float(x) for x in st], gc=float(c["g_c"]), lc=float(c["l_c_nm"]), levels={g: [float(lv["bit0"].get(g, 0.0)), float(lv["bit1"].get(g, 0.0))] for g in ("Si", "SoL", "SoR")}, clock={x: float(v) for x, v in (e or {"TL": -1.0, "TR": 1.0}).items()}, form=(k or {}).get("form", "V") if isinstance(k, dict) else "V")


def sets():
    """{name: set}; sets whose arm or clocks need the design file are left out until it is there"""
    D = design_file(); out = {}; arms = {n: arm_of(PV["arms"][n]) for n in ("M220", "MC2")}; extra = os.path.join(HERE, "design_in_my_terms.json"); X = load(extra) if os.path.exists(extra) else {}
    for n, v in X.get("arms", {}).items():
        arms[n] = v
    for s in PV["sets_stage_A"]:
        x = X.get("sets", {}).get(s["name"], {}); clocks = x.get("clocks") or (s["clocks"] if isinstance(s["clocks"], list) else None); nominal = x.get("nominal", s["nominal"] if not isinstance(s["nominal"], str) else None)
        if s["arm"] not in arms or not clocks:
            continue
        out[s["name"]] = dict(name=s["name"], S=NUM[s["name"]], arm=s["arm"], law=s["law"], friction=s["friction"], friction_ps=PV["friction_times"][s["friction"]]["ps"], tau=PV["friction_times"][s["friction"]]["tau"], clocks=[float(c) for c in clocks], nominal=None if nominal is None else float(nominal), kappa=0.45, **{k: arms[s["arm"]][k] for k in ("lengths", "gc", "lc", "levels", "clock", "form")})
    f = os.path.join(HERE, "sets_extra.json")                               # further sets, also quarter cells with a drift or a series contact (stage B): {name: all fields of a set}, see HANDOVER.md
    for n, x in (load(f).items() if os.path.exists(f) else ()):
        assert x["S"] not in {y["S"] for y in out.values()} and x["S"] > 7; out[n] = dict(dict(name=n, kappa=0.45, gc=0.0, lc=0.0), **x)
    return out


def all_clocks(st):
    """the clocks of the list, and the nominal clock if it is not one of them (index 50 in the seeds)"""
    return st["clocks"] + ([st["nominal"]] if st["nominal"] is not None and st["nominal"] not in st["clocks"] else [])


def seed(st, what, scale, clock, pair, arm):
    i = st["clocks"].index(clock) if clock in st["clocks"] else 50; return 5000000000 + 20000000 * st["S"] + 1000000 * KIND[what, scale] + 10000 * i + 10 * pair + "AB".index(arm)


def rows_of(st, what, scale, clock):
    if scale == 0:
        return [dict(set=st["name"], what=what, clock=clock, scale=0, pair=0, arm=a, seed=None, W_um=None) for a in "AB"]
    return [dict(set=st["name"], what=what, clock=clock, scale=scale, pair=p, arm=a, seed=seed(st, what, scale, clock, p, a), W_um=W1 / scale ** 2) for p in range(PAIRS[what, scale]) for a in "AB"]


key = lambda r: (r["set"], r["what"], r["clock"], r["scale"], r["pair"], r["arm"])
MODEL = dict(k_edge=10.0, kappa=0.45, carry=True, sigma=15.0, cells=1, m=None)                                # the model of round 2
VARIANT = dict(tune={}, test={}, less={}, r1noise=dict(sigma=0.0), kappa1=dict(kappa=1.0), finetune=dict(cells=2, m=3502), finetest=dict(cells=2, m=3502),
               bridge0=dict(k_edge=0.0, kappa=0.0, carry=False, sigma=0.0), bridge1=dict(kappa=0.0, carry=False), bridge2={}, bridge3=dict(kappa=1.0))
BRIDGE = (("bridge0", "round 1's model"), ("bridge1", "+ 10-nm edge of K"), ("bridge2", "+ contact of 1.2, kappa 0.45"), ("bridge3", "+ kappa 1"))


# ================================================================ one batch on the card
def pack(z):
    """complex array -> nested lists [re, im], 12 decimals; what is not finite -> null"""
    if z.ndim == 0:
        return [round(float(z.real), 12), round(float(z.imag), 12)] if np.isfinite(z) else [None, None]
    return [pack(x) for x in z]


def batch(name, rows, S):
    """runs the rows (one arm, law, friction may differ from row to row) and stores them; returns the file"""
    import torch
    torch.set_num_threads(2); torch.set_grad_enabled(False)
    import cell3 as C, cell3_gpu as G
    out = [None] * len(rows); info = []; groups = {}; t00 = time.time()
    for i, r in enumerate(rows):
        st = S[r["set"]]; v = dict(MODEL, **VARIANT[r["what"]]); groups.setdefault((tuple(st["lengths"]), st["law"], v["k_edge"], v["sigma"], v["cells"], v["m"], st.get("kind", "mirror"), tuple(st.get("stack", (5, 5, 5)))), []).append(i)
    for (lengths, law, ke, sg, ce, m, kind, stack), idx in groups.items():
        n = C.cells_for(lengths, kind) * ce; g = getattr(C, kind)(n, lengths, k_edge=ke, stack=stack); R = []
        for i in idx:
            r = rows[i]; st = S[r["set"]]; v = dict(MODEL, **VARIANT[r["what"]]); bits = BITS[r["arm"]]
            R.append(C.row({k: [x[b] for b in bits] for k, x in st["levels"].items()}, [(e, 1, s * r["clock"]) for e, s in st["clock"].items()], st["form"], law=law, tau=st["tau"], J=st.get("J", 0.0), R=st.get("R", 0.0), gc=st["gc"], lc=st["lc"], kappa=v["kappa"], carry=v["carry"], W=r["W_um"], seed=r["seed"], sigma=sg))
        k = G.Kernel3(g, R, m=m); o = k.run(NSLOT * C.SLOT + 1.0, C.log); z = C.reads(o, k.T, NSLOT); tl = C.lost_at(o); um, lo = C.extremes(o, tl); slot = np.minimum(((o["t"] - 0.5 * C.BLK * o["dt"]) // C.SLOT).astype(int), NSLOT)
        ums = np.stack([np.nanmax(o["umax"][slot == s], 0) for s in range(NSLOT)], 1); los = np.stack([np.nanmin(o["low"][slot == s], 0) for s in range(NSLOT)], 1)
        z2 = np.full(z["y"].shape[:3], np.nan, complex)                     # even part of the two ends at 2 THz (read of 1.5)
        for q in range(NSLOT):
            for e, x in enumerate(RT):
                p = C.phasor(o, k.T, "y", q * C.SLOT + x - C.T0, q * C.SLOT + x, q, 2); z2[:, q, e] = 0.5 * (p[:, 0] + p[:, 1])
        for j, i in enumerate(idx):
            st = S[rows[i]["set"]]; v = dict(MODEL, **VARIANT[rows[i]["what"]]); f = lambda x: round(float(x), 6) if np.isfinite(x) else None
            r = dict(rows[i], design=st["arm"], law=law, friction_ps=st["friction_ps"], kappa=v["kappa"], k_edge_nm=ke, noise_sigma_nm=sg if rows[i]["scale"] else None, cells=n, lost=bool(np.isfinite(tl[j])), lost_at=float(tl[j]) if np.isfinite(tl[j]) else None, umax=float(um[j]), density_min=float(lo[j]), umax_slots=[f(x) for x in ums[j]], density_min_slots=[f(x) for x in los[j]],
                     charge_change=float(o["charge"][-1, j] - o["charge"][0, j]) if np.isfinite(o["charge"][-1, j]) else None, Z=pack(C.output(z["y"][j], g)), Z_plan=pack(C.output(z["plan"][j], g)), Z_part6=pack(C.output(z["part6"][j], g)), Z_ends=dict(right=pack(z["y"][j][..., 0]), left=pack(z["y"][j][..., 1])), Z2_even=pack(z2[j])); out[i] = r
        info.append(dict(geometry=kind, lengths_nm=list(lengths), law=law, k_edge_nm=ke, noise_sigma_nm=sg, cells=n, blocks_per_row=k.parts, rows=len(idx), m=k.T.m, m_needed=k.T.m_need, dt=o["dt"], nsteps=int(o["nsteps"]), seconds=o["seconds"])); k.close()
        say("   %s: law %s, %d rows on %d cells (%d blocks per row), m %d (needed %d), %d steps, %.0f s, %d rows lost; largest speed %.4f, lowest density %.4f" % (name, law, len(idx), n, info[-1]["blocks_per_row"], info[-1]["m"], info[-1]["m_needed"], o["nsteps"], o["seconds"], int(np.isfinite(tl).sum()), um.max(), lo.min()))
    os.makedirs(OUT, exist_ok=True); i = 1
    while os.path.exists(os.path.join(OUT, "%s_%02d.json" % (name, i))):
        i += 1
    of = os.path.join(OUT, "%s_%02d.json" % (name, i)); res = dict(code="second", module="cell3_gpu.py", finished=time.strftime("%Y-%m-%d %H:%M:%S"), read_ends=RT, slot=float(C.SLOT), slots=NSLOT, runs=info, sets={s: S[s] for s in sorted({r["set"] for r in rows})}, layout="rows[i].Z[slot][read end] = [re, im]; see ROWS.md", rows=out)
    json.dump(res, open(of + ".tmp", "w")); os.replace(of + ".tmp", of); say("   stored %s, %d rows, %.0f s in all, SHA-256 %s" % (os.path.basename(of), len(rows), time.time() - t00, sha(of))); return of


# ================================================================ stored rows
_D = {}


def stored():
    """{key: row}, the phasors as arrays [read end][slot]"""
    for f in sorted(glob.glob(os.path.join(OUT, "*.json"))):
        if f in _D or os.path.basename(f).startswith("choice"):
            continue
        _D[f] = {}
        for r in load(f)["rows"]:
            for v in READS:
                z = np.array(r[v], float); r[v] = (z[..., 0] + 1j * z[..., 1]).T
            r["file"] = os.path.basename(f); _D[f][key(r)] = r
    D = {}
    for f in _D:
        assert not set(D) & set(_D[f]), f; D.update(_D[f])
    return D


def estimate(rows, S):
    """seconds on the card, from the measured speed: SPEED cell-steps per second; at least the time of one block"""
    t = 0.0; g = {}
    for r in rows:
        st = S[r["set"]]; v = VARIANT[r["what"]]; g.setdefault((tuple(st["lengths"]), st["law"], v.get("cells", 1), v.get("sigma", 15.0), v.get("k_edge", 10.0), st.get("kind", "mirror")), []).append(r)
    for (l, law, ce, _, _, kind), x in g.items():
        import cell3 as C
        p = 2 if ce > 1 else 1; t += 4 + 34 * math.ceil(len(x) * p / 34) / p * (C.cells_for(l, kind) * ce + (66 if ce > 1 else 0)) * 863520 * ce / (SPEED[law] * (0.8 if ce > 1 else 1))     # 34 blocks run at the same time; rows of two blocks are slower
    return t


SPEED = dict(M=0.78e9, G=0.64e9)                                            # measured with the rows of T5 (mirrored arm, 480 cells)


# ================================================================ reading: Appendix C, rules 1 to 9, with lost rows
def scan(ZP, hi):
    best = (-1e9, 0.0, 0.0)
    for thd in np.arange(0.0, 360.0, 0.5):
        v = (ZP * np.exp(-1j * np.deg2rad(thd))).real; gap = v[hi].min() - v[~hi].max()
        if gap > best[0]:
            best = (gap, thd, (v[hi].min() + v[~hi].max()) / 2)
    return best


def axes(ZD, ZP):
    """axes, thresholds, margins from a noise-free pair (ports: difference and sum of the two arms, 17 slots)"""
    ZD, ZP = ZD[1:], ZP[1:]; th = np.angle(ZD[M10].mean()); v = (ZD * np.exp(-1j * th)).real; one, zero = np.abs(v[MNE]).min(), np.abs(v[MEQ]).max(); gC, tC, cC = scan(ZP, M11); gO, tO, cO = scan(ZP, MANY)
    return dict(th_S=float(np.rad2deg(th)), c_S=float((one + zero) / 2), m_S=float((one - zero) / 2), th_C=float(tC), c_C=float(cC), m_C=float(gC / 2), th_O=float(tO), c_O=float(cO), m_O=float(gO / 2))


def proj(ax, ZD, ZP):
    r = lambda d: np.exp(-1j * np.deg2rad(d)); return (ZD[1:] * r(ax["th_S"])).real, (ZP[1:] * r(ax["th_C"])).real, (ZP[1:] * r(ax["th_O"])).real


ports = lambda A, B, j, k="Z": (A[k][j] - B[k][j], A[k][j] + B[k][j])


def count(ax, nf, pairs, j, k="Z"):
    """wrong outputs, spread, F, lowest right level over the slots 1 to 16 that were read before a loss; pairs [(row A, row B)]"""
    v0 = proj(ax, *nf); w = [0, 0, 0]; d = [[], [], []]; lr = [np.inf] * 3; wrong = []; n = 0; m = [ax["m_S"], ax["m_C"], ax["m_O"]]; c = [ax["c_S"], ax["c_C"], ax["c_O"]]; ends = np.arange(1, NSLOT) * SLOT + RT[j]
    for A, B in pairs:
        ok_ = np.ones(16, bool)
        for r in (A, B):
            if r["lost"]:
                ok_ &= ends <= r["lost_at"] - 0.05
        v = proj(ax, *ports(A, B, j, k)); ok_ &= np.isfinite(v[0]) & np.isfinite(v[1]); n += int(ok_.sum())
        for q in range(3):
            x = np.abs(v[q]) if q == 0 else v[q]; dec = x > c[q]; lev = np.abs(x - c[q]) / m[q]; good = (dec == TRUE[q]) & ok_; bad = (dec != TRUE[q]) & ok_; w[q] += int(bad.sum()); d[q].append((v[q] - v0[q])[ok_])
            if good.any():
                lr[q] = min(lr[q], float(lev[good].min()))
            for s in np.where(bad)[0]:
                wrong.append(dict(pair=A["pair"], slot=int(s) + 1, input=[int(a_[s]), int(b_[s])], output=OUTPUTS[q], level=round(float(-lev[s]), 4)))
    x = [np.concatenate(y) if y else np.zeros(0) for y in d]; sp = [float(np.sqrt(np.mean(y ** 2))) if y.size else None for y in x]
    return dict(n=n, planned=16 * len(pairs), wrong=w, spread=sp, lowest=lr, F=[m[q] / sp[q] if sp[q] else None for q in range(3)], wrong_slots=wrong)


SLOT = 58.581193853837874


def wrong_noise_free(ax, nf):
    v = proj(ax, *nf); dec = (np.abs(v[0]) > ax["c_S"], v[1] > ax["c_C"], v[2] > ax["c_O"]); w = [int((d != t).sum()) for d, t in zip(dec, TRUE)]; return [max(x, int(not m > 0)) for x, m in zip(w, (ax["m_S"], ax["m_C"], ax["m_O"]))]


def bits_of(B, j, k="Z"):
    """mean phasors of the slots of arm B with bit 0 and with bit 1, their sizes, angle, difference"""
    z = B[k][j][1:]; p, q = z[b_ == 0].mean(), z[b_ == 1].mean(); return p, q, dict(size0=float(abs(p)), size1=float(abs(q)), angle_deg=float(np.degrees(np.angle(q / p))), wave_unequal=float(abs(q - p)))


named = lambda r: dict(what=r["what"], noise_scale=r["scale"], pair=r["pair"], arm=r["arm"], seed=r["seed"], lost_at=r["lost_at"], slot=int(r["lost_at"] // SLOT))             # a lost row, for the lists


def point(D, st, c, k="Z", what="tune"):
    """one clock of a set from its tuning rows; None if they are not all stored"""
    nf = [D.get(key(r)) for r in rows_of(st, what, 0, c)]; tn = [D.get(key(r)) for r in rows_of(st, what, 1, c)]
    if any(r is None for r in nf + tn):
        return None
    A, B = nf; pq = list(zip(tn[::2], tn[1::2])); lost = [named(r) for r in tn if r["lost"]]; x = dict(clock=c, rows_lost=len(lost), lost=lost, noise_free_lost=[named(r) for r in nf if r["lost"]], speed_noise_free=max(r["umax"] for r in nf), density_min_noise_free=min(r["density_min"] for r in nf), speed_with_noise=max(r["umax"] for r in tn), density_min_with_noise=min(r["density_min"] for r in tn), min_F=None, j=None)
    if not x["noise_free_lost"]:
        best = None; every = []
        for j in range(5):
            nfp = ports(A, B, j, k); ax = axes(*nfp); ct = count(ax, nfp, pq, j, k); f = min(ct["F"][0] or -9.0, ct["F"][1] or -9.0); every.append((RT[j], f))
            if best is None or f > best[0]:
                best = (f, j, ax, ct)
        f, j, ax, ct = best; x.update(min_F=f, j=j, read_end=RT[j], axes=ax, margin=[ax["m_S"], ax["m_C"], ax["m_O"]], F=ct["F"], spread=ct["spread"], lowest=ct["lowest"], wrong=ct["wrong"], n=ct["n"], planned=ct["planned"], wrong_nf=wrong_noise_free(ax, ports(A, B, j, k)), every_read_end=every, **bits_of(B, j, k)[2])
    why = []
    if x["noise_free_lost"]:
        why.append("noise-free row lost")
    elif max(x["wrong_nf"]) > 0:
        why.append("wrong output without noise")
    if x["speed_noise_free"] > UMAX:
        why.append("fluid speed without noise %.4f above %.2f" % (x["speed_noise_free"], UMAX))
    if x["density_min_noise_free"] < HMIN:
        why.append("lowest density without noise %.4f below %.2f" % (x["density_min_noise_free"], HMIN))
    if lost:
        why.append("%d tuning rows with noise lost" % len(lost))
    x.update(admissible=not why, why_not="; ".join(why)); return x


def pick(pts):
    """rule 9; none admissible: the best one anyway, clocks without lost rows first"""
    good = [p for p in pts if p["admissible"]]; rest = [p for p in pts if p["min_F"] is not None and not p["rows_lost"]] or [p for p in pts if p["min_F"] is not None]
    if not (good or rest):
        return None, "no clock can be read"
    ch = max(good or rest, key=lambda p: p["min_F"]); return ch, "none admissible, best one anyway" if not good else ""


def choice(n):
    f = os.path.join(OUT, "choice_%s.json" % n); return load(f) if os.path.exists(f) else None


def freeze(n, S):
    D = stored(); st = S[n]; pts = {c: point(D, st, c) for c in all_clocks(st)}; fn = os.path.join(OUT, "choice_%s.json" % n)
    if any(p is None for p in pts.values()):
        raise SystemExit("tuning rows missing for " + n)
    c, note = pick([pts[x] for x in st["clocks"]]); f = lambda p: dict(clock=p["clock"], j=p["j"], read_end=p["read_end"], axes=p["axes"], admissible=p["admissible"], why_not=p["why_not"]); cl = {"own choice": f(c)}
    if st["nominal"] is not None:
        cl["nominal"] = f(pts[st["nominal"]])
    old = choice(n); now = json.loads(json.dumps(cl))
    if old:                                                                 # the own choice may be frozen before the design file names the nominal clock; what is frozen stays
        assert all(now.get(k) == v for k, v in old["clocks"].items()), "the frozen choice of %s is another one" % n
        if set(now) == set(old["clocks"]):
            say(n, "choice is frozen already and is the same"); return old
        os.replace(fn, fn[:-5] + "_before_the_nominal_clock.json")
    rec = dict(set=n, clocks=cl, note=note, what="clocks, read ends, axes (degrees), thresholds and margins, frozen from the tuning rows before any test row of the set was run", written=time.strftime("%Y-%m-%d %H:%M:%S"), own_choice_first_frozen=old["written"] if old else None); json.dump(rec, open(fn, "w"), indent=1)
    say("%s: own choice %.3f (smaller F %.2f, read end %.3f)%s; nominal %s; frozen, SHA-256 %s" % (n, c["clock"], c["min_F"], c["read_end"], " " + note if note else "", st["nominal"], sha(fn))); return rec


def test_clocks(st, fz):
    """[(clock, why, frozen)] of the test rows"""
    o, m = fz["clocks"]["own choice"], fz["clocks"].get("nominal")
    if m is None:
        return [(o["clock"], "own choice", o)]
    return [(m["clock"], "nominal and own choice", m)] if m["clock"] == o["clock"] else [(m["clock"], "nominal", m), (o["clock"], "own choice", o)]


def read_test(D, st, clock, fz, what, scale, k="Z", nf_what="tune", own=False):
    """test rows read with frozen axes (own: with the axes of the variant's own noise-free pair)"""
    rr = [D.get(key(r)) for r in rows_of(st, what, scale, clock)]; nf = [D.get(key(r)) for r in rows_of(st, nf_what, 0, clock)]
    if any(r is None for r in rr + nf):
        return None
    j = fz["j"]; nfp = ports(nf[0], nf[1], j, k); ax = axes(*nfp) if own or k != "Z" else fz["axes"]; pq = list(zip(rr[::2], rr[1::2])); c = count(ax, nfp, pq, j, k); lost = [r for r in rr if r["lost"]]
    return dict(clock=clock, noise_scale=scale, W_um=W1 / scale ** 2, pairs=len(pq), slots_planned=c["planned"], slots_read=c["n"], rows_lost=len(lost), slots_lost=c["planned"] - c["n"], wrong=three(c["wrong"]), lowest_right=three(c["lowest"]), F=three(c["F"]), spread=three(c["spread"]), speed_with_noise=max(r["umax"] for r in rr), density_min_with_noise=min(r["density_min"] for r in rr),
                read_end=RT[j], lost=[named(r) for r in lost], wrong_slots=c["wrong_slots"])


# ================================================================ steps on the card
def step_rows(s, S, D):
    """the rows of a step; [] if the step has nothing to run"""
    p = s.split(":"); what, st = p[0], S[p[1]]; opt = p[2] if len(p) > 2 else None; R = []
    if what == "tune":
        for c in ([float(x) for x in opt.split(",")] if opt else all_clocks(st)):
            R += rows_of(st, "tune", 0, c) + rows_of(st, "tune", 1, c)
    elif what in ("test", "less"):
        fz = choice(p[1]) or sys.exit("no frozen choice for " + p[1])
        for c, _, f in test_clocks(st, fz):
            if what == "test":
                for sc in ((1, 2) if opt is None else (int(opt),)):
                    R += rows_of(st, "test", sc, c)
            else:
                y = read_test(D, st, c, f, "test", 1)
                if y and max(y["wrong"].values()) > 0:
                    R += rows_of(st, "less", 0.5, c)
    elif what == "bridge":
        R = [r for w, _ in BRIDGE for r in rows_of(st, w, 0, nominal(st))]
    elif what in ("r1noise", "kappa1"):
        R = rows_of(st, what, 1, nominal(st)) + (rows_of(st, what, 0, nominal(st)))
    elif what == "fine":
        R = (rows_of(st, "finetune", 0, nominal(st)) + rows_of(st, "finetune", 1, nominal(st))) if opt in (None, "0") else []
        for sc in ((1,) if opt is None else (int(opt),) if opt != "0" else ()):
            R += rows_of(st, "finetest", sc, nominal(st))
    else:
        sys.exit("unknown step " + s)
    return [r for r in R if key(r) not in D]


def nominal(st):
    """the nominal clock; where the design file does not give one, the code's own choice (PLAN2.md, 3)"""
    return st["nominal"] if st["nominal"] is not None else choice(st["name"])["clocks"]["own choice"]["clock"]


def go(limit, steps):
    t0 = time.time(); S = sets()
    for s in steps:
        D = stored(); el = time.time() - t0
        if s.startswith("freeze:"):
            freeze(s.split(":")[1], S); continue
        R = step_rows(s, S, D)
        if not R:
            say("%s: nothing to run" % s); continue
        sd = [r["seed"] for r in list(D.values()) + R if r["seed"] is not None]; assert len(sd) == len(set(sd)), "seeds"
        per = 272; parts = [R[i:i + per] for i in range(0, len(R), per)]
        for i, x in enumerate(parts):
            el = time.time() - t0; need = estimate(x, S)
            if el + need > limit:
                say("%s: %.0f s gone, part %d of %d (%d rows) needs about %.0f s: left for the next job" % (s, el, i + 1, len(parts), len(x), need)); return
            say("%s: %.0f s gone, part %d of %d, %d rows, about %.0f s" % (s, el, i + 1, len(parts), len(x), need)); batch(s.split(":")[0] + "_" + s.split(":")[1], x, S)
    say("all steps done, %.0f s" % (time.time() - t0))


# ================================================================ results
def one_set(D, st, k="Z"):
    """a set of the result file (schema, part 2); None if its tuning rows are not all stored.  k: the read; with another read than Z the clocks and read ends stay the frozen ones"""
    pts = [point(D, st, c, k) for c in all_clocks(st)]
    if any(p is None for p in pts):
        return None
    fz = choice(st["name"]); own, note = pick([p for p in pts if p["clock"] in st["clocks"]]); f3 = lambda p, x: None if p.get(x) is None else three(p[x]); tests = []
    if fz and k == "Z":
        assert own["clock"] == fz["clocks"]["own choice"]["clock"] and json.loads(json.dumps(own["axes"])) == fz["clocks"]["own choice"]["axes"]
    cl = [dict(clock=p["clock"], read_end=p.get("read_end"), size0=p.get("size0"), size1=p.get("size1"), angle_deg=p.get("angle_deg"), wave_unequal=p.get("wave_unequal"), margin=f3(p, "margin"), F=f3(p, "F"), wrong_tuning=f3(p, "wrong"), slots_tuning=p.get("n"), rows_lost_tuning=p["rows_lost"], wrong_noise_free=f3(p, "wrong_nf"), speed_noise_free=p["speed_noise_free"], density_min_noise_free=p["density_min_noise_free"],
               speed_with_noise=p["speed_with_noise"], density_min_with_noise=p["density_min_with_noise"], admissible=p["admissible"], why_not=p["why_not"], spread=f3(p, "spread"), lowest_right=f3(p, "lowest"), axes=p.get("axes"), lost=p["noise_free_lost"] + p["lost"], F_at_every_read_end=p.get("every_read_end")) for p in pts]
    if fz:
        for c, why, f in test_clocks(st, fz):
            for what, sc in (("test", 1), ("test", 2), ("less", 0.5)):
                y = read_test(D, st, c, f, what, sc, k)
                if y:
                    tests.append(dict(y, why=why, variant=""))
        c = nominal(st); f = fz["clocks"].get("nominal") or fz["clocks"]["own choice"]; y = read_test(D, st, c, f, "r1noise", 1, k)
        if y:
            tests.append(dict(y, why="nominal", variant="noise of round 1"))
        y = read_test(D, st, c, f, "kappa1", 1, k, "kappa1", own=True)
        if y:
            q = read_test(D, st, c, f, "kappa1", 1, k, "kappa1"); tests.append(dict(y, why="nominal", variant="kappa 1", wrong_with_the_axes_of_kappa_045=q["wrong"], F_with_the_axes_of_kappa_045=q["F"]))
        p = point(D, st, c, k, "finetune")
        if p:
            g = dict(clock=c, j=p["j"], axes=p["axes"])
            for sc in (1, 2):
                y = read_test(D, st, c, g, "finetest", sc, k, "finetune")
                if y:
                    tests.append(dict(y, why="nominal", variant="twice the cells"))
    nom = [y for y in tests if y["variant"] == "" and y["noise_scale"] == 1 and "nominal" in y["why"]] or [y for y in tests if y["variant"] == "" and y["noise_scale"] == 1]; pn = [p for p in pts if p["clock"] == (nominal(st) if fz else st["nominal"])]
    works = None if not nom or not pn else bool(max(pn[0]["wrong_nf"]) == 0 and nom[0]["rows_lost"] == 0 and max(nom[0]["wrong"].values()) == 0)
    return dict(name=st["name"], arm=st["arm"], law=st["law"], friction_ps=st["friction_ps"], kappa=st["kappa"], noise_sigma_nm=15, W_um=W1, clocks=cl, chosen_clock=own["clock"], chosen_note=note, nominal_clock=st["nominal"], tests=tests, works=works, lengths_nm=st["lengths"], g_c=st["gc"], l_c_nm=st["lc"], levels=st["levels"], clock_on=st["clock"], form=st["form"])


f4 = lambda v, d=4: "-" if v is None else "%.*f" % (d, v)
tr = lambda v, f: "-" if v is None else " / ".join("-" if v[o] is None else f % v[o] for o in OUTPUTS)
mf = lambda F: "-" if not F or F["SUM"] is None else "%.2f" % min(F["SUM"], F["CARRY"])


def tables(R):
    P = []; p = P.append
    p("### All sets\n\n| set | arm | law | friction (ps) | chosen clock, nominal clock | clock | wave for unequal bits | smaller F of SUM and CARRY: tuning; test | noise-free pair: largest speed, lowest density | wrong SUM / CARRY / OR at scale 1 (rows lost) | at scale 2 (rows lost) | works |\n|---|---|---|---|---|---|---|---|---|---|---|---|")
    w = lambda y: "-" if y is None else tr(y["wrong"], "%d") + " of %d (%d)" % (y["slots_read"], y["rows_lost"])
    for s in R:
        done = {y["clock"]: y["why"] for y in s["tests"] if not y["variant"]} or {s["chosen_clock"]: "own choice"}
        for c, why in done.items():
            q = [x for x in s["clocks"] if x["clock"] == c][0]; t = {y["noise_scale"]: y for y in s["tests"] if y["clock"] == c and not y["variant"]}
            p("| %s | %s | %s | %.2f | %.3f%s, %s | %.3f (%s) | %s | %s; %s | %s, %s | %s | %s | %s |" % (s["name"], s["arm"], s["law"], s["friction_ps"], s["chosen_clock"], " (%s)" % s["chosen_note"] if s["chosen_note"] else "", f4(s["nominal_clock"], 3), c, why, f4(q["wave_unequal"]), mf(q["F"]), mf(t[1]["F"]) if 1 in t else "-",
              f4(q["speed_noise_free"]), f4(q["density_min_noise_free"], 3), w(t.get(1)), w(t.get(2)), "" if "nominal" not in why and s["nominal_clock"] is not None else {None: "-", True: "yes", False: "no"}[s["works"]]))
    p("\n### Tuning rows, set by set (one noise-free pair and 8 pairs with thermal noise per clock; read of PLAN2.md, 1.5)\n")
    for s in R:
        p("**%s** (arm %s: %s nm, contact %g nm, g_c %g)\n\n| clock | read end | sizes bit 0, bit 1 | angle (deg) | wave for unequal bits | margins SUM / CARRY / OR | F SUM / CARRY / OR | wrong of the slots read | wrong without noise | largest speed: noise-free, with noise | lowest density: noise-free, with noise | rows lost | admissible |\n|---|---|---|---|---|---|---|---|---|---|---|---|---|" % (s["name"], s["arm"], " / ".join("%g" % x for x in s["lengths_nm"]), s["l_c_nm"], s["g_c"]))
        for c in s["clocks"]:
            b = "**" if c["clock"] == s["chosen_clock"] else ""; p("| %s%.3f%s%s | %s | %s, %s | %s | %s | %s | %s | %s of %s | %s | %s, %s | %s, %s | %d | %s |" % (b, c["clock"], b, " (nominal)" if c["clock"] == s["nominal_clock"] else "", f4(c["read_end"], 3), f4(c["size0"]), f4(c["size1"]), f4(c["angle_deg"], 2), f4(c["wave_unequal"]), tr(c["margin"], "%.4f"), tr(c["F"], "%.2f"), tr(c["wrong_tuning"], "%d"), c["slots_tuning"], tr(c["wrong_noise_free"], "%d"), f4(c["speed_noise_free"]), f4(c["speed_with_noise"]), f4(c["density_min_noise_free"], 3), f4(c["density_min_with_noise"], 3), c["rows_lost_tuning"], "yes" if c["admissible"] else "no: " + c["why_not"]))
        p("")
    p("### Test rows (read end, axes and thresholds frozen from the tuning rows of the clock)\n\n| set | clock (why) | variant | noise scale | wrong SUM / CARRY / OR | slots read of planned | rows lost, slots lost | lowest right level SUM / CARRY / OR | F SUM / CARRY / OR | largest speed, lowest density with noise |\n|---|---|---|---|---|---|---|---|---|---|")
    for s in R:
        for y in s["tests"]:
            p("| %s | %.3f (%s) | %s | %g | %s | %d of %d | %d, %d | %s | %s | %s, %s |" % (s["name"], y["clock"], y["why"], y["variant"] or "-", y["noise_scale"], tr(y["wrong"], "%d"), y["slots_read"], y["slots_planned"], y["rows_lost"], y["slots_lost"], tr(y["lowest_right"], "%.3f"), tr(y["F"], "%.2f"), f4(y["speed_with_noise"]), f4(y["density_min_with_noise"], 3)))
    f = lambda r: "- scale %g, pair %d, arm %s, seed %s: lost at t = %.1f (slot %d)" % (r["noise_scale"], r["pair"], r["arm"], r["seed"], r["lost_at"], r["slot"]); L = [(s["name"], c["clock"], c["lost"]) for s in R for c in s["clocks"] if c["lost"]]; p("\n### Lost rows\n\nTuning rows: %s" % (sum(len(l) for _, _, l in L) or "none"))
    for n, c, l in L:
        p("\n%s, clock %.3f, %d rows (scale 0: without noise):\n" % (n, c, len(l))); P.extend(f(r) for r in l)
    L = [(s["name"], y) for s in R for y in s["tests"] if y["lost"]]; p("\nTest rows: %s" % (sum(len(y["lost"]) for _, y in L) or "none"))
    for n, y in L:
        p("\n%s, clock %.3f, noise scale %g%s, %d rows:\n" % (n, y["clock"], y["noise_scale"], ", " + y["variant"] if y["variant"] else "", len(y["lost"]))); P.extend(f(r) for r in y["lost"])
    return "\n".join(P)


def bridge_rows(D, S):
    """noise-free pairs with one change of the model at a time: rows for held_second.json and a table"""
    out = []; P = ["### One change of the model at a time (noise-free pair of 17 slots at the nominal clock)\n\n| set | model | read end | sizes bit 0, bit 1 | angle (deg) | wave for unequal bits | margins SUM / CARRY / OR | largest speed | lowest density | wave with Part VI's y |\n|---|---|---|---|---|---|---|---|---|---|"]
    for n in ("M220-M-85", "MC2-M-85"):
        if n not in S:
            continue
        st = S[n]
        for w, lab in BRIDGE:
            nf = [D.get(key(r)) for r in rows_of(st, w, 0, st["nominal"])]
            if any(r is None for r in nf):
                continue
            A, B = nf; j = 1; x = bits_of(B, j)[2]; ax = axes(*ports(A, B, j)); P.append("| %s | %s | %.3f | %.4f, %.4f | %.2f | %.4f | %.4f / %.4f / %.4f | %.4f | %.4f | %.4f |" % (n, lab, RT[j], x["size0"], x["size1"], x["angle_deg"], x["wave_unequal"], ax["m_S"], ax["m_C"], ax["m_O"], max(r["umax"] for r in nf), min(r["density_min"] for r in nf), bits_of(B, j, "Z_part6")[2]["wave_unequal"]))
            for b in (0, 1):
                out.append(dict(what="bridge", arm=st["arm"], law="M", friction_ps=0.85, model=lab, kappa=A["kappa"], k_edge_nm=A["k_edge_nm"], clock=st["nominal"], bit=b, cells=A["cells"], Z=[[float(bits_of(B, i)[b].real), float(bits_of(B, i)[b].imag)] for i in range(5)], second_harmonic_even_at_the_ends=float(np.mean([abs(complex(*B["Z2_even"][q][1])) for q in range(1, NSLOT) if B_BITS[q] == b])), umax=max(r["umax"] for r in nf), density_min=min(r["density_min"] for r in nf), lost=False, note="mean over the slots of arm B with this bit in the noise-free pair of 17 slots"))
    return out, "\n".join(P)


def t4_rows():
    """test T4 in the form of held_second.json, from the raw data of tests3.py"""
    import cell3 as C, tests3 as T
    out = []; t1 = 2 * C.SLOT + 42.864
    for n in ("t4_", "t4f_"):
        for law in "MG":
            if not os.path.exists(os.path.join(HERE, "raw", "t_%s%s.npz" % (n, law))):
                continue
            d, tb, g = T.load(n + law); um, lo = C.extremes(d); z = C.output(C.reads(d, tb, 3, names=("y",), slots=(2,))["y"], g)[:, 2]; e = C.phasor(d, tb, "y", t1 - C.T0, t1, 2, 2)
            for i, A in enumerate((0.02, 0.06)):
                out.append(dict(what="T4", arm="M220 without contact, all levels 0", law=law, friction_ps=0.85, kappa=0.0, k_edge_nm=10, clock=A, bit=None, cells=int(d["cells"]), Z=pack(z[i]), second_harmonic_even_at_the_ends=float(abs(e[i].sum()) / 2), umax=float(um[i]), density_min=float(lo[i]), lost=False))
    return out


def result():
    D = stored(); S = sets(); R = [s for s in (one_set(D, st) for st in S.values()) if s]; order = sorted(R, key=lambda s: NUM[s["name"]]); other = {}
    for v in READS[1:]:
        other[v] = [dict(name=s["name"], clocks=[dict(clock=c["clock"], read_end=c["read_end"], wave_unequal=c["wave_unequal"], F=c["F"]) for c in x["clocks"]], tests=[{k: y[k] for k in ("clock", "why", "variant", "noise_scale", "slots_read", "wrong", "F", "rows_lost")} for y in x["tests"]]) for s in order for x in [one_set(D, S[s["name"]], v)]]
    rec = dict(code="second", made_by="driver", written=time.strftime("%Y-%m-%d %H:%M:%S"), read="PLAN2.md, 1.5", row_files=sorted({r["file"] for r in D.values()}), sets=order, same_rows_with_other_reads=other); fn = os.path.join(HERE, "result_second.json"); json.dump(rec, open(fn + ".tmp", "w"), indent=1); os.replace(fn + ".tmp", fn)
    br, tb = bridge_rows(D, S); held = t4_rows()
    fh = os.path.join(HERE, "held_second.json"); json.dump(dict(code="second", written=rec["written"], rows=held + br), open(fh + ".tmp", "w"), indent=1); os.replace(fh + ".tmp", fh)
    t = tables(order) + "\n\n" + tb + "\n\n### The same rows with other reads (clocks and read ends stay; axes from the noise-free pair with that read)\n\n| set | clock | noise scale, variant | read | wrong SUM / CARRY / OR | F SUM / CARRY / OR |\n|---|---|---|---|---|---|"
    for i, s in enumerate(order):
        for q, y in enumerate(s["tests"]):
            for lab, x in [("1.5", y)] + [({"Z_plan": "round 1's main read", "Z_part6": "Part VI's y"}[v], other[v][i]["tests"][q]) for v in other]:
                t += "\n| %s | %.3f | %g%s | %s | %s | %s |" % (s["name"], y["clock"], y["noise_scale"], ", " + y["variant"] if y["variant"] else "", lab, tr(x["wrong"], "%d"), tr(x["F"], "%.2f"))
    open(os.path.join(HERE, "logs", "tables.md"), "w", encoding="utf-8").write(t + "\n"); print(t); say("result_second.json: %d sets, SHA-256 %s; held_second.json: %d rows, SHA-256 %s" % (len(order), sha(fn), len(held + br), sha(fh)))


def check():
    """the reader of this program on round 1's stored rows of M220 and MC2 (rounds 1's main read), against model\\second\\result_second.json; the seeds of all sets"""
    O = os.path.join(os.path.dirname(MODEL2), "model", "second"); res = {s["name"]: s for s in load(O, "result_second.json")["sets"]}; D = {}; worst = 0.0; n = 0
    for f in sorted(glob.glob(os.path.join(O, "rows", "*.json"))):
        b = os.path.basename(f)
        if b.endswith(".job.json") or b.startswith(("choice", "held")):
            continue
        for r in load(f)["rows"]:
            if r["set"] in ("M220", "MC2"):
                z = np.array(r["Z"], float); q = dict(set=r["set"], what=r["what"], clock=r["clock"], scale=r["scale"], pair=r["pair"], arm=r["arm"], seed=r["seed"], Z=(z[..., 0] + 1j * z[..., 1]).T, lost=r["failed"], lost_at=r["failed_at"], umax=r["umax"], density_min=r["density_min"] or 0.0); D[key(q)] = q
    for name in ("M220", "MC2"):
        s = res[name]; st = dict(name=name, S=0, clocks=[c["clock"] for c in s["clocks"]], nominal=None)
        for c in s["clocks"]:
            if c["rows_failed"]:
                continue
            p = point(D, st, c["clock"]); pr = [(p[k], c[k]) for k in ("read_end", "size0", "size1", "angle_deg", "wave_unequal")] + [(p["F"][i], c["F"][o]) for i, o in enumerate(OUTPUTS)] + [(p["margin"][i], c["margin"][o]) for i, o in enumerate(OUTPUTS)] + [(p["wrong"][i], c["wrong_tuning"][o]) for i, o in enumerate(OUTPUTS)]; w = max(abs(a - b) for a, b in pr); worst = max(worst, w); n += len(pr)
            if c["clock"] == s["chosen_clock"]:
                for y in s["test"]:
                    if y["rows_failed"] == 0:
                        t = read_test(D, st, c["clock"], dict(j=p["j"], axes=p["axes"]), "test" if y["noise_scale"] >= 1 else "less", y["noise_scale"]); pr = [(t[a][o], y[a][o]) for a in ("wrong", "F", "lowest_right") for o in OUTPUTS] + [(t["slots_read"], y["slots"])]; w = max(abs(a - b) for a, b in pr); worst = max(worst, w); n += len(pr)
    print("reader on round 1's rows of M220 and MC2: %d numbers against round 1's result_second.json, largest difference %.1e: %s" % (n, worst, "PASSED" if worst < 1e-9 else "FAILED")); s = []
    for name, i in NUM.items():
        st = dict(name=name, S=i, clocks=[0.1 * k for k in range(5)], nominal=9.0)
        s += [r["seed"] for c in st["clocks"] + [9.0] for (w, sc) in KIND for r in rows_of(st, w, sc, c)]
    print("seeds: %d of all sets, clocks and kinds, different %d, from %d to %d" % (len(s), len(set(s)), min(s), max(s)))


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    if a[0] == "go":
        go(float(a[1]), a[2:])
    elif a[0] == "read":
        result()
    elif a[0] == "check":
        check()
    elif a[0] == "sets":
        for n, s in sets().items():
            print(n, json.dumps(s))
