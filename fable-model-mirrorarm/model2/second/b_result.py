# -*- coding: utf-8 -*-
"""Stage B: puts the results together.  Reads b_B1.json, b_held.json, b_raw\\b2_*.npz, b_raw\\b3_*.npz.

Writes  stageB_second.json      result_schema2.md, part 3 (further keys are explained in the file itself, key "about")
        b_phasors.json          for every row of B2 and B3 the phasor of the 1-THz wave per carrier period, and the factors between the periods
        b_logs\\b_tables.md      the tables of B2 and B3
usage: b_result.py"""
import glob, hashlib, json, math, os, re, time

import numpy as np

import b_closed as Q
import b_pump as P

HERE = os.path.dirname(os.path.abspath(__file__)); RAWB = os.path.join(HERE, "b_raw"); load = lambda f: json.load(open(os.path.join(HERE, f), encoding="utf-8")); sha = lambda f: hashlib.sha256(open(f, "rb").read()).hexdigest()
num = lambda x: None if x is None or not math.isfinite(float(x)) else float(x)
REST = 2e-3                                                                     # a pumped state that changes by more than this from one pump period to the next is marked
FIRST_PASS = ("main_M", "main_G", "control_M", "control_G")                      # b_pump.py explains why these are not used
END = {("density", 0.0): "ideal", ("density", 0.01): "ideal, change spread over 0.01", ("control", 0.0): "control"}
PLAN = P.P_PLAN
EXTRA = {("M", "85", 0.0): "direct runs (150 ps, from rest): the wave falls at 0.14, grows at 0.145; settled wave 0.16 at 0.15 and 0.23 at 0.16 (speeds 0.30, 0.35)",
         ("M", "85", 20.0): "direct runs: a lasting 1-THz wave only from p = 0.285 on (0.010 at 0.285, 0.026 at 0.29, 0.093 at 0.30, 0.134 at 0.31, 0.157 at 0.32; speeds 0.31, 0.33, 0.37, 0.40, 0.45); between 0.27 and there what grows is a narrow disturbance near the source end",
         ("M", "40", 0.0): "direct runs: falls at 0.26, grows at 0.27 on 240 and on 480 cells; settled wave 0.07 to 0.08 at 0.27, 0.13 at 0.28, 0.20 at 0.30 (speeds 0.32 to 0.34, 0.37, 0.41)",
         ("G", "85", 0.0): "direct runs: falls at 0.275, grows at 0.28 (480 cells: between 0.26 and 0.27), and every row above is lost: no settled oscillation above the onset",
         ("G", "85", 20.0): "direct runs, pump on within 1.5 ps: falls up to 0.38, lost from 0.39 on",
         ("G", "40", 0.0): "direct runs: falls at 0.39, grows at 0.40 and is lost, as every row above"}      # from b_raw\b2_free_*.free.npz and b2shape_*.npz


