# Blind recount of the second code: the tests of PLAN8 2.7 and of amendment A1 (item 4) again from the stored raw rows.
# Written before the driver's test programs, results or report were opened. Reads second\raw, second\rows and the stored HS rows
# of Part VII's second code (part7\model3\second\rows\tune_HS-*.json, test_HS-*.json). Writes checks8_tests.json.
import glob, json, math, os, time
import numpy as np
import rows_in as R
import recount8 as C

HERE = os.path.dirname(os.path.abspath(__file__))
P7 = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "part7", "model3", "second", "rows")
STEP = {}
D0 = {}
for f in ("85", "40"):
    F = R.files()
    p = R.Part("R-SG-" + f, "tune0", F[("R-SG-" + f, "tune0")])
    STEP[0.85 if f == "85" else 0.40] = C.step_axis(p)
out = dict(code="second", made_by="recount", what="tests of 2.7 and A1 item 4 from the stored raw rows", time=time.strftime("%Y-%m-%d %H:%M:%S"))


def ya(r):
    return np.array([[complex(np.nan if a is None else a, np.nan if b is None else b) for a, b in s] for s in r["y"]])


# (i) HS rows of round 3 again
old = {}
for p in sorted(glob.glob(os.path.join(P7, "tune_HS-*.json")) + glob.glob(os.path.join(P7, "test_HS-*.json"))):
    for r in json.load(open(p, encoding="utf8"))["rows"]:
        old[(r["set"], r["kind"], r["arm"], r["group"], round(r["clock"], 4), r["noise_scale"], r["seed"])] = r
res = []
for name in sorted(glob.glob(os.path.join(R.RAW, "hs_*.json"))) + sorted(glob.glob(os.path.join(R.RAW, "card_f?_hs.json"))):
    d = json.load(open(name, encoding="utf8"))
    lab = d["engine"]["device"] + " " + d["runs"][0]["precision"]
    stat = {}
    miss = 0
    for r in d["rows"]:
        key = (r["set"], r["old_kind"], r["arm"], r["group"], round(r["clock"], 4), r["noise_scale"], r["seed"])
        q = old.get(key)
        if q is None:
            miss += 1
            continue
        bits = "".join("H" if b else "L" for b in q["bits"])
        same = bits == r["states"] and set(r["g"]) == {1.0} and r["kind"] == "P" and q["arm_type"] == "A85S"
        s = STEP[r["friction_ps"]]["s"]
        dy = np.abs(ya(r) - ya(q)) / s
        k = (r["set"], r["noise_scale"])
        t = stat.setdefault(k, dict(set=r["set"], noise_scale=r["noise_scale"], rows=0, same_bits=True, largest_steps=0.0, largest_at_42_864=0.0, rms_steps_at_42_864=[]))
        t["rows"] += 1; t["same_bits"] &= bool(same); t["largest_steps"] = max(t["largest_steps"], float(np.nanmax(dy)))
        t["largest_at_42_864"] = max(t["largest_at_42_864"], float(np.nanmax(dy[1:, 1]))); t["rms_steps_at_42_864"].append(float(np.nanmean(dy[1:, 1] ** 2)))
    for t in stat.values():
        t["rms_steps_at_42_864"] = math.sqrt(float(np.mean(t["rms_steps_at_42_864"])))
        res.append(dict(file=os.path.basename(name), engine=lab, rows_without_a_partner=miss, **t))
out["HS_rows_again"] = res
for r in res:
    print(r)

# (iii) step on the coarse and on the fine grid
g = []
for f in ("85", "40"):
    e = dict(friction_ps=0.85 if f == "85" else 0.40)
    for x in (1, 2):
        d = json.load(open(os.path.join(R.RAW, "grid_%d_%s.json" % (x, f)), encoding="utf8"))
        a = {r["state"]: np.mean([complex(*r["y"][k][1]) for k in (1, 2, 3)]) for r in d["rows"]}
        S = ((a["PH"] + a["NL"]) - (a["PL"] + a["NH"])) / 2
        a3 = {r["state"]: complex(*r["y"][3][1]) for r in d["rows"]}
        S3 = ((a3["PH"] + a3["NL"]) - (a3["PL"] + a3["NH"])) / 2
        e["grid x %d" % x] = dict(cells=d["runs"][0]["cells"], step=float(abs(S)), theta_deg=math.degrees(float(np.angle(S))), step_slot_3=float(abs(S3)),
                                  theta_slot_3=math.degrees(float(np.angle(S3))))
    e["step_change_percent"] = 100 * (e["grid x 2"]["step"] / e["grid x 1"]["step"] - 1)
    e["angle_change_deg"] = e["grid x 2"]["theta_deg"] - e["grid x 1"]["theta_deg"]
    g.append(e)
    print(e)
