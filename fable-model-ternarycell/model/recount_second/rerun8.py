# Step (6): a sample of stored arm rows run again with the code's own engines (unchanged copies in engine\), compared with the stored ones.
#   PY_VENV  rerun8.py sample            draws the sample with the seed below and stores rerun\sample8.json (what is run, before it is run)
#   PY_SYS   rerun8.py cpu <a> <b> ...   runs the processor's tiles number a, b ... one after the other, one thread; one result file per tile
#   PY_VENV  rerun8.py card              runs the card's rows (only through common\with_gpu.py)
#   PY_VENV  rerun8.py compare           compares every stored number and writes rerun8_result.json
# A processor row is run in the tile of 16 rows in which it was made; a row of the card in any batch (ROWS8.md, section 2, and again8.py).
import json, os, sys, time
for _k in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ.setdefault(_k, "1")
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); ENG = os.path.join(HERE, "engine"); OUT = os.path.join(HERE, "rerun")
SEC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "second")
SEED = 2026122710                        # written here before the sample was drawn
SPEC = ("kind", "eps", "states", "g", "friction_ps", "clock", "noise_scale", "seed", "inner", "outer")      # all that an engine needs


def load(rel):
    with open(os.path.join(SEC, rel), encoding="utf8") as f:
        return json.load(f)


def name(r):
    return [r.get(k) for k in ("set", "part", "group", "cell", "kind")]


def lab(d):
    return d["engine"]["device"] + " " + d["runs"][0]["precision"]


def sample():
    import glob
    rng = np.random.default_rng(SEED)
    files = {}
    for p in sorted(glob.glob(os.path.join(SEC, "rows", "*_g??.json"))):
        d = load(os.path.join("rows", os.path.basename(p)))
        files[os.path.basename(p)] = dict(lab=lab(d), set=d["set"], part=d["part"], group=d["group"], lanes=d["runs"][0].get("noise"), runs=[r["rows"] for r in d["runs"]],
                                          lost=[r["cell"] for r in d["rows"] if r["lost"]])
    tiles = []
    # processor: tiles of 16 rows, by kind of row
    def pick(what, cond, n):
        c = [(f, t) for f, i in files.items() if i["lab"].startswith("processor") and i["runs"] == [16, 16] and cond(i) for t in (0, 1)]
        for j in rng.choice(len(c), n, replace=False):
            tiles.append(dict(what=what, file=c[j][0], cells=[1, 8] if c[j][1] == 0 else [9, 16]))
    scale = {"tune0": 0, "tune1": 1, "test1": 1, "test2": 2}
    pick("double precision, no noise", lambda i: i["lab"] == "processor f8", 1)
    pick("single precision, no noise", lambda i: i["lab"] == "processor f4" and scale[i["part"]] == 0, 1)
    pick("single precision, noise scale 1", lambda i: i["lab"] == "processor f4" and scale[i["part"]] == 1 and i["lanes"] is not None, 3)
    pick("single precision, noise scale 2", lambda i: i["lab"] == "processor f4" and scale[i["part"]] == 2 and not i["lost"], 1)
    tiles.append(dict(what="single precision, noise scale 2, tile with the lost row (chosen, not drawn)", file="R-SG-40_test2_g07.json", cells=[1, 8]))
    pick("single precision, noise from 601 lanes", lambda i: i["lab"] == "processor f4" and i["lanes"] is None and scale[i["part"]] == 1, 1)
    # card, double precision: single rows drawn from all its files
    f8 = [(f, k) for f, i in files.items() if i["lab"] == "card f8" for k in range(32)]
    card8 = [dict(file=f8[j][0], row=int(f8[j][1])) for j in sorted(rng.choice(len(f8), 68, replace=False))]
    # card, single precision: 16 rows of every set and part
    card4 = []
    groups = {}
    for f, i in files.items():
        if i["lab"] == "card f4":
            groups.setdefault((i["set"], i["part"]), []).extend((f, k) for k in range(32))
    for key in sorted(groups):
        c = groups[key]
        card4 += [dict(file=c[j][0], row=int(c[j][1])) for j in sorted(rng.choice(len(c), 16, replace=False))]
    for f, i in files.items():                                   # and the card's lost rows (chosen, not drawn)
        if i["lab"] == "card f4" and i["lost"]:
            d = load(os.path.join("rows", f))
            for k, r in enumerate(d["rows"]):
                if r["lost"] and dict(file=f, row=k) not in card4:
                    card4.append(dict(file=f, row=k, chosen="lost row"))
    # raw rows of set U made by the card in double precision (trims): one file of each length
    trims = ["u_trim1_85_eps-20_01.json", "u_trim1_40_eps-10_01.json", "u_trim2_85_eps+10_01.json", "u_trim3_40_eps+20_01.json"]
    # the same rows on another engine: 16 noisy rows of the card's single precision on the processor in double precision (601 lanes)
    c = [f for f, i in files.items() if i["lab"] == "card f4" and i["part"] == "test1" and i["set"].startswith(("S-SG", "B2"))]
    x = c[int(rng.integers(len(c)))]
    tiles.append(dict(what="cross check: rows of the card (single precision) on the processor in double precision, 601 lanes", file=x, cells=[1, 8], cross=True))
    os.makedirs(OUT, exist_ok=True)
    s = dict(seed=SEED, time=time.strftime("%Y-%m-%d %H:%M:%S"), tiles=tiles, card_f8=card8, card_f4=card4, trims=trims)
    with open(os.path.join(OUT, "sample8.json"), "w", encoding="utf8", newline="\n") as f:
        json.dump(s, f, indent=1)
    print(len(tiles), "tiles,", len(card8), "rows card f8,", len(card4), "rows card f4,", len(trims), "trim files")
    for i, t in enumerate(tiles):
        print(i, t)


