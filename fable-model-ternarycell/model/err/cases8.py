# -*- coding: utf-8 -*-
"""cases8.py: the list of cases that are put on the sweeps (D1 of PLAN8.md, Section 7), each with its source.
usage: cases8.py      -> out\\cases8.json     (reads what exists now: arch\\error_model.json, design\\design_choice8.json or
predictions8.json through lane arch, first\\result8_first.json, second\\result8_second.json - these two files and nothing else there)

A case is one of
  reads     version, sigma_row: noise of one read of a row in units of the count (steps; thirds of a step for two bits per slot),
            normal, rounded by the version's decoding; rate = share of wrong reads that this gives (normal estimate)
  analogue  sigma_cell in steps (A8, not rounded)
  fixed     version, slopes or a table of cell errors, sigma_cell: unequal arms, one pattern per draw"""
import os, sys, json, math, time, importlib.util
import unitnet8 as U

HERE = os.path.dirname(os.path.abspath(__file__)); M = os.path.join(HERE, "..")
EM = json.load(open(os.path.join(M, "arch", "error_model.json"), encoding="utf-8"))
spec = importlib.util.spec_from_file_location("arch_reader8", os.path.join(M, "arch", "reader8.py")); RD = importlib.util.module_from_spec(spec); spec.loader.exec_module(RD)
cases = []


def rate(version, sr):
    code, K, mode = U.VERSIONS[version]
    return math.erfc((1.0 if mode == "parity" else 0.5) / sr / math.sqrt(2)) if sr > 0 else 0.0


def reads(version, ps, sigma_cell, what, source, label, reader=0.0):
    """sigma_cell: noise of one cell in steps; reader: noise of the reader for one read in steps"""
    code, K, mode = U.VERSIONS[version]
    sr = math.hypot(sigma_cell * math.sqrt(K), reader) / U.CODES[code]["unit"]
    cases.append(dict(id="%s %.2f ps %s" % (version, ps, what), kind="reads", version=version, friction_ps=ps, what=what, sigma_row=sr, rate_normal_estimate=rate(version, sr), source=source, label=label))


def analogue(ps, sigma_cell, what, source, label):
    cases.append(dict(id="A8 %.2f ps %s" % (ps, what), kind="analogue", version="A8", friction_ps=ps, what=what, sigma_cell=sigma_cell, nominal_dB=42.5 - 20 * math.log10(sigma_cell / EM["versions"]["A8"]["pass_sigma_cell_steps"]), source=source, label=label))


# 1 ------------------------------------------------------------------------------------- lane arch's error model
sig = {}
for ps in ("0.85", "0.40"):
    for v in ("D1", "D16", "D16-SG-plain", "D16-OO", "A2", "A8"):
        for c in EM["versions"][v]["cases"]:
            if abs(c["friction_ps"] - float(ps)) < 1e-9 and c.get("source") in ("cold_burst_on", "cold_row16_onoff", "cold_sizes", "hot"):
                nm = "cold arms, design program" if c["source"] != "hot" else "hot arms"
                src = "arch\\error_model.json, versions.%s.cases (%s)" % (v, EM["sources"]["sigma_cell"][c["source"]])
                if v == "A8":
                    analogue(float(ps), c["sigma_cell_steps"], nm, src, "in-model, one program" if nm != "hot arms" else "kinetic check of Part VII and arithmetic")
                else:
                    reads(v, float(ps), c["sigma_cell_steps"], nm, src, "in-model, one program" if nm != "hot arms" else "kinetic check of Part VII and arithmetic")
# 2 ------------------------------------------------------------------------------------- a reader of published parts, one slot per read
for ps in ("0.85", "0.40"):
    for v in ("D1", "D2", "D4", "D8", "D16"):
        code, K, mode = U.VERSIONS[v]
        a, b = RD.noise(K, 0.5, ps)
        reads(v, float(ps), b / math.sqrt(K), "published parts, one slot per read, 0.5 fF", "arch\\reader8.py (Part VII's mixer and assumed amplifier) with hot arms", "design arithmetic on published devices", reader=a)
    a, b = RD.noise(16, 0.5, ps)
    analogue(float(ps), math.hypot(a, b) / 4, "published parts, one slot per read, 0.5 fF", "arch\\reader8.py with hot arms", "design arithmetic on published devices")
