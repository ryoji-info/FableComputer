# -*- coding: utf-8 -*-
# g_cases2.py: copied from g_cases.py (this sitting's first subagent, 10:33) by the second subagent with the same task (about 17:00 JST, by the file's time).
# Changed: (a) it reads the files as they stand at 17:00 JST (result8_first.json is now in full size, 10:56:26); (b) it adds, for every
# case of the first sitting that used Part VII's noise of hot arms (F = 24 / 16 for a cell), the same case with the physics check's
# kinetic noise (F = 18.0 / 12.1; a cell's spread 0.0278 / 0.0413 steps, physics\REPORT.md, P2), marked new and kinetic_of; (c) it
# compares every case with the first sitting's list and with the list of 10:33 (card\g_cases.json); output card\g_cases2.json.
"""g_cases2.py (from g_cases.py): the list of cases of lane err (D1 of PLAN8.md, Section 7) as the source files stand at 17:00 JST.

usage: PY_VENV -B -X utf8 g_cases2.py        -> card\\g_cases2.json

It is the first sitting's cases8.py with these changes:
  1. lane arch's reader of published parts (arch\\reader8.py) is not opened here; its 12 cases are copied from the first sitting's
     out\\cases8.json (reader8.py is dated 03:55:54, before the first sitting computed them; it has not changed since).
  2. lane physics' reader A is typed again from physics\\REPORT.md as it stands now (its final form of 10:22:04).
  3. new cases from the final form of physics\\REPORT.md (P2: the noise of hot arms from the kinetic program with noise; P3: the strip
     of a row of 16 as a line), marked "new".  They are not among the first sitting's 196 cases.
Everything else (arch\\error_model.json, the two codes' result files) is read as cases8.py reads it, from the files as they stand now.
Every case is compared with the first sitting's case of the same id: same numbers, or what changed."""
import os, sys, json, math, time, hashlib
import g_engine as G

HERE = os.path.dirname(os.path.abspath(__file__)); M = os.path.join(HERE, "..")
EMP = os.path.join(M, "arch", "error_model.json")
EM = json.load(open(EMP, encoding="utf-8"))
OLD = json.load(open(os.path.join(HERE, "out", "cases8.json"), encoding="utf-8"))
old = {c["id"]: c for c in OLD["cases"]}
cases = []


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest() if os.path.exists(p) else None


def stamp(p):
    return dict(file=os.path.relpath(p, M), time=time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(os.path.getmtime(p))), sha256=sha(p)) if os.path.exists(p) else dict(file=os.path.relpath(p, M), missing=True)


def rate(version, sr):
    code, K, mode = G.VERSIONS[version]
    return math.erfc((1.0 if mode == "parity" else 0.5) / sr / math.sqrt(2)) if sr > 0 else 0.0


def reads(version, ps, sigma_cell, what, source, label, reader=0.0, **kw):
    code, K, mode = G.VERSIONS[version]
    sr = math.hypot(sigma_cell * math.sqrt(K), reader) / G.CODES[code]["unit"]
    cases.append(dict(id="%s %.2f ps %s" % (version, ps, what), kind="reads", version=version, friction_ps=ps, what=what, sigma_row=sr, rate_normal_estimate=rate(version, sr), source=source, label=label, **kw))


def reads_row(id_, version, ps, sr, what, source, label, **kw):
    cases.append(dict(id=id_, kind="reads", version=version, friction_ps=ps, what=what, sigma_row=sr, rate_normal_estimate=rate(version, sr), source=source, label=label, **kw))


def analogue(ps, sigma_cell, what, source, label, id_=None, **kw):
    cases.append(dict(id=id_ or "A8 %.2f ps %s" % (ps, what), kind="analogue", version="A8", friction_ps=ps, what=what, sigma_cell=sigma_cell,
                      nominal_dB=42.5 - 20 * math.log10(sigma_cell / EM["versions"]["A8"]["pass_sigma_cell_steps"]), source=source, label=label, **kw))