def b2():
    """{(end, width, edge, cells, a0): {(law, tau, R): {p: row}}} and the phasors"""
    T, ph = {}, []
    for f in sorted(glob.glob(os.path.join(RAWB, "b2_*.npz"))):
        n = os.path.basename(f)[3:-4]
        if n.endswith(".free"):
            d = dict(np.load(f)); ph += [dict(part="B2, direct run without factors", batch=n, law=str(d["law"]), source_end=str(d["end"]), width_of_the_change=float(d["wid"]), k_edge_nm=float(d["k_edge"]), cells=int(d["cells"]), friction_ps=float("0." + str(d["tau"][i])), R_ohm_um=float(d["R"][i]), p=float(d["p"][i]), start_wave=float(d["seed"]), lost_at=num(d["lost_at"][i]), starts=[dict(begun_as="density wave, from rest", phasor=[[num("%.8g" % z.real), num("%.8g" % z.imag)] for z in d["Z"][:, i]])]) for i in range(len(d["p"]))]; continue
        d = P.load(n); r = P.rates(d); slow = bool(d.get("slow", False))
        for i, x in enumerate(r):
            lost = bool(d["lost"][i]); u, x0, tau = num(d["umax"][i]) if not lost else None, num(d["x0speed"][i]) if not lost else None, str(d["tau"][i])
            row = dict(p=float(d["p"][i]), rate_per_ps=None if x is None else num(x["map"]), umax=u, lost=lost, over_0429=None if u is None else u > P.CEIL, umax_at_x0=x0, x0_over_0429=None if x0 is None else x0 > P.CEIL, turn_per_period_deg=None if x is None else num(x["angle"]), slope_first_start=None if x is None else num(x["rate"]), slope_second_start=None if x is None else num(x["rate2"]), scatter_ln_size=None if x is None else num(max(x["scatter"], x["scatter2"])),
                       speed_while_the_pump_comes_on=num(d["umax_on"][i]), density_min=num(d["low"][i]) if not lost else None, rest_of_the_pumped_state=num(d["rest"][i]) if not lost else None, lost_at=num(d["lost_at"][i]) if lost else None, wave_size=float(d["a0"][i]), pump_comes_on_over_ps=20.0 if slow else 1.5, batch=n)
            if n not in FIRST_PASS:
                S = T.setdefault((str(d["end"]), float(d["wid"]), float(d["k_edge"]), int(d["cells"]), float(d["a0"][i])), {}).setdefault((str(d["law"]), tau, float(d["R"][i])), {}); old = S.get(row["p"])
                if old is None or (old["lost"] and not lost) or (old["rate_per_ps"] is None and row["rate_per_ps"] is not None) or (not lost and not old["lost"] and row["rate_per_ps"] is not None and row["rest_of_the_pumped_state"] < 0.1 * old["rest_of_the_pumped_state"] and old["rest_of_the_pumped_state"] > REST):
                    S[row["p"]] = row
            ph.append(dict(part="B2", batch=n, used=n not in FIRST_PASS, law=str(d["law"]), source_end=str(d["end"]), width_of_the_change=float(d["wid"]), k_edge_nm=float(d["k_edge"]), cells=int(d["cells"]), friction_ps=0.85 if tau == "85" else 0.40, R_ohm_um=float(d["R"][i]), p=float(d["p"][i]), target_size=float(d["a0"][i]), first_counted_period=P.FROM + 1, lost=lost, starts=[] if x is None else [dict(begun_as=("density wave", "velocity wave")[j], phasor=[[float("%.8g" % z.real), float("%.8g" % z.imag)] for z in d["Z"][:, i, j]], factor_after=[float("%.10g" % q) for q in d["F"][:, i, j]]) for j in (0, 1)]))
    return T, ph


def onset(rows):
    """first change of the rate from below zero to zero or above, by a straight line between neighbouring pumps: (p, speed there, lowest density there, the two pumps)"""
    ok = [r for r in rows if r["rate_per_ps"] is not None and not r["lost"]]
    for a, b in zip(ok, ok[1:]):
        if a["rate_per_ps"] < 0 <= b["rate_per_ps"]:
            w = -a["rate_per_ps"] / (b["rate_per_ps"] - a["rate_per_ps"]); g = lambda k: a[k] + w * (b[k] - a[k]); return g("p"), g("umax"), g("density_min"), (a["p"], b["p"])
    return None, None, None, None


