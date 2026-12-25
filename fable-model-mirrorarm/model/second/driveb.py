# -*- coding: utf-8 -*-
"""Lane B (Part VI's second code), Part VII model work, round 1: stage 2 (held states) and stage 3 (rows with noise), second sitting, 23 December 2026 (Claude Opus 5.6).

usage (start it on the processor; it starts one job at a time on the card itself, through common/with_gpu.py):
    python driveb.py check              the reader against this morning's stored rows and results; all seeds of the plan
    python driveb.py held               stage 2, writes held_second.json
    python driveb.py tune  <set ...>    tuning rows
    python driveb.py choose <set ...>   rule 9, freezes clock, read end, axes and thresholds in rows/choice_<set>.json (before any test row of the set)
    python driveb.py test  <set ...>    test rows at the frozen clock, noise scale 1 and 2
    python driveb.py less  <set ...>    step 4b (scale 0.5) where scale 1 shows a wrong output or a failed row
    python driveb.py read               everything stored -> result_second.json and the tables (logs/tables.md)
    python driveb.py batch <job>        one job (the driver calls this)
Sets: SETS below.  A row that is stored is not run again.  Layout of the row files: ROWS.md."""
import glob, hashlib, importlib.util, json, math, os, subprocess, sys, time
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); MODEL = os.path.dirname(HERE)
PKG = (os.environ.get("DRIFTGATE") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "fable-model-driftgate"))
PV = json.load(open(os.path.join(MODEL, "common", "plan_values.json"), encoding="utf-8")); OUT = os.path.join(HERE, "rows"); WITH_GPU = os.path.join(MODEL, "common", "with_gpu.py")
_s = importlib.util.spec_from_file_location("recount", os.path.join(PKG, "recount", "recount.py")); R = importlib.util.module_from_spec(_s); _s.loader.exec_module(R)
BITS = dict(A=[int(x) for x in R.A_BITS], B=[int(x) for x in R.B_BITS]); OUTPUTS = ("SUM", "CARRY", "OR"); NSLOT = 17; W1 = PV["widths_um"]["thermal"]
UNF, UCAP = 0.36, PV["model"]["speed_limit_rule_9"]                         # part B: limit for the noise-free pair; the plan's first limit, 0.386
LEV = [PV["bit_levels"]["bit0"], PV["bit_levels"]["bit1"]]; CON = {k: (v["g_c"], v["l_c_nm"]) for k, v in PV["contact_mirror"]["variants"].items()}
READS = ("plan", "plan_y", "wave", "part6", "cell")                         # the first one decides
OLD_K = {("tune_02.json", "MC1"), ("test_04.json", "MC1")}                     # rows of MC1 that ran with a wrong stiffness K (Part VI's polynomial at rest density 2.0, 50 % too large): kept on file, never read; new seeds, S = 10
say = lambda *a: print(time.strftime("[%H:%M:%S]"), *a, flush=True)
three = lambda v: dict(zip(OUTPUTS, [float(x) if isinstance(x, float) else x for x in v]))
load = lambda *p: json.load(open(os.path.join(*p), encoding="utf-8"))
sha = lambda f: hashlib.sha256(open(f, "rb").read()).hexdigest()


# ================================================================ the sets
SETS = {}
for i, s in enumerate(PV["sets_with_noise"]):
    q = s["geometry"] == "quarter"; gc, lc = (0.0, 0.0) if q else CON[s["contact"]]
    SETS[s["name"]] = dict(name=s["name"], S=i, geometry=s["geometry"], design=s.get("design"), contact=s.get("contact"), R_ohm_um=s.get("R_ohm_um"), form=s["form"], clocks=s["clocks"], end="density" if q else None, gc=gc, lc=lc, lengths=None,
                           bit={"Ss": LEV} if q else {"Si": LEV}, clock_on=[["T", 1, 1.0]] if q else [["TL", 1, -1.0], ["TR", 1, 1.0]])
for i, n in enumerate(("QB0", "QB150", "QV150")):                            # bridge sets with the pressure kept at the source end while fluid flows out
    SETS[n + "p"] = dict(SETS[n], name=n + "p", S=7 + i, end="pressure")
if os.path.exists(os.path.join(HERE, "designs_C.json")):                    # lane C's designs in the terms of this file, written by hand from mirror/design_choice.json
    for d in load(HERE, "designs_C.json"):
        SETS[d["name"]] = d
KIND = {("tune", 1): 0, ("test", 1): 1, ("test", 2): 2, ("less", 0.5): 3}; PAIRS = {("tune", 1): PV["rows"]["tuning_pairs_with_noise"], ("test", 1): 64, ("test", 2): 64, ("less", 0.5): 64}


def seed(st, what, scale, clock, pair, arm):
    return 700000000 + 10000000 * st["S"] + 1000000 * KIND[what, scale] + 10000 * st["clocks"].index(clock) + 10 * pair + "AB".index(arm)


def rows_of(st, what, scale, clock):
    if scale == 0:
        return [dict(set=st["name"], what="tune", clock=clock, scale=0, pair=0, arm=a, seed=None, W_um=None) for a in "AB"]
    return [dict(set=st["name"], what=what, clock=clock, scale=scale, pair=p, arm=a, seed=seed(st, what, scale, clock, p, a), W_um=W1 / scale ** 2) for p in range(PAIRS[what, scale]) for a in "AB"]


key = lambda r: (r["set"], r["what"], r["clock"], r["scale"], r["pair"], r["arm"])


def model_row(M, st, r, bits):
    return M.row({g: [v[b] for b in bits] for g, v in st["bit"].items()}, [(e, k, s * r["clock"]) for e, k, s in st["clock_on"]], st["form"], R=st["R_ohm_um"] or 0.0, gc=st["gc"], lc=st["lc"], W=r["W_um"], seed=r["seed"], end=st["end"] or "density")