# 1 ------------------------------------------------------------------------------------- lane arch's error model (as cases8.py)
for ps in ("0.85", "0.40"):
    for v in ("D1", "D16", "D16-SG-plain", "D16-OO", "A2", "A8"):
        for c in EM["versions"][v]["cases"]:
            if abs(c["friction_ps"] - float(ps)) < 1e-9 and c.get("source") in ("cold_burst_on", "cold_row16_onoff", "cold_sizes", "hot"):
                nm = "cold arms, design program" if c["source"] != "hot" else "hot arms"
                src = "arch\\error_model.json, versions.%s.cases (%s)" % (v, EM["sources"]["sigma_cell"][c["source"]])
                lab = "in-model, one program" if nm != "hot arms" else "kinetic check of Part VII and arithmetic"
                if v == "A8":
                    analogue(float(ps), c["sigma_cell_steps"], nm, src, lab)
                else:
                    reads(v, float(ps), c["sigma_cell_steps"], nm, src, lab)
# 2 ------------------------------------------------------------------------------------- lane arch's reader of published parts: copied
for c in OLD["cases"]:
    if "published parts, one slot per read" in c["what"]:
        cases.append(dict(c, copied_from="out\\cases8.json of the first sitting (arch\\reader8.py not opened in this sitting)"))
# 2b ------------------------------------------------------------------------------------ lane physics' reader A, typed from its final report
# physics\REPORT.md (10:22:04), P3, table "K against read time", reader A: F for 1, 10 and 100 slots per read
FA = {0.85: {1: (7.8, 23.0, 47.6), 2: (5.1, 15.0, 32.5), 4: (3.0, 9.0, 21.1), 8: (1.6, 5.0, 12.9), 16: (0.9, 2.7, 7.4), 32: (0.4, 1.4, 4.1)},
      0.40: {1: (5.3, 16.1, 37.2), 2: (3.5, 10.5, 25.2), 4: (2.0, 6.3, 16.0), 8: (1.1, 3.5, 9.6), 16: (0.6, 1.8, 5.4), 32: (0.3, 0.9, 2.9)}}
ver = {1: "D1-SG", 2: "D2", 4: "D4", 8: "D8", 16: "D16", 32: "D32"}
for ps, byK in FA.items():
    for K, Fs in byK.items():
        for slots, F_ in zip((1, 10, 100), Fs):
            sr = 1.0 / F_
            if rate(ver[K], sr) < 1e-13:
                continue
            cases.append(dict(id="%s %.2f ps physics reader A, %d slot%s per read" % (ver[K], ps, slots, "" if slots == 1 else "s"), kind="reads", version=ver[K], friction_ps=ps,
                              what="lane physics' reader A, one tap, 0.5 fF, %d slots per read, hot arms, middle budget trimmed" % slots, sigma_row=sr, rate_normal_estimate=rate(ver[K], sr), F=F_,
                              source="physics\\REPORT.md (10:22:04), P3, table 'K against read time', reader A (typed)", label="field calculation and arithmetic on published devices (lane physics)"))
# 3 ------------------------------------------------------------------------------------- unequal arms and the whole budget (as cases8.py)
for ps in ("0.85", "0.40"):
    sl = EM["unequal_arms"]["slope_steps_per_percent"][ps]; hot = {"0.85": 0.5 / 24, "0.40": 0.5 / 16}[ps]
    for eps in (0.5, 1.0, 2.0):
        for v in ("D16", "D16-SG-plain", "A2", "A8"):
            cases.append(dict(id="%s %s ps arms %.1f %% unequal, no trim" % (v, ps, eps), kind="fixed", version=v, friction_ps=float(ps), what="arms %.1f %% unequal (rms), no trim, noise of hot arms" % eps, slopes=sl, eps_rms_percent=eps, sigma_cell=hot, source="arch\\error_model.json, unequal_arms (slopes of lane design)", label="in-model, one program"))
    for r in EM["whole_budget"]["rows"]:
        if abs(r["friction_ps"] - float(ps)) < 1e-9 and r["tolerances"] in ("middle", "loose"):
            for v in ("D16", "D16-SG-plain", "A2", "A8"):
                cases.append(dict(id="%s %s ps budget %s, %s" % (v, ps, r["tolerances"], r["trim"]), kind="fixed", version=v, friction_ps=float(ps), what="whole budget of lane design, %s tolerances, %s, noise of hot arms" % (r["tolerances"], r["trim"]), cell_rms_steps=r["fixed_error_per_cell_rms_steps"], sigma_cell=hot, source="arch\\error_model.json, whole_budget", label="in-model, one program"))
