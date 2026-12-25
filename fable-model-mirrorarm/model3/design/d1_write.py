# -*- coding: utf-8 -*-
"""d1_write.py (lane C, round 3): strip_choice.json from d1_pairs_85.json, d1_pairs_40.json, d1_confirm.json (runs, 200 cells per half), d1_coarse.json (the three clocks on 100 cells per half) and the linear noise of lin3.log (400 cells)."""
import hashlib, json, math, os, time
H = os.path.dirname(os.path.abspath(__file__))
J = lambda n: json.load(open(os.path.join(H, n), encoding="utf-8"))
runs = {0.85: J("d1_pairs_85.json")["results"], 0.40: J("d1_pairs_40.json")["results"]}
for r in J("d1_confirm.json")["results"]:
    runs[r["friction_ps"]].append(r)
coarse = {(r["friction_ps"], round(r["clock"], 3)): r for r in J("d1_coarse.json")["results"]}
NOISE = {("A85", 0.85): 0.005166, ("A85S", 0.85): 0.005194, ("A85", 0.40): 0.005136, ("A85S", 0.40): 0.005109}       # lin3.log, 400 cells, rms of the two bits, 1 um
two = math.sqrt(2 / 0.686)
e = lambda r: r["read_ends"][1]
F = lambda r: min(e(r)["margins"]) / (NOISE[(r["arm"], r["friction_ps"])] * two)
out = dict(status="READY", time=time.strftime("%Y-%m-%d %H:%M:%S") + " JST", made_by="design (lane C)", arm="A85S", strip_nm=60, slit_nm=10, clock_ends_before_each_end_nm=70)
low = {0.85: 0.236, 0.40: 0.338}
high = {0.85: 0.270, 0.40: 0.385}
ag, full = {}, {}
for ps in (0.85, 0.40):
    st = sorted([r for r in runs[ps] if r["arm"] == "A85S"], key=lambda r: r["clock"])
    ok = [r for r in st if r["admissible"]]
    nom = ok[-1]
    nxt = [r for r in st if r["clock"] > nom["clock"]][0]
    assert not nxt["admissible"] and abs(nxt["clock"] - nom["clock"] - 0.001) < 1e-6, "the next clock (0.001 higher) must have been run and be outside"
    pick = [[r for r in st if abs(r["clock"] - c) < 1e-6][0] for c in (low[ps], nom["clock"], high[ps])]
    a85 = [r for r in runs[ps] if r["arm"] == "A85"][0]
    row = lambda r: dict(clock=r["clock"], cells_per_half=r["cells_per_half"], wave_unequal=round(e(r)["wave"], 4), margin=round(min(e(r)["margins"]), 4), speed=round(r["speed"], 4), density_min=round(r["density_min"], 4), density_min_at_nm=round(r["density_min_at_nm"]),
                         theta_deg=e(r)["theta_deg"], thresholds=[round(v, 4) for v in e(r)["thresholds"]], P0=[round(v, 5) for v in e(r)["P0"]], P1=[round(v, 5) for v in e(r)["P1"]], F_min=round(F(r), 1), inside_the_limits=r["admissible"])
    out["%.2f" % ps] = dict(clocks=[r["clock"] for r in pick], nominal_clock=nom["clock"],
                            expected=dict(wave_unequal=round(e(nom)["wave"], 4), margin=round(min(e(nom)["margins"]), 4), speed=round(nom["speed"], 4), density_min=round(nom["density_min"], 4), noise_read_1um=NOISE[("A85S", ps)], F_min=round(F(nom), 1)))
    ag["%.2f" % ps] = dict(wave_ratio=round(e(nom)["wave"] / e(a85)["wave"], 4), F_ratio=round(F(nom) / F(a85), 4), noise_ratio=round(NOISE[("A85S", ps)] / NOISE[("A85", ps)], 4), A85=dict(row(a85), noise_read_1um=NOISE[("A85", ps)]))
    full["%.2f" % ps] = dict(at_the_three_clocks=[row(r) for r in pick], first_clock_outside_a_limit=row(nxt), the_three_clocks_on_100_cells_per_half=[row(coarse[(ps, round(r["clock"], 3))]) for r in pick])
out["against_A85"] = ag
out["how_the_read_is_defined"] = ("Stiffness K and rest state are those of A85. The clock's profile (form V, two halves in antiphase) is multiplied on each half by an edge of 10 nm (tanh, 10 to 90 percent) whose middle is 70 nm before the end of the arm. "
                                  "Read of an end: the mean over the last 60 nm of h - h_s, h_s = 1 + s(x) the rest density of the slot (no clock part is taken off); its phasor over the last carrier period before the read end, as in 1.5 of plan 2, without the correction factor of the wall read; "
                                  "y = half the difference of the two ends (right minus left). Cells that the strip's inner edge cuts count with their share.")
out["runs"] = full
out["notes"] = ["Noise-free pairs of 17 slots (Part VI's order of bits), 200 cells per half (1.92 nm), 64 bit, read end 42.864, ladder read of PLAN3 1.1 with two equal arms; the limits are taken over all cells and all times of both rows.",
                "0.85 ps: the lowest density (at the end wall, under the strip) is the limit that is reached first. 0.40 ps: the largest speed (near the middle) is reached first, the density shortly after.",
                "The nominal clocks were searched in steps of 0.001: the next clock was run and is outside a limit. They stand close to a limit. On cells of 3.6 to 3.85 nm the wave is 2 to 3 percent larger and the density at the end wall comes out lower by about 0.01 (see runs, the_three_clocks_on_100_cells_per_half), so a code on such a grid will find the nominal clock a little outside the limit of 0.45. That is the grid and not an error of the code; by the plan the limits are reported and not used for a choice.",
                "Here h_ref of the strip read is the rest density h_s.  If a code takes another constant reference, only the mean changes, not the phasor.",
                "F_min = smallest margin / (linear noise of the read at rest for 1 um, 400 cells, rms of the two bits, times sqrt(2/0.686)). In round 2 the spread of rows with noise was 0 to 5 percent larger than this linear value, so F of rows with noise comes out up to 5 percent smaller."]
p = os.path.join(H, "strip_choice.json")
assert not os.path.exists(p), "strip_choice.json is written once"
json.dump(out, open(p + ".tmp", "w", encoding="utf-8"), indent=1, allow_nan=False)
os.rename(p + ".tmp", p)
print(open(p, encoding="utf-8").read())
print("sha256", hashlib.sha256(open(p, "rb").read()).hexdigest(), time.strftime("%H:%M:%S"))