# ================================================================ one job on the card
def pack(z):
    """complex array -> nested lists [re, im], 12 decimals; what is not finite -> null"""
    if z.ndim == 0:
        return [round(float(z.real), 12), round(float(z.imag), 12)] if np.isfinite(z) else [None, None]
    return [pack(x) for x in z]


def geometry(M, st):
    if st["geometry"] == "quarter":
        return M.quarter(240)
    return M.mirror(480, tuple(st["lengths"])) if st["lengths"] else M.mirror(480)


def batch(fn):
    import torch
    torch.set_num_threads(2); torch.set_grad_enabled(False)
    import cell2b as B, cell2b_gpu as G, kwide as KW
    M = B.M; job = load(fn); held = job["what"] == "held"; n = 3 if held else NSLOT; t00 = time.time(); groups = {}; out = [None] * len(job["rows"]); info = []
    sets = {**SETS, **job.get("sets", {})}
    for i, r in enumerate(job["rows"]):
        st = sets[r["set"]]; groups.setdefault((st["geometry"], tuple(st["lengths"] or ())), []).append(i)
    for gk, idx in groups.items():
        st0 = sets[job["rows"][idx[0]]["set"]]; g = geometry(M, st0); rows = [model_row(M, sets[job["rows"][i]["set"]], job["rows"][i], [job["rows"][i]["bit"]] * n if held else BITS[job["rows"][i]["arm"]]) for i in idx]
        lev = {tuple(v[b] for v in sets[job["rows"][i]["set"]]["bit"].values()) + (tuple(sets[job["rows"][i]["set"]]["bit"]),) for i in idx for b in (0, 1)}; levels = [dict(zip(l[-1], l[:-1])) for l in lev]; need = g.m_need(levels); m = 1751 if need <= 1751 else 3502; kr = KW.widen(g, levels, M.log)
        k = G.Kernel2B(g, rows, m=m, nslot=n); o = k.run(n * M.SLOT + 1.0, M.log); tb = k.T; z = B.reads(o, tb, n, READS, slots=(2,) if held else None); us, u40, _ = B.speeds(o, n)
        t = o["t"]; bad = ~(o["low"] > 0) | ~np.isfinite(o["yr"]) | ~np.isfinite(o["ar"])
        if g.mirror:
            bad |= ~np.isfinite(o["al"])
        for j, i in enumerate(idx):
            f = bool(bad[:, j].any()) or not bool(o["finite"][j]); e = int(np.argmax(bad[:, j])) if bad[:, j].any() else len(t); r = dict(job["rows"][i])
            r.update(failed=f, failed_at=float(t[e]) if e < len(t) else None, umax=float(o["umax"][:max(e, 1), j].max()), umax_40fs=float(o["u40"][:max(e, 1), j].max()), density_min=float(o["low"][:max(e, 1), j].min()) if not f else None,
                     umax_slots=[round(float(x), 6) if np.isfinite(x) else None for x in us[j]], umax_40fs_slots=[round(float(x), 6) if np.isfinite(x) else None for x in u40[j]])
            y = {v: B.output(z[v][j], g) for v in READS}
            if held:
                h2 = [float(x[j]) for x in B.harmonic2(o, 2 * M.SLOT + 42.864 - M.T0, 2 * M.SLOT + 42.864)]; y = {v: x[2] for v, x in y.items()}; zz = z["plan"][j][2]
                r.update(second_harmonic=dict(centre=h2[0], left_end=h2[2] if g.mirror else None, right_end=h2[1]), umax_third_slot=float(us[j][2]), charge_change=float(o["charge"][min(e, len(t)) - 1, j] - o["charge"][0, j]))
            else:
                zz = z["plan"][j]
            r["Z"] = pack(y["plan"])
            if g.mirror:
                r["Z_ends"] = dict(left=pack(zz[..., 1]), right=pack(zz[..., 0]))
            r.update({"Z_" + v: pack(y[v]) for v in READS[1:]}); out[i] = r
        info.append(dict(geometry=gk[0], lengths_nm=[x[0] for x in g.stretches], cells=g.n, rows=len(idx), m=m, m_needed=need, dt=o["dt"], nsteps=int(o["nsteps"]), seconds=o["seconds"], rest_densities=kr[:2], relative_error_of_K=kr[2])); k.close()
        M.log("%s: %d rows on %d cells, m %d (needed %d), %d steps, %.0f s, failed %d" % (gk[0], len(idx), g.n, m, need, o["nsteps"], o["seconds"], sum(out[i]["failed"] for i in idx)))
    res = dict(job=os.path.basename(fn), code="second", module="cell2b_gpu.py (kernel of cell2_gpu.py)", finished=time.strftime("%Y-%m-%d %H:%M:%S"), read_ends=M.RT, slot=M.SLOT, slots=n, runs=info,
               layout="rows[i].Z[slot][read end] = [re, im] (held: rows[i].Z[read end]); see ROWS.md", rows=out)
    of = fn.replace(".job.json", ".json"); json.dump(res, open(of + ".tmp", "w")); os.replace(of + ".tmp", of); M.log("stored %s, %.0f s in all" % (os.path.basename(of), time.time() - t00))


def files(what=None):
    return sorted(f for f in glob.glob(os.path.join(OUT, "*.json")) if not f.endswith(".job.json") and not os.path.basename(f).startswith(("choice", "held")) and (what is None or os.path.basename(f).startswith(what)))


_D = {}; CARD_IS_OURS = False