# 4 ------------------------------------------------------------------------------------- the two codes, as their result files stand now (as cases8.py)
state = {}
for code in ("first", "second"):
    p = os.path.join(M, code, "result8_%s.json" % code)
    if not os.path.exists(p):
        state[code] = "no result file"; continue
    d = json.load(open(p, encoding="utf-8")); lab = "in-model, code %s" % code
    state[code] = dict(time=d.get("time"), file=stamp(p), sets=[(s["name"], s.get("size")) for s in d.get("sets", [])])
    for s in d.get("sets", []):
        ps = s["friction_ps"]; nm = s["name"]
        for k in s.get("per_K", []):
            src = "%s\\result8_%s.json (%s), sets.%s, K = %d, size %s" % (code, code, d.get("time"), nm, k["K"], s.get("size"))
            v = None
            if nm.startswith("R-SG") or nm.startswith("S-SG"):
                v = {8: ["D8"], 16: ["D16", "D16-SG-plain"], 32: ["D32"]}.get(k["K"])
            elif nm.startswith("R-OO"):
                v = {1: ["D1"], 16: ["D16-OO"]}.get(k["K"])
            elif nm.startswith("B2-SG"):
                v = {16: ["A2"], 8: ["A2-K8"], 4: ["A2-K4"]}.get(k["K"])
            elif nm.startswith("B2-OO"):
                v = {4: ["A2-OO-K4"]}.get(k["K"])
            elif nm.startswith("A8") and k.get("rms_e_with_noise"):
                analogue(ps, k["rms_e_with_noise"] / math.sqrt(k["K"]), "code %s, set %s, K = %d" % (code, nm, k["K"]), src, lab)
            for q in v or []:
                if not k.get("spread"):
                    continue
                c, K, mode = G.VERSIONS[q]
                cnt = [(t["noise_scale"], t["reads"], t["wrong_parity"] if mode == "parity" else t["wrong_plain"]) for t in k.get("tests", [])]
                cases.append(dict(id="%s %.2f ps code %s, set %s" % (q, ps, code, nm), kind="reads", version=q, friction_ps=ps, what="arms' own noise at 353 K, code %s, set %s" % (code, nm), sigma_row=k["spread"], rate_normal_estimate=rate(q, k["spread"]), counted=[dict(noise_scale=a, reads=b, wrong=c_) for a, b, c_ in cnt], source=src, label=lab))
    u = d.get("U") or {}
    if u.get("cells"):
        state[code + "_U"] = "table of %d cells" % len(u["cells"])
        for ps in (0.85, 0.4):
            rows = [c for c in u["cells"] if abs(c["friction_ps"] - ps) < 1e-9 and c["g"] == 1]
            tab = {}
            for c in rows:
                key = "%s|%g|%g" % (c["trit"], c["eps_P"], c["eps_N"]); nom = {"+1": 1.0, "-1": -1.0}.get(c["trit"], 0.0); tab[key] = c["v"] - nom
            spr = [s for s in d["sets"] if s["name"] == "R-SG-%d" % round(ps * 100)]
            sc = ([k["spread"] for k in spr[0]["per_K"] if k["K"] == 16][0] / 4) if spr else {0.85: 0.0145, 0.4: 0.0204}[ps]
            for v in ("D16", "D16-SG-plain", "A2", "A8"):
                cases.append(dict(id="%s %.2f ps code %s, set U" % (v, ps, code), kind="fixed", version=v, friction_ps=ps, what="arms with length errors of 1.0 % (rms) as in set U, no trim, noise of cold arms, code " + code, table=tab, sigma_cell=sc, source="%s\\result8_%s.json (%s), U.cells" % (code, code, d.get("time")), label=lab))