def pack(rows, info):
    import arms8 as A
    return dict(rows=[dict(y=A.pack(r["y"]), umax=r["umax"], density_min=r["density_min"], lost=r["lost"], lost_at=r["lost_at"]) for r in rows], runs=info)


def write(path, o):
    with open(path + ".tmp", "w", encoding="utf8") as f:
        json.dump(o, f, allow_nan=False)
    os.replace(path + ".tmp", path)


def cpu(which):
    sys.path.insert(0, ENG)
    import arms8 as A
    S = json.load(open(os.path.join(OUT, "sample8.json"), encoding="utf8"))
    for i in which:
        t = S["tiles"][i]; path = os.path.join(OUT, "tile%d.json" % i)
        if os.path.exists(path):
            continue
        d = load(os.path.join("rows", t["file"])); old = [r for r in d["rows"] if t["cells"][0] <= r["cell"] <= t["cells"][1]]; todo = [{k: r[k] for k in SPEC if k in r} for r in old]
        noisy = old[0]["noise_scale"] > 0
        if t.get("cross"):
            prec, lanes = "f8", 601
        else:
            prec = d["runs"][0]["precision"]; n = d["runs"][0].get("noise"); lanes = (601 if n is None or n.startswith("601") else 72) if noisy else None
        t0 = time.time(); new, info = A.run(todo, prec, per=16, lanes=lanes)
        write(path, dict(tile=t, names=[name(r) for r in old], precision=prec, lanes=lanes, engine=A.engine(), finished=time.strftime("%Y-%m-%d %H:%M:%S"), seconds=time.time() - t0, **pack(new, info)))
        print("[%s] tile %d %s cells %s: %.0f s" % (time.strftime("%H:%M:%S"), i, t["file"], t["cells"], time.time() - t0), flush=True)


def card():
    sys.path.insert(0, ENG)
    import torch
    print("card:", torch.cuda.is_available(), torch.cuda.get_device_name(0), flush=True)
    import card8 as K, cell8_f4 as F
    S = json.load(open(os.path.join(OUT, "sample8.json"), encoding="utf8")); cache = {}
    def rows(L):
        out = []
        for x in L:
            if x["file"] not in cache:
                cache[x["file"]] = load(os.path.join("rows", x["file"]))
            out.append(cache[x["file"]]["rows"][x["row"]])
        return out
    jobs = [("card_f4", rows(S["card_f4"]), F.run_batch, F.engine), ("card_f8", rows(S["card_f8"]), None, K.engine)]
    tr = [r for f in S["trims"] for r in load(os.path.join("raw", f))["rows"]]
    jobs.append(("card_f8_trims", tr, None, K.engine))
    for nm, old, batch, eng in jobs:
        path = os.path.join(OUT, nm + ".json")
        if os.path.exists(path):
            continue
        todo = [{k: r[k] for k in SPEC if k in r} for r in old]; t0 = time.time(); new, info = K.run_rows(todo, batch=batch)
        write(path, dict(names=[name(r) for r in old], engine=eng(), finished=time.strftime("%Y-%m-%d %H:%M:%S"), seconds=time.time() - t0, **pack(new, info)))
        print("[%s] %s: %d rows, %.0f s" % (time.strftime("%H:%M:%S"), nm, len(old), time.time() - t0), flush=True)