def blocks_of(T, end, wid=0.0, k_edge=10.0, cells=240, a0=0.005):
    """one entry per law, friction time and R"""
    out = []
    for (law, tau, R), rows in sorted(T.get((end, wid, float(k_edge), cells, a0), {}).items(), key=lambda x: (x[0][0] != "M", x[0][1] != "85", x[0][2])):
        r = [rows[p] for p in sorted(rows)]; o, u, l, q = onset(r); lost = [x["p"] for x in r if x["lost"]]; live = [x for x in r if not x["lost"]]; over = [x["p"] for x in live if x["over_0429"]]; ov0 = [x["p"] for x in live if x["x0_over_0429"]]; N = []
        if o is None:
            v = [x for x in live if x["rate_per_ps"] is not None]; N.append("no rate could be read" if not v else "none: the wave decays at every pump up to %g" % max(x["p"] for x in v) if all(x["rate_per_ps"] < 0 for x in v) else "the rate does not go from below to above zero within the pumps run (%s)" % ", ".join("%g: %+.3f" % (x["p"], x["rate_per_ps"]) for x in v))
        elif u > P.CEIL:
            N.append("rate zero at %.4f, but the speed there is over 0.429: none below the ceiling" % o)
        else:
            N.append("rate changes sign between %g and %g" % q)
        N += ["speed over 0.429 from %g on" % min(over)] if over else []; N += ["at x = 0 over 0.429 from %g on" % min(ov0)] if ov0 else []; N += ["no pumped state (row lost) from %g on" % min(lost)] if lost else []; N += [EXTRA[(law, tau, R)]] if end == "density" and cells == 240 and (law, tau, R) in EXTRA else []
        out.append(dict(law=law, friction_ps=0.85 if tau == "85" else 0.40, R_ohm_um=R, rows=r, onset_p=num(o), umax_at_onset=num(u), note="; ".join(N), density_min_at_onset=num(l), largest_p_with_a_pumped_state=max([x["p"] for x in live], default=None), source_end=END[(end, wid)], k_edge_nm=k_edge, cells=cells, wave_size=a0))
    return out


def b3():
    out, ph = [], []
    for f in sorted(glob.glob(os.path.join(RAWB, "b3_*.npz"))):
        n = os.path.basename(f)[3:-4]
        if n.startswith("law_G_loaded"):
            continue
        d = dict(np.load(f)); d = {k: (v.item() if v.ndim == 0 else v) for k, v in d.items()}; r = Q.rates(d); s = Q.slots(d); two = "_x" in n; g = lambda x: dict(scale=x["scale"], gain_largest=num(x["largest"]), gain_smallest=num(x["smallest"]), umax=num(x["umax"]), response=x["response"], input=x["input"], density_min=num(x["density_min"]), lost=x["lost"])
        out.append(dict(cell={"law_G_closed": "law_G_cell"}.get(d["cell"], d["cell"]), law=d["law"], cells=int(d["cells"]), twice_the_cells=two, rates=[dict(scale=x["scale"], rate_per_ps=num(x["map"][0]), umax=num(x["umax"]), turn_per_period_deg=num(x["map"][1]), slope_first_start=num(x["rate"]), slope_second_start=num(x["rate2"]), scatter_ln_size=num(max(x["scatter"], x["scatter2"])), speed_while_the_pump_comes_on=num(x["umax_on"]), density_min=num(x["density_min"]), lost=x["lost"]) for x in r],
                        one_slot=[g(x) for x in s if x["input"] == 0.01], one_slot_input_0002=[g(x) for x in s if x["input"] == 0.002]))
        ph += [dict(part="B3", cell=d["cell"], law=d["law"], cells=int(d["cells"]), scale=float(s_), target_size=Q.A0, first_counted_period=Q.FROM + 1, starts=[dict(begun_as=("density wave", "velocity wave")[j], phasor=[[float("%.8g" % z.real), float("%.8g" % z.imag)] for z in d["Z"][:, i, j]], factor_after=[float("%.10g" % q) for q in d["F"][:, i, j]]) for j in (0, 1)]) for i, s_ in enumerate(d["rate_scales"])]
    order = {"run_B": 0, "cell_W": 1, "law_G_cell": 2}; return sorted(out, key=lambda c: (c["twice_the_cells"], order[c["cell"]], c["law"] != "M")), ph


def slope(A, a, b):
    """slope of ln(size) over the periods a + 1 to b, None where a number is missing"""
    x = A[a:b]; return num(np.polyfit(np.arange(a, b), np.log(x), 1)[0]) if len(x) == b - a and np.isfinite(x).all() and (x > 0).all() else None