# 5 ------------------------------------------------------------------------------------- NEW: the final form of physics\REPORT.md
PH = "physics\\REPORT.md (10:22:04)"
LK = "kinetic check (in-model, one program: lane physics' kinetic program with noise)"
hotK = {0.85: 0.0278, 0.40: 0.0413}           # P2, table 'noise in the kinetic program, hot arms': spread of a cell, read of one period, steps
rowF = {0.85: (9.0, 13.0), 0.40: (6.0, 9.1)}  # P2: F of a row of 16, sign input with parity, one / three periods
budF = {0.85: (7.7, 9.8), 0.40: (5.5, 7.5)}   # P2: the same with lane design's middle budget of fixed errors (trimmed)
a2F = {0.85: (3.5, 5.1), 0.40: (2.3, 3.5)}    # 'Against the plan's expectations': two bits per slot, hot arms, F in thirds, one / three periods
for ps in (0.85, 0.40):
    for per, Fv in zip(("one period", "three periods"), rowF[ps]):
        for v in ("D16", "D16-SG-plain"):
            reads_row("%s %.2f ps hot arms, kinetic noise, read of %s" % (v, ps, per), v, ps, 1.0 / Fv, "hot arms with the noise of the kinetic program, read of %s (F of a row of 16 with parity %.1f)" % (per, Fv),
                      PH + ", P2, table 'noise in the kinetic program, hot arms'", LK, new=True, F=Fv)
    for per, Fv in zip(("one period", "three periods"), budF[ps]):
        reads_row("D16 %.2f ps hot arms, kinetic noise and the middle budget, read of %s" % (ps, per), "D16", ps, 1.0 / Fv, "hot arms (kinetic noise) and lane design's middle budget of fixed errors, trimmed, taken as normal (F %.1f)" % Fv,
                  PH + ", P2, list under the noise table", LK + " and lane design's budget", new=True, F=Fv)
    for per, Fv in zip(("one period", "three periods"), a2F[ps]):
        reads_row("A2 %.2f ps hot arms, kinetic noise, read of %s" % (ps, per), "A2", ps, 1.0 / Fv, "two bits per slot, hot arms with the noise of the kinetic program, read of %s (F %.1f in thirds)" % (per, Fv),
                  PH + ", 'Against the plan's expectations', two bits per slot in hot arms", LK, new=True, F=Fv)
    reads_row("D1 %.2f ps hot arms, kinetic noise" % ps, "D1", ps, hotK[ps], "single cells, bursts on or off, hot arms with the noise of the kinetic program (F %.1f)" % (0.5 / hotK[ps]),
              PH + ", P2, noise table (spread of a cell, one period)", LK, new=True)
    analogue(ps, hotK[ps], "hot arms, kinetic noise (inferred: the full clock's spread for every size)", PH + ", P2, noise table (spread of a cell, one period); the hot arm's table of clock sizes differs (inferred)", LK + "; inferred for A8",
             id_="A8 %.2f ps hot arms, kinetic noise" % ps, new=True)
# P3, 'The strip as a line': error of a count without noise, steps rms, for K = 16 and K = 8; taken as a normal error of every read (inferred:
# the line's real error is a fixed weight of every place along the strip, the same in every read; the weights of the places are not in the report)
LINE = [("46 x 20 nm strip", 3.61, 2.44, 0.46), ("head 200 x 100 nm", 0.39, 0.33, 0.07), ("head 300 x 150 nm", 0.49, 0.47, 0.08), ("head 300 x 150 nm, return path 1 um away", 1.10, 1.05, 0.16)]
for nm, e16, e16p, e8 in LINE:
    for v, e, how in (("D16", e16, "one tap in the middle"), ("D16", e16p, "one tap, phase of every clock line set"), ("D8", e8, "one tap in the middle")):
        reads_row("%s strip as a line, %s, %s" % (v, nm, how), v, 0.85, e, "the row's strip as a line (%s, %s): error of a count %.2f steps rms without noise, taken as normal and independent from read to read (inferred)" % (nm, how, e),
                  PH + ", P3, table 'The strip as a line'", "field calculation (lane physics); its use as a normal error is inferred", new=True, line=True)