def chain(steps, limit=870.0):
    """several steps in one hold of the card (this program itself is then started through with_gpu.py): "held", "tune:M220,M50", "choose:...", "test:...", "less:...".  A step that
    would end after `limit` seconds by its number of rows is not begun; what is left is for the next job.  The rules and the order (choice frozen before test rows) are those of the single commands."""
    global CARD_IS_OURS
    CARD_IS_OURS = True; t0 = time.time(); sec = dict(quarter=0.36, mirror=0.40)
    for s in steps:
        if s.startswith("run "):                                             # another program of this folder: "run <estimate in s> <program> <argument>"
            _, need, prog, arg = s.split(); el = time.time() - t0
            if el + float(need) > limit:
                say("chain: %.0f s gone, step %s needs about %s s: left for the next job" % (el, s, need)); return
            say("chain: %.0f s gone, step %s" % (el, s)); lf = os.path.join(HERE, "logs", "%s_%s.log" % (prog.replace(".py", ""), arg))
            with open(lf, "w", encoding="utf-8") as f:
                rc = subprocess.run([sys.executable, "-B", "-X", "utf8", os.path.join(HERE, prog), arg], stdout=f, stderr=subprocess.STDOUT, env=dict(os.environ, OMP_NUM_THREADS="2")).returncode
            say("   return code %d, log %s" % (rc, lf)); continue
        what, names = (s.split(":") + [""])[:2]; names = [n for n in names.split(",") if n]; n_rows = dict(held=None, tune=lambda n: 18 * len(SETS[n]["clocks"]), choose=lambda n: 0, test=lambda n: 256, less=lambda n: 128)[what]
        need = 40 if what == "held" else 10 + sum(sec[SETS[n]["geometry"]] * n_rows(n) for n in names); el = time.time() - t0
        if el + need > limit:
            say("chain: %.0f s gone, step %s needs about %.0f s: left for the next job" % (el, s, need)); return
        say("chain: %.0f s gone, step %s" % (el, s)); main([what] + names)
    say("chain: all steps done, %.0f s" % (time.time() - t0))


def stored():
    """{key: row}, Z as arrays [read end][slot]"""
    for f in files():
        if f not in _D:
            _D[f] = {}
            for r in load(f)["rows"]:
                if (os.path.basename(f), r["set"]) in OLD_K:
                    continue
                for v in ("Z",) + tuple("Z_" + x for x in READS[1:]):
                    z = np.array(r[v], float); r[v] = (z[..., 0] + 1j * z[..., 1]).T
                r["file"] = os.path.basename(f); _D[f][key(r)] = r
    D = {}
    for f in _D:
        assert not set(D) & set(_D[f]); D.update(_D[f])
    return D


def start(name, rows, extra=None):
    """one job through with_gpu.py; waits for its end"""
    os.makedirs(OUT, exist_ok=True); i = 1
    while os.path.exists(os.path.join(OUT, "%s_%02d.job.json" % (name, i))):
        i += 1
    jf = os.path.join(OUT, "%s_%02d.job.json" % (name, i)); json.dump(dict(what=name, rows=rows, **(extra or {})), open(jf, "w")); lf = jf.replace(".job.json", ".log"); t0 = time.time()
    lock = [] if CARD_IS_OURS else [WITH_GPU, "second_%s_%02d" % (name, i), sys.executable, "-B", "-X", "utf8"]                  # inside a chain the lock is held already
    with open(lf, "w", encoding="utf-8") as f:
        rc = subprocess.run([sys.executable, "-B", "-X", "utf8"] + lock + [os.path.abspath(__file__), "batch", jf], stdout=f, stderr=subprocess.STDOUT, env=dict(os.environ, OMP_NUM_THREADS="2")).returncode
    say("%s_%02d: %d rows, return code %d, %.0f s with the wait for the card; log %s" % (name, i, len(rows), rc, time.time() - t0, lf))
    if rc:
        raise SystemExit("job failed: " + lf)
    return jf.replace(".job.json", ".json")