# 2b ------------------------------------------------------------------------------------ lane physics' reader A (typed from its report)
PHYS = os.path.join(M, "physics", "REPORT.md")
if os.path.exists(PHYS):
    # physics\REPORT.md, P3, table "K against read time", reader A (Part VII's Schottky mixer at 0.85 THz and an amplifier with a noise
    # figure of 10 dB, one tap, 0.5 fF), F with hot arms, the reader's noise and lane design's middle budget (trimmed); F as for parity
    FA = {0.85: {1: (7.8, 23.1, 47.7), 2: (5.1, 15.1, 32.6), 4: (3.0, 9.0, 21.1), 8: (1.6, 5.0, 12.9), 16: (0.9, 2.7, 7.4), 32: (0.4, 1.4, 4.1)},
          0.40: {1: (5.3, 16.1, 37.3), 2: (3.5, 10.5, 25.3), 4: (2.0, 6.3, 16.1), 8: (1.1, 3.5, 9.6), 16: (0.6, 1.8, 5.4), 32: (0.3, 0.9, 2.9)}}
    ver = {1: "D1-SG", 2: "D2", 4: "D4", 8: "D8", 16: "D16", 32: "D32"}
    for ps, byK in FA.items():
        for K, Fs in byK.items():
            for slots, F_ in zip((1, 10, 100), Fs):
                sr = 1.0 / F_
                if rate(ver[K], sr) < 1e-13:
                    continue
                cases.append(dict(id="%s %.2f ps physics reader A, %d slot%s per read" % (ver[K], ps, slots, "" if slots == 1 else "s"), kind="reads", version=ver[K], friction_ps=ps, what="lane physics' reader A, one tap, 0.5 fF, %d slots per read, hot arms, middle budget trimmed" % slots,
                                  sigma_row=sr, rate_normal_estimate=rate(ver[K], sr), F=F_, source="physics\\REPORT.md, P3, table 'K against read time', reader A (typed)", label="field calculation and arithmetic on published devices (lane physics)"))
# 3 ------------------------------------------------------------------------------------- unequal arms and the whole budget
for ps in ("0.85", "0.40"):
    sl = EM["unequal_arms"]["slope_steps_per_percent"][ps]; hot = {"0.85": 0.5 / 24, "0.40": 0.5 / 16}[ps]
    for eps in (0.5, 1.0, 2.0):
        for v in ("D16", "D16-SG-plain", "A2", "A8"):
            cases.append(dict(id="%s %s ps arms %.1f %% unequal, no trim" % (v, ps, eps), kind="fixed", version=v, friction_ps=float(ps), what="arms %.1f %% unequal (rms), no trim, noise of hot arms" % eps, slopes=sl, eps_rms_percent=eps, sigma_cell=hot, source="arch\\error_model.json, unequal_arms (slopes of lane design)", label="in-model, one program"))
    for r in EM["whole_budget"]["rows"]:
        if abs(r["friction_ps"] - float(ps)) < 1e-9 and r["tolerances"] in ("middle", "loose"):
            for v in ("D16", "D16-SG-plain", "A2", "A8"):
                cases.append(dict(id="%s %s ps budget %s, %s" % (v, ps, r["tolerances"], r["trim"]), kind="fixed", version=v, friction_ps=float(ps), what="whole budget of lane design, %s tolerances, %s, noise of hot arms" % (r["tolerances"], r["trim"]), cell_rms_steps=r["fixed_error_per_cell_rms_steps"], sigma_cell=hot, source="arch\\error_model.json, whole_budget", label="in-model, one program"))
# 4 ------------------------------------------------------------------------------------- the two codes, if their counted sets exist
state = {}
for code in ("first", "second"):
    p = os.path.join(M, code, "result8_%s.json" % code)
    if not os.path.exists(p):
        state[code] = "no result file"; continue
    d = json.load(open(p, encoding="utf-8")); lab = "in-model, code %s" % code
    state[code] = dict(time=d.get("time"), sets=[(s["name"], s.get("size")) for s in d.get("sets", [])])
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
                c, K, mode = U.VERSIONS[q]
                # spread is in the set's own unit (steps; thirds of a step for B2)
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
json.dump(dict(what=__doc__, time=time.strftime("%Y-%m-%d %H:%M:%S"), state_of_the_codes=state, cases=cases), open(os.path.join(HERE, "out", "cases8.json"), "w", encoding="utf-8"), indent=1)
for c in cases:
    print("%-58s %-9s %s" % (c["id"], c["kind"], "sigma %.4f  rate %.2e" % (c["sigma_row"], c["rate_normal_estimate"]) if c["kind"] == "reads" else ("sigma_cell %.4f, %.1f dB" % (c["sigma_cell"], c["nominal_dB"]) if c["kind"] == "analogue" else c["what"])))
print(len(cases), "cases;", state)