# 6 ------------------------------------------------------------------------------------- NEW (17:20): kinetic noise of hot arms in place of
# Part VII's F = 24 / 16, for every case that used it (task G1c). Reads cases of arch's error model ("hot arms"): D1, D16, D16-SG-plain and A2
# are above (P2 numbers); D16-OO is added here. Fixed cases: the same pattern of cell errors with sigma_cell 0.0278 / 0.0413. Lane arch's
# published reader (reader8.py, not opened): its stored total spread is split into the hot arms' part (K sigma_hot^2) and the rest, and the
# rest is joined with the kinetic noise (inferred: independent normal parts).
HOT_OLD = {0.85: 0.5 / 24, 0.40: 0.5 / 16}
for ps in (0.85, 0.40):
    reads_row("D16-OO %.2f ps hot arms, kinetic noise" % ps, "D16-OO", ps, hotK[ps] * 4, "rows of 16, bursts on or off, plain decoding, hot arms with the noise of the kinetic program (cell F %.1f)" % (0.5 / hotK[ps]),
              PH + ", P2, noise table (spread of a cell, one period), times the root of 16", LK, new=True, kinetic_of="D16-OO %.2f ps hot arms" % ps)
kin = []
for c in cases:
    if c.get("new"):
        continue
    ps = c.get("friction_ps")
    if c["kind"] == "fixed" and "hot arms" in c["what"]:
        k = dict(c, id=c["id"] + ", kinetic hot noise", what=c["what"].replace("noise of hot arms", "noise of hot arms from the kinetic program (physics P2)"), sigma_cell=hotK[ps],
                 source=c["source"] + "; noise: " + PH + ", P2 (spread of a cell 0.0278 / 0.0413 steps)", new=True, kinetic_of=c["id"])
        kin.append(k)
    elif "published parts" in c["what"] and "reader8" in c["source"]:
        code, K, mode = G.VERSIONS[c["version"]] if c["kind"] == "reads" else (None, 1, None)
        unit = G.CODES[code]["unit"] if code else 1.0
        if c["kind"] == "reads":
            rest2 = c["sigma_row"] ** 2 - K * (HOT_OLD[ps] / unit) ** 2
            sr = math.sqrt(max(rest2, 0.0) + K * (hotK[ps] / unit) ** 2)
            k = dict(c, id=c["id"] + ", kinetic hot noise", sigma_row=sr, rate_normal_estimate=rate(c["version"], sr), new=True, kinetic_of=c["id"],
                     source=c["source"] + "; split into hot arms (K (0.5/F)^2, F = 24 / 16) and the rest, rest joined with " + PH + ", P2 (inferred)")
        else:
            rest2 = c["sigma_cell"] ** 2 - HOT_OLD[ps] ** 2
            s = math.sqrt(max(rest2, 0.0) + hotK[ps] ** 2)
            k = dict(c, id=c["id"] + ", kinetic hot noise", sigma_cell=s, nominal_dB=42.5 - 20 * math.log10(s / EM["versions"]["A8"]["pass_sigma_cell_steps"]), new=True, kinetic_of=c["id"],
                     source=c["source"] + "; split into hot arms and the rest, rest joined with " + PH + ", P2 (inferred)")
        k.pop("copied_from", None)
        kin.append(k)
cases += kin
for c in cases:                     # the kinetic cases of section 5 that replace an old hot-arms case
    if c.get("new") and "kinetic_of" not in c and "kinetic noise" in c["id"] and "budget" not in c["id"]:
        v = c["version"]; ps = c["friction_ps"]
        if v in ("D16", "D16-SG-plain", "A2") and "one period" in c["id"]:
            c["kinetic_of"] = "%s %.2f ps hot arms" % (v, ps)
        elif v in ("D1", "A8"):
            c["kinetic_of"] = "%s %.2f ps hot arms" % (v, ps)