def direct():
    """the direct runs of b_pump.py (from rest, no factors, 150 periods)"""
    out = []
    for f in sorted(glob.glob(os.path.join(RAWB, "b2_*.free.npz"))):
        d = dict(np.load(f)); A = np.abs(d["Z"])
        for i in range(len(d["p"])):
            ok = not np.isfinite(d["lost_at"][i]); out.append(dict(batch=os.path.basename(f)[3:-9], law=str(d["law"]), source_end=str(d["end"]), k_edge_nm=float(d["k_edge"]), cells=int(d["cells"]), friction_ps=float("0." + str(d["tau"][i])), R_ohm_um=float(d["R"][i]), p=float(d["p"][i]), start_wave=float(d["seed"]), size_after_periods={str(n): num(A[n - 1, i]) for n in (6, 11, 21, 41, 61, 101, 150)}, slope_periods_11_to_20=slope(A[:, i], 10, 20), slope_periods_21_to_60=slope(A[:, i], 20, 60), slope_periods_61_to_150=slope(A[:, i], 60, 150), umax_last_ten=num(d["umax"][140:, i].max()) if ok else None, density_min_last_ten=num(d["low"][140:, i].min()) if ok else None, lost_at=None if ok else num(d["lost_at"][i])))
    return out


def indep2(ph=None):
    """b_indep2.py: the independent program for the pumped quarter cell"""
    out = []
    for f in sorted(glob.glob(os.path.join(RAWB, "b2indep_*.npz"))):
        n = os.path.basename(f)[8:-4]; d = dict(np.load(f)); A = np.abs(d["Z1"]); T = len(A)
        if n.startswith("try") or not np.isfinite(A[5]).any():
            continue
        r = [dict(p=float(p), slope_second_half=slope(A[:, i], T // 2, T), slope_second_quarter=slope(A[:, i], T // 4, T // 2), size_last_period=num(A[-1, i]), umax_last_ten=num(d["umax"][-10:, i].max()), density_min_last_ten=num(d["low"][-10:, i].min())) for i, p in enumerate(d["p"])]; z = None
        for a, b in zip(r, r[1:]):
            g = lambda x: x["slope_second_half"] if x["slope_second_half"] is not None else x["slope_second_quarter"]
            if z is None and g(a) is not None and g(b) is not None and g(a) < 0 <= g(b):
                z = a["p"] - g(a) * (b["p"] - a["p"]) / (g(b) - g(a))
        if ph is not None:
            ph += [dict(part="B2, independent program b_indep2.py, no factors", run=n, law=str(d["law"]), source_end="stress at x = 0: " + str(d["wall"]), cells=int(d["cells"]), friction_ps=float("0." + str(d["tau"])), R_ohm_um=float(d["R"]), p=float(p), start_wave=float(d["seed"]), starts=[dict(begun_as="density wave, from rest", phasor=[[num("%.8g" % v.real), num("%.8g" % v.imag)] for v in d["Z1"][:, i]])]) for i, p in enumerate(d["p"])]
        out.append(dict(run=n, law=str(d["law"]), R_ohm_um=float(d["R"]), friction_ps=float("0." + str(d["tau"])), cells=int(d["cells"]), stress_at_the_wall={"in": "zero only while fluid flows in", "all": "zero at all times", "free": "nothing asked"}[str(d["wall"])], start_wave=float(d["seed"]), periods=T, rows=r, onset_p=z))
    return out


def indep3():
    """b_indep.py: the independent program for the cells of cells_law_G.json; the last entry of each run counts"""
    q = {}
    for x in load("b_indep.json"):
        q[(x["kind"], x.get("wall", "free"), x["cells"], x["input"], x["scale"])] = dict(cell="law_G_" + x["kind"], stress_at_the_wall={"in": "zero only while fluid flows into the sheet", "all": "zero at all times", "free": "nothing asked"}[x.get("wall", "free")] if x["kind"] == "loaded" else "closed wall", cells=x["cells"], input=x["input"], scale=x["scale"], gain_largest=x["largest"], gain_smallest=x["smallest"], umax=x["umax"], density_min=x["low"])
    return [q[k] for k in sorted(q)]


f4 = lambda x, n=4: "-" if x is None else "%.*f" % (n, x)
s4 = lambda x, n=4: "-" if x is None else "%+.*f" % (n, x)


def digits(r):
    """rates that jump from period to period are given with fewer digits"""
    return 3 if (r["scatter_ln_size"] or 0) < 0.1 else 1


def tables(sets, B3):
    """sets: {name: blocks}"""
    P_ = []; p = P_.append; key = lambda b: (b["law"], b["friction_ps"], b["R_ohm_um"]); main = sets["ideal"]; idx = {n: {key(b): b for b in v} for n, v in sets.items()}
    p("### Onsets\n\n| law | friction (ps) | R in the path of the wave (ohm um) | onset p: ideal end | the same, change spread over 0.01 | control end | on 480 cells: ideal; spread; control | largest speed and lowest density at the onset (ideal) | what else |\n|---|---|---|---|---|---|---|---|---|")
    for b in main:
        k = key(b); g = lambda n: idx.get(n, {}).get(k, {}).get("onset_p") if k in idx.get(n, {}) else None; w = lambda n: ("not run" if k not in idx.get(n, {}) else "%.4f" % g(n) if g(n) is not None else "none" if idx[n][k]["note"].startswith("none") else "not readable"); p("| %s | %.2f | %g | %s | %s | %s | %s; %s; %s | %s, %s | %s |" % (*k, w("ideal"), w("spread"), w("control"), w("ideal480"), w("spread480"), w("control480"), f4(b["umax_at_onset"], 3), f4(b["density_min_at_onset"], 2), b["note"]))
    for name, title in (("ideal", "ideal end (this program's own: the change of the condition is sharp)"), ("spread", "ideal end, the change spread over a fluid speed of 0.01")):
        p("\n### Rate per ps at the pumps of the plan, in brackets the largest speed of the pumped state; %s\n\n| law | p | R = 0 | 20 | 57.2 | 150 ohm um | R = 0, 0.40 ps |\n|---|---|---|---|---|---|---|" % title)
        for law in "MG":
            for q in PLAN:
                c = []
                for tau, R in ((0.85, 0.0), (0.85, 20.0), (0.85, 57.2), (0.85, 150.0), (0.40, 0.0)):
                    r = next((x for x in idx[name].get((law, tau, R), {"rows": []})["rows"] if x["p"] == q), None); c.append("-" if r is None else "LOST" if r["lost"] else "%s (%.3f%s%s)" % (s4(r["rate_per_ps"], digits(r)) if r["rate_per_ps"] is not None else "no rate", r["umax"], " OVER" if r["over_0429"] else "", "; x = 0: %.2f OVER" % r["umax_at_x0"] if r["x0_over_0429"] else ""))
                p("| %s | %g | %s |" % (law, q, " | ".join(c)))
    p("\n### Every row\n")
    for name in sets:
        for b in sets[name]:
            p("**%s: law %s, %.2f ps, %g ohm um, %s, %d cells, edge of K %g nm, wave %g; %s**\n\n| p | rate per ps | turn per period (deg) | slope of ln(size): begun as density wave, velocity wave | scatter of ln(size) | largest speed: grid cells; x = 0 | while the pump comes on | lowest density | rest of the pumped state | mark |\n|---|---|---|---|---|---|---|---|---|---|" % (name, b["law"], b["friction_ps"], b["R_ohm_um"], b["source_end"], b["cells"], b["k_edge_nm"], b["wave_size"], ("onset %.4f" % b["onset_p"]) if b["onset_p"] else "no onset"))
            for r in b["rows"]:
                m = ["LOST at %.1f" % r["lost_at"]] if r["lost"] else (["speed over 0.429"] if r["over_0429"] else []) + (["over 0.429 at x = 0"] if r["x0_over_0429"] else []) + (["the pumped state does not repeat itself exactly"] if r["rest_of_the_pumped_state"] > REST else []) + (["pump on over 20 ps"] if r["pump_comes_on_over_ps"] > 2 else [])
                p("| %g | %s | %s | %s, %s | %s | %s; %s | %s | %s | %s | %s |" % (r["p"], s4(r["rate_per_ps"]), f4(r["turn_per_period_deg"], 0), s4(r["slope_first_start"]), s4(r["slope_second_start"]), f4(r["scatter_ln_size"], 3), f4(r["umax"]), f4(r["umax_at_x0"]), f4(r["speed_while_the_pump_comes_on"]), f4(r["density_min"], 3), "-" if r["rest_of_the_pumped_state"] is None else "%.0e" % r["rest_of_the_pumped_state"], "; ".join(m)))
            p("")
    if B3:
        p("### B3: rates\n\n| cell | law | grid cells | scale | rate per ps | turn per period (deg) | slope of ln(size): two starts | largest speed of the pumped state; while the pump comes on | lowest density |\n|---|---|---|---|---|---|---|---|---|")
        for c in B3:
            for r in c["rates"]:
                p("| %s | %s | %d | %g | %s | %s | %s, %s | %s; %s | %s |" % (c["cell"], c["law"], c["cells"], r["scale"], s4(r["rate_per_ps"]), f4(r["turn_per_period_deg"], 0), s4(r["slope_first_start"]), s4(r["slope_second_start"]), f4(r["umax"]), f4(r["speed_while_the_pump_comes_on"]), f4(r["density_min"], 3)))
        p("\n### B3: one slot from rest, input 0.01 (in brackets: input 0.002)\n\n| cell | law | grid cells | scale | largest gain | smallest gain | largest speed | lowest density |\n|---|---|---|---|---|---|---|---|")
        for c in B3:
            q = {x["scale"]: x for x in c["one_slot_input_0002"]}
            for r in c["one_slot"]:
                k = q.get(r["scale"], {}); p("| %s | %s | %d | %g | %s (%s) | %s (%s) | %s (%s) | %s (%s) |" % (c["cell"], c["law"], c["cells"], r["scale"], f4(r["gain_largest"], 3), f4(k.get("gain_largest"), 3), f4(r["gain_smallest"], 3), f4(k.get("gain_smallest"), 3), f4(r["umax"]), f4(k.get("umax")), f4(r["density_min"], 3), f4(k.get("density_min"), 3)))
    return "\n".join(P_)


if __name__ == "__main__":
    T, Z2 = b2(); B3, Z3 = b3(); sets = dict(ideal=blocks_of(T, "density"), spread=blocks_of(T, "density", 0.01), ideal480=blocks_of(T, "density", cells=480), spread480=blocks_of(T, "density", 0.01, cells=480), control=blocks_of(T, "control"), control480=blocks_of(T, "control", cells=480))
    known = {"control, K as a step": blocks_of(T, "control", k_edge=0.0)}
    known.update({"ideal, K as a step, wave %g" % a: blocks_of(T, "density", k_edge=0.0, a0=a) for a in (0.002, 0.005, 0.02)}); known.update({"change spread over 0.01, K as a step, wave %g" % a: blocks_of(T, "density", 0.01, k_edge=0.0, a0=a) for a in (0.0005, 0.002, 0.005, 0.02)})
    size = {"ideal, wave %g" % a: blocks_of(T, "density", a0=a) for a in (0.002, 0.02)}; size.update({"change spread over 0.01, wave %g" % a: blocks_of(T, "density", 0.01, a0=a) for a in (0.0005, 0.002, 0.02)}); known = {k: v for k, v in known.items() if v}; size = {k: v for k, v in size.items() if v}
    b1 = load("b_B1.json"); h = load("b_held.json"); q = lambda law, R: {n: next({k: t[k] for k in ("clock", "J", "wave_unequal", "angle_deg", "speeds", "speeds_at_x0", "density_min")} | dict(sizes=[t["size0"], t["size1"]], read_end=42.864) for t in h["held"] if (t["law"], t["design"], t["clock"], t["R_ohm_um"]) == (law, n, c, R)) for n, c in (("N", 0.12), ("D", 0.06))}; held = q("G", 150.0)
    f = sorted(glob.glob(os.path.join(RAWB, "b3_law_G_loaded_*.npz")), key=lambda x: -int(re.search(r"_(\d+)\.npz$", x).group(1))); loaded = []
    if f:
        import b_loaded as L
        for x in f:
            loaded += L.gains(int(re.search(r"_(\d+)\.npz$", x).group(1)))
    rec = dict(code="second", part="stage B", written=time.strftime("%Y-%m-%d %H:%M:%S"),
               about={"B1": "sets as in result_second.json, from stage A's driver with the rows in b_rows (ROWS_B.md); held_150_ohm_um: law G, third slot of a held bit, read of 1.5, read end 42.864", "held_more": "both designs held under laws M and G with 0, 20, 57.2 and 150 ohm um",
                      "B2": "source end: ideal (density kept, no stress only while fluid flows in, sharp change), 10-nm edges of K, 240 grid cells, wave 0.005; rate: ln of the largest eigenvalue of the 2 x 2 map of the phasor over one carrier period, fitted over the periods 21 to 40 (b_pump.py); umax: grid cells, one carrier period of the pumped state; umax_at_x0: the end point itself; lost: no pumped state",
                      "B2_change_spread": "the same with the change of the end's condition spread over a fluid speed of 0.01 to each side", "B2_480_cells": "both forms on twice the cells", "B2_control": "density kept and no stress at all times", "B2_direct_runs": "one row per pump from rest, start wave 0.002, 150 periods, nothing taken out and no factors", "B2_independent_program": "b_indep2.py: staggered grid, Runge-Kutta, no smoothing; onset from the slopes of ln(size)", "B3_independent_program": "b_indep.py", "B2_known_case": "law M, 240 cells, K as a step", "B2_wave_size": "law M, other sizes of the wave", "B3": "gains at input 0.01; one_slot_input_0002: at 0.002; umax of the rates: pumped state with the wave of 0.001", "B3_law_G_loaded": "cells_law_G.json, law_G_loaded, with a wire at each wall (b_loaded.py)"},
               B1=[dict(s, held_150_ohm_um=held) if s["law"] == "G" else s for s in b1["sets"]], held_150_ohm_um=held, held_more=[{k: v for k, v in t.items() if k not in ("every_read_end", "Z")} for t in h["held"]], B2=sets["ideal"], B2_change_spread=sets["spread"], B2_480_cells=sets["ideal480"] + sets["spread480"] + sets["control480"], B2_control=sets["control"], B2_direct_runs=direct(), B2_independent_program=indep2(Z2), B3_independent_program=indep3(), B2_known_case=known, B2_wave_size=size, B3=B3, B3_law_G_loaded=loaded)
    g = os.path.join(HERE, "stageB_second.json"); json.dump(rec, open(g + ".tmp", "w"), indent=1, allow_nan=False); os.replace(g + ".tmp", g)
    g2 = os.path.join(HERE, "b_phasors.json"); json.dump(dict(code="second", written=rec["written"], how="For each start: phasor[n] = [re, im] of the 1-THz wave over carrier period n + 1 (a list that starts at 0), y = Im(Z exp(i w0 t)), t from the start of that period; after the period the wave was multiplied by factor_after[n]. ln(size) of the wave without the factors: L[n] = ln|phasor[n]| - sum over m < n of ln factor_after[m]; its slope against n over the periods from first_counted_period on is a rate per ps (one period is 1 ps). The rate of the tables: the real 2 x 2 matrix A with v[n+1] = A factor_after[n] v[n], v = (re, im), least squares over the same periods and both starts; rate = ln|largest eigenvalue|. B3: phasor of the odd part of the two ends.", rows=Z2 + Z3), open(g2 + ".tmp", "w"), allow_nan=False); os.replace(g2 + ".tmp", g2)
    t = tables(sets, B3) + "\n\n## Known case and wave sizes\n\n| case | onset p | largest speed there |\n|---|---|---|\n" + "\n".join("| law M, %s | %s | %s |" % (k, f4(b["onset_p"]), f4(b["umax_at_onset"])) for w in (known, size) for k, v in w.items() for b in v if b["R_ohm_um"] == 0 and b["friction_ps"] == 0.85 and b["law"] == "M")
    open(os.path.join(HERE, "b_logs", "b_tables.md"), "w", encoding="utf-8").write(t + "\n"); i, j = t.find("\n### Every row"), t.find("### B3: rates"); print(t[:i] + "\n\n" + t[j:]); print("\nstageB_second.json SHA-256 %s; b_phasors.json SHA-256 %s, %d rows; %s" % (sha(g), sha(g2), len(Z2) + len(Z3), rec["written"]))