def arr(r):
    return np.array([[complex(np.nan if a is None else a, np.nan if b is None else b) for a, b in s] for s in r["y"]])


def compare():
    S = json.load(open(os.path.join(OUT, "sample8.json"), encoding="utf8")); R8 = json.load(open(os.path.join(HERE, "recount8_second.json"), encoding="utf8"))
    st = {s["friction_ps"]: s["step"] for s in R8["sets"] if s["name"].startswith("R-SG")}
    res = []
    def one(what, old, new, eng, seconds, cross=False):
        worst = u = l = 0.0; same_nan = same_lost = True; vals = 0; n = 0; identical = 0; lost = 0; rms = []
        for o, r in zip(old, new):
            a, b = arr(o), arr(r); q = np.abs(a - b); same_nan &= bool(np.array_equal(np.isnan(a), np.isnan(b))); vals += int(np.isfinite(q).sum()); s = st[o["friction_ps"]]
            m = float(np.nanmax(q)) / s; worst = max(worst, m); rms.append(float(np.nanmean(q ** 2)) / s ** 2); identical += m == 0.0
            u, l = max(u, abs(o["umax"] - r["umax"])), max(l, abs(o["density_min"] - r["density_min"])); same_lost &= o["lost"] == r["lost"] and (not o["lost"] or abs(o["lost_at"] - r["lost_at"]) < (1e-9 if not cross else 0.1)); lost += bool(o["lost"]); n += 1
        e = dict(what=what, rows=n, engine=eng, outputs_compared=vals, largest_difference_steps=worst, rms_difference_steps=float(np.sqrt(np.mean(rms))), rows_with_no_difference_in_any_output=int(identical), same_missing_outputs=same_nan,
                 same_losses=bool(same_lost), lost_rows=lost, largest_difference_speed=u, largest_difference_density=l, seconds=round(seconds, 1))
        res.append(e); print(e)
    for i, t in enumerate(S["tiles"]):
        p = os.path.join(OUT, "tile%d.json" % i)
        if not os.path.exists(p):
            print("tile", i, "is missing"); continue
        n = json.load(open(p, encoding="utf8")); d = load(os.path.join("rows", t["file"])); old = [r for r in d["rows"] if t["cells"][0] <= r["cell"] <= t["cells"][1]]
        assert [name(r) for r in old] == n["names"]
        one("%s, %s cells %d to %d" % (t["what"], t["file"][:-5], *t["cells"]), old, n["rows"], "processor, " + n["precision"], n["seconds"], bool(t.get("cross")))
    for nm, L in (("card_f8", S["card_f8"]), ("card_f4", S["card_f4"])):
        p = os.path.join(OUT, nm + ".json")
        if not os.path.exists(p):
            print(nm, "is missing"); continue
        n = json.load(open(p, encoding="utf8")); cache = {}
        old = [cache.setdefault(x["file"], load(os.path.join("rows", x["file"])) if x["file"] not in cache else cache[x["file"]])["rows"][x["row"]] for x in L]; assert [name(r) for r in old] == n["names"]
        by = {}
        for o, r in zip(old, n["rows"]):
            by.setdefault((o["set"].rsplit("-", 1)[0], o["noise_scale"]), []).append((o, r))
        one(nm + ", all", old, n["rows"], nm, n["seconds"])
        for k in sorted(by):
            one("%s, sets %s, noise scale %d" % (nm, *k), [x[0] for x in by[k]], [x[1] for x in by[k]], nm, 0.0)
    p = os.path.join(OUT, "card_f8_trims.json")
    if os.path.exists(p):
        n = json.load(open(p, encoding="utf8")); old = [r for f in S["trims"] for r in load(os.path.join("raw", f))["rows"]]; one("card_f8, rows of set U's trims (raw)", old, n["rows"], "card_f8", n["seconds"])
    write(os.path.join(HERE, "rerun8_result.json"), dict(time=time.strftime("%Y-%m-%d %H:%M:%S"), seed_of_the_sample=S["seed"], sample_drawn=S["time"], results=res))


if __name__ == "__main__":
    a = sys.argv[1:]
    {"sample": lambda: sample(), "cpu": lambda: cpu([int(x) for x in a[1:]]), "card": card, "compare": compare}[a[0]]()