# ------------------------------------------------------------------------------------- compare with the list of 10:33 (card\g_cases.json)
L1033 = {c["id"]: c for c in json.load(open(os.path.join(HERE, "card", "g_cases.json"), encoding="utf-8"))["cases"]}
NUM0 = ("sigma_row", "rate_normal_estimate", "sigma_cell", "nominal_dB", "eps_rms_percent", "cell_rms_steps", "F")
for c in cases:
    o = L1033.get(c["id"])
    if o is None:
        c["against_1033"] = "not in the list of 10:33"
        continue
    ch = [k for k in NUM0 if (k in c) != (k in o) or (k in c and abs(float(c[k]) - float(o[k])) > 1e-12 * max(1.0, abs(float(o[k]))))]
    if "table" in c and c["table"] != o.get("table"):
        ch.append("table")
    if c.get("counted") != o.get("counted"):
        ch.append("counted")
    c["against_1033"] = "same numbers" if not ch else "changed: " + ", ".join(ch)

# ------------------------------------------------------------------------------------- compare with the first sitting's list
NUM = ("sigma_row", "rate_normal_estimate", "sigma_cell", "nominal_dB", "eps_rms_percent", "cell_rms_steps", "F")
for c in cases:
    o = old.get(c["id"])
    if c.get("new"):
        c["origin"] = "new: not in the first sitting's list"
        continue
    if o is None:
        c["origin"] = "new id (not in the first sitting's list)"
        continue
    ch = []
    for k in NUM:
        if (k in c) != (k in o) or (k in c and abs(float(c[k]) - float(o[k])) > 1e-12 * max(1.0, abs(float(o[k])))):
            ch.append("%s %s -> %s" % (k, o.get(k), c.get(k)))
    if "table" in c and c["table"] != o.get("table"):
        ch.append("table of U changed")
    if c.get("counted") != o.get("counted"):
        ch.append("counted reads changed: %s -> %s" % (o.get("counted"), c.get("counted")))
    newer = c.get("source") != o.get("source")
    if not ch:
        c["origin"] = "first sitting's list, same numbers" + (" (source file or form newer: %s)" % c.get("source") if newer else "")
    else:
        c["origin"] = "first sitting's list, changed: " + "; ".join(ch)
missing = [i for i in old if i not in {c["id"] for c in cases}]
files = [stamp(EMP), stamp(os.path.join(M, "first", "result8_first.json")), stamp(os.path.join(M, "second", "result8_second.json")), stamp(os.path.join(M, "physics", "REPORT.md")),
         stamp(os.path.join(M, "design", "design_choice8.json")), stamp(os.path.join(HERE, "out", "cases8.json"))]
json.dump(dict(what=__doc__, time=time.strftime("%Y-%m-%d %H:%M:%S"), files_as_read=files, state_of_the_codes=state, first_sitting_list=dict(time=OLD["time"], cases=len(OLD["cases"])),
               ids_of_the_first_list_not_made_again=missing, cases=cases), open(os.path.join(HERE, "card", "g_cases2.json"), "w", encoding="utf-8"), indent=1, allow_nan=False)
print("against the list of 10:33:", {s: sum(1 for c in cases if c["against_1033"].split(":")[0] == s) for s in ("same numbers", "changed", "not in the list of 10")})
for c in cases:
    if c["against_1033"].startswith("changed"):
        print("CHANGED SINCE 10:33", c["id"], "|", c["against_1033"])
n_same = sum(1 for c in cases if c["origin"].startswith("first sitting's list, same numbers")); n_ch = sum(1 for c in cases if c["origin"].startswith("first sitting's list, changed")); n_new = sum(1 for c in cases if c["origin"].startswith("new"))
print(len(cases), "cases:", n_same, "same as the first sitting,", n_ch, "changed,", n_new, "new;", len(missing), "ids of the first list not made again", missing)
for c in cases:
    if c["origin"].startswith("first sitting's list, changed"):
        print("CHANGED", c["id"], "|", c["origin"][:300])
for c in cases:
    if c["origin"].startswith("new"):
        print("NEW", c["id"], ("| rate %.2e" % c["rate_normal_estimate"]) if c["kind"] == "reads" else ("| %.1f dB" % c["nominal_dB"]) if c["kind"] == "analogue" else "| fixed, sigma_cell %.4f" % c["sigma_cell"])
print(json.dumps(state)[:1500])