out["grid"] = g

# A1 item 4: rows of the processor's engine run again on the card
cards = []
cache = {}
for name in sorted(glob.glob(os.path.join(R.RAW, "card_f?_*.json"))):
    if name.endswith("_hs.json"):
        continue
    d = json.load(open(name, encoding="utf8"))
    lab = "card " + d["runs"][0]["precision"]
    groups = {}
    miss = 0
    for r in d["rows"]:
        src = r["from_file"]
        if src not in cache:
            p = os.path.join(R.SEC, "rows", src) if os.path.exists(os.path.join(R.SEC, "rows", src)) else os.path.join(R.RAW, src)
            cache[src] = json.load(open(p, encoding="utf8"))["rows"]
        keys = [k for k in ("set", "part", "group", "cell", "kind", "test", "state", "before", "code", "outer_level", "eps", "seed", "states", "g", "noise_scale", "friction_ps") if k in r]
        q = [x for x in cache[src] if all(x.get(k) == r.get(k) for k in keys)]
        if len(q) != 1:
            miss += 1
            continue
        s = STEP[r["friction_ps"]]["s"]
        dy = np.abs(ya(r) - ya(q[0])) / s
        k = (r["friction_ps"], r["noise_scale"], r["from_precision"], r.get("from_noise"))
        t = groups.setdefault(k, dict(rows=0, largest_steps=0.0, largest_at_42_864=0.0, kinds=set(), eps=set(), clock_factors=set()))
        t["rows"] += 1; t["largest_steps"] = max(t["largest_steps"], float(np.nanmax(dy))); t["largest_at_42_864"] = max(t["largest_at_42_864"], float(np.nanmax(dy[:, 1])))
        t["kinds"].add(r["kind"]); t["eps"].add(r["eps"]); t["clock_factors"].update(round(abs(x), 3) for x in r["g"])
    for k, t in groups.items():
        c = dict(file=os.path.basename(name), engine=lab, friction_ps=k[0], noise_scale=k[1], stored_with=str(k[2]) + ", noise " + str(k[3]), rows=t["rows"],
                 largest_steps=t["largest_steps"], largest_at_42_864=t["largest_at_42_864"], kinds=sorted(t["kinds"]), eps=sorted(t["eps"]),
                 number_of_clock_factors=len(t["clock_factors"]), rows_without_a_partner=miss)
        cards.append(c); print(c)
out["card_against_processor"] = cards

# the two engines of the card against each other: same rows, same seeds
both = []
for tag in ("hs", "noise", "tune", "t0", "sizes", "length"):
    a = json.load(open(os.path.join(R.RAW, "card_f8_%s.json" % tag), encoding="utf8"))["rows"]
    b = json.load(open(os.path.join(R.RAW, "card_f4_%s.json" % tag), encoding="utf8"))["rows"]
    lab = lambda r: json.dumps([r.get(k) for k in ("set", "part", "old_kind", "arm", "group", "cell", "kind", "test", "state", "before", "code", "outer_level", "eps", "seed", "states", "g",
                                                   "noise_scale", "friction_ps", "clock")])
    B = {lab(r): r for r in b}
    m = {}
    n = 0
    for r in a:
        q = B.get(lab(r))
        if q is None:
            continue
        n += 1
        dy = np.abs(ya(r) - ya(q)) / STEP[r["friction_ps"]]["s"]
        m[r["noise_scale"]] = max(m.get(r["noise_scale"], 0.0), float(np.nanmax(dy)))
    both.append(dict(test=tag, rows_f8=len(a), rows_f4=len(b), pairs=n, largest_steps_by_noise_scale=m))
    print(both[-1])
out["card_f4_against_card_f8"] = both
json.dump(C.clean(out), open(os.path.join(HERE, "checks8_tests.json"), "w", encoding="utf8", newline="\n"), indent=1, allow_nan=False)
print(R.sha(os.path.join(HERE, "checks8_tests.json")))