def run(what, rows, per=560):
    D = stored(); todo = [r for r in rows if key(r) not in D]; s = [r["seed"] for r in list(D.values()) + todo if r["seed"] is not None]; assert len(s) == len(set(s)), "seeds"
    for r in rows:
        assert key(r) not in D or (D[key(r)]["seed"], D[key(r)]["W_um"]) == (r["seed"], r["W_um"]), key(r)
    n = math.ceil(len(todo) / per); say("%s: %d rows, stored already %d, to run %d in %d jobs; %d different seeds so far" % (what, len(rows), len(rows) - len(todo), len(todo), n, len(set(s))))
    for i in range(n):
        f = start(what, todo[i * len(todo) // n:(i + 1) * len(todo) // n]); say("   %s SHA-256 %s" % (os.path.basename(f), sha(f)))


# ================================================================ reading: Appendix C, rules 1 to 9
def wrong_without_noise(ax, nf):
    v = R.proj(ax, *nf); dec = (np.abs(v[0]) > ax["c_S"], v[1] > ax["c_C"], v[2] > ax["c_O"]); w = [int((d != t).sum()) for d, t in zip(dec, (R.MNE, R.M11, R.MANY))]
    return [max(x, int(not m > 0)) for x, m in zip(w, (ax["m_S"], ax["m_C"], ax["m_O"]))]


def point(D, st, c, zk="Z"):
    """one clock of a set; None if its rows are not all stored"""
    A, B_ = [D.get(key(r)) for r in rows_of(st, "tune", 0, c)]; tn = [D.get(key(r)) for r in rows_of(st, "tune", 1, c)]
    if A is None or B_ is None or any(r is None for r in tn):
        return None
    pq = list(zip(tn[::2], tn[1::2])); good = [p for p in pq if not (p[0]["failed"] or p[1]["failed"])]; nff = A["failed"] or B_["failed"]; failed = [key(r) for r in [A, B_] + tn if r["failed"]]
    x = dict(clock=c, rows_failed=len(failed), failed=failed, speed_noise_free=None if nff else max(A["umax"], B_["umax"]), speed_noise_free_40fs=None if nff else max(A["umax_40fs"], B_["umax_40fs"]), speed_thermal=max(r["umax"] for p in good for r in p) if good else None,
             speed_thermal_40fs=max(r["umax_40fs"] for p in good for r in p) if good else None, density_min=min(r["density_min"] for p in good for r in p) if good else None, density_min_noise_free=None if nff else min(A["density_min"], B_["density_min"]), min_F=None,
             **{k: None for k in ("j", "read_end", "axes", "margin", "F", "spread", "lowest", "wrong", "n", "size0", "size1", "angle_deg", "wave_unequal", "wrong_nf")})
    if good and not nff:
        (best, every) = R.choose(A[zk], B_[zk], [(p[0][zk], p[1][zk]) for p in good]); mn, j, ax, cnt = best; z = B_[zk][j][1:]; b0, b1 = z[R.b == 0].mean(), z[R.b == 1].mean()
        x.update(j=int(j), read_end=R.TR[j], axes={k: float(v) for k, v in ax.items()}, margin=[float(ax[k]) for k in ("m_S", "m_C", "m_O")], F=[float(v) for v in cnt["F"]], spread=[float(v) for v in cnt["spread"]], lowest=[float(v) for v in cnt["lowest"]], wrong=cnt["wrong"], n=cnt["n"], min_F=float(mn),
                 size0=float(abs(b0)), size1=float(abs(b1)), angle_deg=float(np.degrees(np.angle(b1 / b0))), wave_unequal=float(abs(b1 - b0)), wrong_nf=wrong_without_noise(ax, R.ports(A[zk], B_[zk], j)), every_read_end=[dict(read_end=R.TR[q[1]], min_F=float(q[0])) for q in every])
    base = [] if not failed else ["%d rows failed" % len(failed)]
    if x["wrong_nf"] is None or max(x["wrong_nf"]) > 0:
        base.append("wrong output without noise")
    over = lambda v, lim, t: [] if v is not None and v <= lim else ["%s %s above %.3f" % (t, "-" if v is None else "%.4f" % v, lim)]
    why = base + over(x["speed_noise_free"], UNF, "fluid speed without noise"); x.update(admissible=not why, why_not="; ".join(why), ok_first_rule=not (base + over(x["speed_thermal"], UCAP, "")), ok_40fs=not (base + over(x["speed_thermal_40fs"], UCAP, "")))
    return x


def pick(pts, ok="admissible"):
    """rule 9; none admissible: the best one anyway (a clock with failed rows only if there is no other)"""
    good = [p for p in pts if p[ok]]; rest = [p for p in pts if p["min_F"] is not None and not p["rows_failed"]] or [p for p in pts if p["min_F"] is not None]
    if not (good or rest):
        return None, "no clock can be read"
    ch = max(good or rest, key=lambda p: p["min_F"]); return ch, "none admissible, best one anyway" if not good else "at the end of the list" if len(pts) > 1 and ch["clock"] == max(p["clock"] for p in pts) else ""


def freeze(n):
    D = stored(); st = SETS[n]; pts = [point(D, st, c) for c in st["clocks"]]; fn = os.path.join(OUT, "choice_%s.json" % n)
    if any(p is None for p in pts):
        raise SystemExit("tuning rows missing for " + n)
    c, note = pick(pts); rec = dict(set=n, clock=c["clock"], read_end=c["read_end"], j=c["j"], axes=c["axes"], margin=c["margin"], note=note)
    if os.path.exists(fn):
        old = load(fn); assert {k: old[k] for k in rec} == json.loads(json.dumps(rec)), "the frozen choice of %s is another one" % n; say(n, "choice is frozen already and is the same"); return
    assert not any(k[0] == n and k[1] != "tune" for k in D), "test rows without a frozen choice"
    json.dump(dict(rec, what="clock, read end, axes (degrees), thresholds and margins, frozen from the tuning rows before any test row was run", written=time.strftime("%Y-%m-%d %H:%M:%S")), open(fn, "w"), indent=1)
    say("%s: clock %.3f, read end %.3f, smaller F %.2f %s; frozen in %s, SHA-256 %s" % (n, c["clock"], c["read_end"], c["min_F"], "(%s)" % note if note else "", os.path.basename(fn), sha(fn)))


def read_test(D, st, fz, what, scale, zk="Z"):
    c, j, ax = fz["clock"], fz["j"], fz["axes"]; A, B_ = [D[key(r)] for r in rows_of(st, "tune", 0, c)]; rr = [D.get(key(r)) for r in rows_of(st, what, scale, c)]
    if any(r is None for r in rr):
        return None
    pq = list(zip(rr[::2], rr[1::2])); good = [p for p in pq if not (p[0]["failed"] or p[1]["failed"])]; failed = [key(r) for r in rr if r["failed"]]; fin = lambda v: [float(x) if math.isfinite(x) else None for x in v]
    y = dict(noise_scale=scale, W_um=W1 / scale ** 2, pairs=len(pq), slots=0, wrong=None, lowest_right=None, F=None, speed=None, rows_failed=len(failed), speed_40fs=None, spread=None, density_min=None, wrong_slots=[], failed=failed)
    if good:
        q = R.count(ax, R.ports(A[zk], B_[zk], j), [R.ports(a[zk], b[zk], j) for a, b in good], names=[a["pair"] for a, b in good]); rows = [r for p in good for r in p]
        y.update(slots=q["n"], wrong=three(q["wrong"]), lowest_right=three(fin(q["lowest"])), F=three(fin(q["F"])), spread=three(fin(q["spread"])), speed=max(r["umax"] for r in rows), speed_40fs=max(r["umax_40fs"] for r in rows), density_min=min(r["density_min"] for r in rows),
                 wrong_slots=[dict(pair=w[0], slot=w[1], input=w[2], output=w[3], level=w[4]) for w in q["wrong_slots"]])
    return y


def needs_less(D, n):
    y = read_test(D, SETS[n], load(OUT, "choice_%s.json" % n), "test", 1); return None if y is None else bool(y["rows_failed"] or max(y["wrong"].values()) > 0)


def one_set(D, n, zk="Z"):
    """a set of the result file; with another read zk the clock stays the frozen one, axes and read end are derived anew from the tuning rows"""
    st = SETS[n]; pts = [point(D, st, c, zk) for c in st["clocks"]]
    if any(p is None for p in pts):
        return None
    fn = os.path.join(OUT, "choice_%s.json" % n); fz = load(fn) if os.path.exists(fn) else None; c, note = pick(pts); a1, a2 = pick(pts, "ok_first_rule"), pick(pts, "ok_40fs")
    if fz and zk == "Z":
        assert c["clock"] == fz["clock"] and json.loads(json.dumps(c["axes"])) == fz["axes"]
    elif fz:
        c = [p for p in pts if p["clock"] == fz["clock"]][0]; fz = dict(fz, j=c["j"], axes=c["axes"])
    tt = [y for y in (read_test(D, st, fz, w, s, zk) for w, s in (("test", 1), ("test", 2), ("less", 0.5))) if y] if fz else []; t1 = [y for y in tt if y["noise_scale"] == 1]
    works = None if not t1 else bool(max(c["wrong_nf"]) == 0 and t1[0]["rows_failed"] == 0 and max(t1[0]["wrong"].values()) == 0)
    cl = [dict(clock=p["clock"], read_end=p["read_end"], size0=p["size0"], size1=p["size1"], angle_deg=p["angle_deg"], wave_unequal=p["wave_unequal"], margin=p["margin"] and three(p["margin"]), F=p["F"] and three(p["F"]), wrong_tuning=p["wrong"] and three(p["wrong"]), slots_tuning=p["n"],
               wrong_noise_free=p["wrong_nf"] and three(p["wrong_nf"]), speed_thermal=p["speed_thermal"], speed_noise_free=p["speed_noise_free"], rows_failed=p["rows_failed"], admissible=p["admissible"], why_not=p["why_not"], speed_thermal_40fs=p["speed_thermal_40fs"], speed_noise_free_40fs=p["speed_noise_free_40fs"],
               spread=p["spread"] and three(p["spread"]), lowest_right=p["lowest"] and three(p["lowest"]), density_min=p["density_min"], density_min_noise_free=p["density_min_noise_free"], axes=p["axes"], failed=p["failed"], every_read_end=p.get("every_read_end")) for p in pts]
    return dict(name=n, geometry=st["geometry"], design=st["design"], contact=st["contact"], R_ohm_um=st["R_ohm_um"], form=st["form"], noise="thermal, section 4 of the plan", W_um=W1, clocks=cl, chosen_clock=c["clock"], chosen_note=note, test=tt, works=works,
                source_end=st["end"], g_c=st["gc"], l_c_nm=st["lc"], levels=st["bit"], clock_on=st["clock_on"], lengths_nm=st["lengths"],
                clock_chosen_with_largest_speed_at_most_0386=dict(clock=a1[0] and a1[0]["clock"], note=a1[1]), clock_chosen_with_40fs_speed_at_most_0386=dict(clock=a2[0] and a2[0]["clock"], note=a2[1]))


# ================================================================ stage 2
def held():
    H = PV["held_states"]["mirror_M0"]; sets, rows = {}, []; X = lambda n, b: dict(SETS[b], name=n)

    def add(n, base, clocks, **kw):
        sets[n] = dict(X(n, base), **kw)
        for c in clocks:
            for b in (0, 1):
                rows.append(dict(set=n, what="held", clock=c, bit=b, scale=0, pair=0, arm=None, seed=None, W_um=None))
    for con in H["contacts"]:
        for f in H["forms"]:
            add("M0 %s %s" % (con, f), "M220", H["clocks"], contact=con, form=f, gc=CON[con][0], lc=CON[con][1])
    for r in (0, 150):
        for f in ("P", "V"):
            for e in ("density", "pressure"):
                add("quarter %d %s %s" % (r, f, e), "QB0", H["clocks"] + ([0.120] if r == 0 and f == "P" else [0.400] if r == 150 else []), R_ohm_um=r, form=f, end=e)
    f = start("held", rows, dict(sets=sets)); d = load(f); out = []
    for r in d["rows"]:
        s = sets[r["set"]]; q = s["geometry"] == "quarter"
        out.append(dict(geometry=s["geometry"], design=s["design"] if not q else None, contact=s["contact"] if not q else None, R_ohm_um=s["R_ohm_um"] if q else None, form=s["form"], clock=r["clock"], bit=r["bit"], cells=240 if q else 480, Z=r["Z"], Z_ends=r.get("Z_ends"),
                        second_harmonic=r["second_harmonic"], umax=r["umax"], failed=r["failed"], source_end=s["end"] if q else None, umax_third_slot=r["umax_third_slot"], density_min=r["density_min"], failed_at=r["failed_at"], charge_change=r["charge_change"], Z_part6=r["Z_part6"], Z_plan_y=r["Z_plan_y"], Z_wave=r["Z_wave"]))
    fn = os.path.join(HERE, "held_second.json"); json.dump(dict(code="second", written=time.strftime("%Y-%m-%d %H:%M:%S"), row_file=os.path.basename(f), rows=out), open(fn, "w"), indent=1); say("held_second.json: %d rows, SHA-256 %s" % (len(out), sha(fn))); held_tables(out)


def held_tables(rows):
    P = []; p = P.append; cz = lambda r, k="Z", j=1: complex(*r[k][j]); G = {}
    for r in rows:
        G.setdefault((r["geometry"], r["contact"], r["R_ohm_um"], r["form"], r["source_end"]), {}).setdefault(r["clock"], {})[r["bit"]] = r
    uq = lambda g, c: None if g is None or c not in g or g[c][0]["failed"] or g[c][1]["failed"] else abs(cz(g[c][1]) - cz(g[c][0]))
    f = lambda v, d=4: "-" if v is None else "%.*f" % (d, v)
    for con in ("none", "c50", "c220"):
        for fm in ("P", "V"):
            g = G["mirror", con, None, fm, None]; p("\n**Mirrored arm, contact %s, form %s** (read end 42.864)\n\n| clock | sizes bit 0, bit 1 | angle (deg) | wave for unequal bits | largest fluid speed bit 0, bit 1 | 2-THz part of the density at x = 0 / left end / right end: bit 0; bit 1 | smallest density | wave for unequal bits, quarter cell: ideal end, density form / pressure form / 150 ohm um |\n|---|---|---|---|---|---|---|---|" % (con, fm))
            for c in sorted(g):
                a, b = g[c][0], g[c][1]; h = lambda r: " / ".join(f(r["second_harmonic"][k], 3) for k in ("centre", "left_end", "right_end")); q = [f(uq(G.get(("quarter", None, r, fm, e)), c)) for r, e in ((0, "density"), (0, "pressure"), (150, "density"))]
                if a["failed"] or b["failed"]:
                    p("| %.3f | %s | | | | | | %s |" % (c, "; ".join("bit %d failed at t = %.1f" % (r["bit"], r["failed_at"]) for r in (a, b) if r["failed"]), " / ".join(q))); continue
                p("| %.3f | %.4f, %.4f | %.2f | %.4f | %.4f, %.4f | %s; %s | %.3f, %.3f | %s |" % (c, abs(cz(a)), abs(cz(b)), np.degrees(np.angle(cz(b) / cz(a))), uq(g, c), a["umax"], b["umax"], h(a), h(b), a["density_min"], b["density_min"], " / ".join(q)))
    p("\n**Quarter cell** (read end 42.864)\n\n| source end | form | clock | sizes bit 0, bit 1 | angle (deg) | wave for unequal bits | largest fluid speed bit 0, bit 1 | 2-THz part of the density at x = 0 / right end: bit 0; bit 1 |\n|---|---|---|---|---|---|---|---|")
    for (geo, con, r, fm, e), g in G.items():
        if geo == "quarter":
            for c in sorted(g):
                a, b = g[c][0], g[c][1]; h = lambda y: " / ".join(f(y["second_harmonic"][k], 3) for k in ("centre", "right_end"))
                p("| %s ohm um, %s form | %s | %.3f | %.4f, %.4f | %.2f | %.4f | %.4f, %.4f | %s; %s |" % (r, e, fm, c, abs(cz(a)), abs(cz(b)), np.degrees(np.angle(cz(b) / cz(a))), uq(g, c), a["umax"], b["umax"], h(a), h(b)))
    good = [r for r in rows if not r["failed"]]; dif = lambda k: max(abs(cz(r, "Z", j) - cz(r, k, j)) for r in good for j in range(5)); p("\nLargest difference of the read of part A from Part VI's y over these %d noise-free states and five read ends: %.4f as the formula is written, %.4f without the clock's own swing at the wall (Z_plan_y against Z_part6)" % (len(good), dif("Z_part6"), max(abs(cz(r, "Z_plan_y", j) - cz(r, "Z_part6", j)) for r in good for j in range(5))))
    t = "\n".join(P); print(t); open(os.path.join(HERE, "logs", "held_tables.md"), "w", encoding="utf-8").write(t + "\n")


# ================================================================ result file and tables
f4 = lambda v, d=4: "-" if v is None else "%.*f" % (d, v)
tr = lambda v, f: "-" if v is None else " / ".join("-" if v[o] is None else f % v[o] for o in OUTPUTS)
LONG = lambda s: ("quarter, %g ohm um%s" % (s["R_ohm_um"], ", pressure kept" if s["source_end"] == "pressure" else "") if s["geometry"] == "quarter" else "mirror, design %s, contact %s" % (s["design"], s["contact"])) + ", form " + s["form"]


def tables(sets):
    P = []; p = P.append
    p("### All sets\n\n| set | cell, contact, form | chosen clock (note) | wave for unequal bits | smaller F of SUM and CARRY: tuning; test | largest fluid speed at the chosen clock: noise-free; thermal test rows, any point and step; 40-fs average | wrong SUM / CARRY / OR of 1,024 at scale 1 | at scale 2 | step 4b (scale 0.5) | works |\n|---|---|---|---|---|---|---|---|---|---|")
    w = lambda y: "-" if y is None else ("no slot can be read" if y["wrong"] is None else tr(y["wrong"], "%d") + ("" if y["slots"] == 1024 else " of %d" % y["slots"])) + (", %d rows failed" % y["rows_failed"] if y["rows_failed"] else "")
    for s in sets:
        c = [x for x in s["clocks"] if x["clock"] == s["chosen_clock"]][0]; t = {y["noise_scale"]: y for y in s["test"]}; y = t.get(1)
        p("| %s | %s | %.3f%s | %s | %s; %s | %s; %s; %s | %s | %s | %s | %s |" % (s["name"], LONG(s), s["chosen_clock"], " (%s)" % s["chosen_note"] if s["chosen_note"] else "", f4(c["wave_unequal"]), "%.2f" % min(c["F"]["SUM"], c["F"]["CARRY"]) if c["F"] else "-", "%.2f" % min(y["F"]["SUM"], y["F"]["CARRY"]) if y and y["F"] else "-",
          f4(c["speed_noise_free"]), f4(y and y["speed"]), f4(y and y["speed_40fs"]), w(y), w(t.get(2)), w(t[0.5]) if 0.5 in t else "not needed" if y and s["works"] else "-", {None: "-", True: "yes", False: "no"}[s["works"]]))
    p("\n### Tuning rows, set by set\n")
    for s in sets:
        p("**%s** (%s)\n\n| clock | read end | sizes bit 0, bit 1 | angle (deg) | wave for unequal bits | margins SUM / CARRY / OR | F SUM / CARRY / OR | wrong of %s slots | wrong without noise | fluid speed: noise-free; thermal at any point and step; thermal, 40-fs average | smallest density noise-free, thermal | admissible |\n|---|---|---|---|---|---|---|---|---|---|---|---|" % (s["name"], LONG(s), s["clocks"][0]["slots_tuning"]))
        for c in s["clocks"]:
            b = "**" if c["clock"] == s["chosen_clock"] else ""
            p("| %s%.3f%s | %s | %s, %s | %s | %s | %s | %s | %s | %s | %s; %s; %s | %s, %s | %s |" % (b, c["clock"], b, c["read_end"], f4(c["size0"]), f4(c["size1"]), f4(c["angle_deg"], 2), f4(c["wave_unequal"]), tr(c["margin"], "%.4f"), tr(c["F"], "%.2f"), tr(c["wrong_tuning"], "%d"), tr(c["wrong_noise_free"], "%d"),
              f4(c["speed_noise_free"]), f4(c["speed_thermal"]), f4(c["speed_thermal_40fs"]), f4(c["density_min_noise_free"], 3), f4(c["density_min"], 3), "yes" if c["admissible"] else "no: " + c["why_not"]))
        a1, a2 = s["clock_chosen_with_largest_speed_at_most_0386"], s["clock_chosen_with_40fs_speed_at_most_0386"]; g = lambda a: "-" if a["clock"] is None else "%.3f%s" % (a["clock"], " (%s)" % a["note"] if a["note"] else "")
        p("\nchosen: %.3f%s. With the largest speed of the thermal rows at any point and step at most 0.386: %s. With their 40-fs average at most 0.386: %s.\n" % (s["chosen_clock"], " (%s)" % s["chosen_note"] if s["chosen_note"] else "", g(a1), g(a2)))
    p("\n### Test rows (frozen clock, read end, axes, thresholds)\n\n| set | clock, read end | noise scale (width) | wrong SUM / CARRY / OR | slots | lowest right level SUM / CARRY / OR | F SUM / CARRY / OR | fluid speed at any point and step; 40-fs average | smallest density | rows failed |\n|---|---|---|---|---|---|---|---|---|---|")
    for s in sets:
        c = [x for x in s["clocks"] if x["clock"] == s["chosen_clock"]][0]
        for y in s["test"]:
            p("| %s | %.3f, %.3f | %g (%.4f um) | %s | %d | %s | %s | %s; %s | %s | %d |" % (s["name"], s["chosen_clock"], c["read_end"], y["noise_scale"], y["W_um"], tr(y["wrong"], "%d"), y["slots"], tr(y["lowest_right"], "%.3f"), tr(y["F"], "%.2f"), f4(y["speed"]), f4(y["speed_40fs"]), f4(y["density_min"], 3), y["rows_failed"]))
    return "\n".join(P)


def result():
    D = stored(); sets = [s for s in (one_set(D, n) for n in SETS) if s]; main = [s for s in sets if s["source_end"] != "pressure"]; ex = [s for s in sets if s["source_end"] == "pressure"]; other = {}
    for v in ("part6", "plan_y", "wave"):
        other[v] = []
        for s in sets:
            x = one_set(D, s["name"], "Z_" + v); c = [q for q in x["clocks"] if q["clock"] == s["chosen_clock"]][0]
            other[v].append(dict(name=s["name"], chosen_clock=s["chosen_clock"], read_end=c["read_end"], size0=c["size0"], size1=c["size1"], angle_deg=c["angle_deg"], wave_unequal=c["wave_unequal"], F_tuning=c["F"], test=[{k: y[k] for k in ("noise_scale", "slots", "wrong", "F", "rows_failed")} for y in x["test"]]))
    rec = dict(code="second", made_by="driver", written=time.strftime("%Y-%m-%d %H:%M:%S"), row_files=[os.path.basename(f) for f in files()], read="part A of the plan as written: Z = phasor of [K (h - h_ref) - P/h_s] at the wall over (K + nu^ s)", sets=main,
               sets_with_the_pressure_kept_at_the_source_end=ex, same_rows_with_other_reads=other)
    fn = os.path.join(HERE, "result_second.json"); json.dump(rec, open(fn + ".tmp", "w"), indent=1); os.replace(fn + ".tmp", fn); t = tables(main + ex)
    t += "\n\n### The same rows with other reads (clock frozen with the read of part A; axes, thresholds and read end from the tuning rows with the other read)\n\n| set | read | sizes bit 0, bit 1 | angle (deg) | wave for unequal bits | smaller F of SUM and CARRY: tuning; test scale 1; scale 2 | wrong at scale 1 | wrong at scale 2 |\n|---|---|---|---|---|---|---|---|"
    mf = lambda F: "-" if not F else "%.2f" % min(F["SUM"], F["CARRY"])
    for i, s in enumerate(sets):
        c = [q for q in s["clocks"] if q["clock"] == s["chosen_clock"]][0]; L = [("part A as written", dict(size0=c["size0"], size1=c["size1"], angle_deg=c["angle_deg"], wave_unequal=c["wave_unequal"], F_tuning=c["F"], test=s["test"]))] + [(dict(part6="Part VI's y, last cell", plan_y="part A without the clock's swing", wave="first sitting's read")[v], other[v][i]) for v in other]
        for lab, x in L:
            y = {q["noise_scale"]: q for q in x["test"]}; t += "\n| %s | %s | %s, %s | %s | %s | %s; %s; %s | %s | %s |" % (s["name"], lab, f4(x["size0"]), f4(x["size1"]), f4(x["angle_deg"], 2), f4(x["wave_unequal"]), mf(x["F_tuning"]), mf(y.get(1, {}).get("F")), mf(y.get(2, {}).get("F")), tr(y.get(1, {}).get("wrong"), "%d"), tr(y.get(2, {}).get("wrong"), "%d"))
    print(t); open(os.path.join(HERE, "logs", "tables.md"), "w", encoding="utf-8").write(t + "\n"); say("result_second.json: %d sets and %d with the pressure kept; SHA-256 %s" % (len(main), len(ex), sha(fn)))


# ================================================================ checks without a run
def check():
    """the reader on this morning's rows of the same code (contact/second2/rows), against contact/second2/result_second.json; the seeds of the whole plan"""
    C2 = os.path.join(os.path.dirname(MODEL), "contact", "second2"); res = {(s["design"], s["R"], s["law"], s["noise_rule"]): s for s in load(C2, "result_second.json")["sets"]}; D = {}; n = 0; worst = 0.0
    me = {("N", 0): dict(name="old0", clocks=[0.120], S=50), ("N", 150): dict(name="old150", clocks=[0.400], S=51)}
    for f in sorted(os.listdir(os.path.join(C2, "rows"))):
        if f.startswith(("tune_", "test_")) and f.endswith(".json") and not f.endswith(".job.json"):
            for r in load(C2, "rows", f)["rows"]:
                k = (r["design"], r["R"]); st = me.get(k)
                if st and r["law"] == 0 and r["rule"] == "B" and r["clock"] == st["clocks"][0] and r["scale"] in (0, 1, 2):
                    z = np.array(r["Z"], float); q = dict(set=st["name"], what=r["what"], clock=r["clock"], scale=r["scale"], pair=0 if r["scale"] == 0 else r["pair"], arm=r["arm"], Z=(z[..., 0] + 1j * z[..., 1]).T, failed=r["failed"], umax=r["umax"], umax_40fs=0.0, density_min=r["density_min"], seed=r["seed"], W_um=None); D[key(q)] = q
    for (d, r), st in me.items():
        for what in ("tune", "test"):                                       # the pairs of this morning are numbered otherwise: number them from 0
            for sc in (1, 2):
                ps = sorted({k[4] for k in D if k[0] == st["name"] and k[1] == what and k[3] == sc}); new = {}
                for i, p_ in enumerate(ps):
                    for a in "AB":
                        q = D.pop((st["name"], what, st["clocks"][0], sc, p_, a)); q["pair"] = i; new[key(q)] = q
                D.update(new)
        x = point(D, st, st["clocks"][0]); o = res[d, r, 0, "B"]; c = [y for y in o["clocks"] if y["clock"] == st["clocks"][0]][0]; pairs = [(x[a], c[b]) for a, b in (("read_end", "read_end"), ("size0", "size0"), ("size1", "size1"), ("angle_deg", "angle_deg"), ("wave_unequal", "wave_unequal"), ("speed_thermal", "speed_thermal"), ("speed_noise_free", "speed_noise_free"))]
        pairs += [(x["margin"][i], c["margin"][q]) for i, q in enumerate(OUTPUTS)] + [(x["F"][i], c["F"][q]) for i, q in enumerate(OUTPUTS)] + [(x["wrong"][i], c["wrong_tuning"][q]) for i, q in enumerate(OUTPUTS)]
        if o["chosen_clock"] == st["clocks"][0]:
            for y in o["test"]:
                if y["noise_scale"] in (1, 2):
                    z = read_test(D, st, dict(clock=st["clocks"][0], j=x["j"], axes=x["axes"]), "test", y["noise_scale"]); pairs += [(z[a][q], y[a][q]) for a in ("wrong", "lowest_right", "F") for q in OUTPUTS] + [(z["slots"], y["slots"]), (z["speed"], y["speed"])]
        w = max(abs(a - b) for a, b in pairs); worst = max(worst, w); n += len(pairs); print("  reader on this morning's rows %s, %g ohm um, clock %.3f: %d numbers against contact/second2/result_second.json, largest difference %.1e" % (d, r, st["clocks"][0], len(pairs), w))
    ok = worst < 1e-9; s = [r["seed"] for st in SETS.values() for c in st["clocks"] for (w_, sc) in KIND for r in rows_of(st, w_, sc, c)]; ok &= len(s) == len(set(s))
    print("  seeds of all sets, clocks and kinds: %d, different %d, from %d to %d" % (len(s), len(set(s)), min(s), max(s))); print("checks " + ("passed" if ok else "FAILED")); return ok


def main(a):
    names = a[1:] or list(SETS)
    if a[0] == "batch":
        batch(a[1])
    elif a[0] == "chain":
        chain(a[1:])
    elif a[0] == "check":
        sys.exit(0 if check() else 1)
    elif a[0] == "held":
        held()
    elif a[0] == "tune":
        run("tune", [r for n in names for c in SETS[n]["clocks"] for r in rows_of(SETS[n], "tune", 0, c) + rows_of(SETS[n], "tune", 1, c)])
    elif a[0] == "choose":
        [freeze(n) for n in names]
    elif a[0] == "test":
        fz = {n: load(OUT, "choice_%s.json" % n)["clock"] for n in names}; run("test", [r for n in names for sc in (1, 2) for r in rows_of(SETS[n], "test", sc, fz[n])])
    elif a[0] == "less":
        D_ = stored(); who = [n for n in names if needs_less(D_, n)]; say("step 4b for: " + (", ".join(who) or "no set")); run("less", [r for n in who for r in rows_of(SETS[n], "less", 0.5, load(OUT, "choice_%s.json" % n)["clock"])])
    elif a[0] == "read":
        result()


if __name__ == "__main__":
    main(sys.argv[1:]) if len(sys.argv) > 1 else sys.exit(__doc__)
