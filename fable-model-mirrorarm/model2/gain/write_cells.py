# -*- coding: utf-8 -*-
"""writes cells_law_G.json: cells made for law G that amplify by more than 1.5 with the next gate as load (layout of "pumped_cells" in plan2_values.json), with what both programs of this lane give.
usage: write_cells.py [<file with the checked closed cell>]"""
import datetime
import hashlib

from gtools import *

LOADED = dict(stack=(77.0, 7.9, 99.7), len=(179.5, 153.9, 94.3), lev={"T": 0.309}, pump=[("Si", 2, 0.172, 0.0)])


def entry(c, extra):
    o = {"stack_nm": list(c["stack"]), "half_lengths_nm": dict(zip(("Si", "gap", "So"), c["len"])), "levels": {k: v for k, v in c["lev"].items() if v}, "voltages_at_scale_1": [{"electrode": e, "THz": k, "a": a, "phase_deg": ph} for e, k, a, ph in c["pump"]]}
    o.update(extra)
    return o


if __name__ == "__main__":
    st, ln = LOADED["stack"], LOADED["len"]
    X, C, f = X_of(st[1], ln[2]), EPS0 * EPSZ * ln[2] / st[1], shift_factor(st)
    out = {
        "status": "READY",
        "written": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S") + " JST",
        "by": "lane D (gain), round 2",
        "common": "as plan2_values.json, pumped_cells: mirrored, closed, no contact, stiffness edge 10 nm, 0.85 ps, law G; voltage on an electrode = a sin(2 w0 t + phase), a = the shift of the density that an S gate would ask for (form V; top gate with its share ratio r_T); pump and input inside the clock's window for one slot from rest; input +a on SoR and -a on SoL at 1 THz, phases 0 and 90 degrees (this lane used a = 0.002; the output is per input).",
        "note": "First the cell with the next gate as load (the criterion of the brief). It is in tune only with its load: without the load both programs give 0.49 with and without pump. The load is not part of plan2_values.json, so it is defined here. Then, when present, 'law_G_closed': the best cell found without a load, which the two codes can run as they run run_B.",
        "law_G_loaded": entry(LOADED, {
            "load": {"where": "at both ends of the sheet (x = +L and x = -L) a wire that carries one capacitor to a plate at rest: the next cell's outer S gate, taken as large as the cell's own (94.3 nm long, 7.9 nm from its sheet)",
                     "capacitance_F_per_m_of_width": C, "capacitance_in_model_units_X": X,
                     "X_means": "charge in units of e n0 x 576.62 nm per unit of potential (0.6340 V)",
                     "series_resistance_ohm_um": 57.2,
                     "equations": "wire potential U_w: X dU_w/dt = current that flows from the sheet into the wire; sheet potential at the wall minus U_w = R x current; sheet potential there = B for the fluid at rest, B(p=0) = v_F^2 sqrt(h) + E_s (h - h_s) - v_F^2 - V(t) with the same V(t) of the gates as in the plan's 1.1; no viscous stress at the wall",
                     "output": "odd part of U_w at 1 THz over the read period that ends at 38.864, times (1 - t_S)/K_S(1) = %.4f, which turns a potential into the shift a that this voltage gives on an S gate; divided by the input a" % f},
            "slot_scales": [0, 0.9, 1.0, 1.05],
            "law_G": {"one_slot_gain_with_load_largest_smallest": {
                "first program, 63 cells per half": {"0": [0.80, 0.80], "0.9": [2.26, 0.67], "1.0": [3.00, 0.57], "1.05": [3.08, 0.54]},
                "second program, 63 cells per half": {"0": [0.79, 0.79], "0.9": [2.08, 0.69], "1.0": [2.83, 0.60], "1.05": [3.07, 0.55]}},
                "speed": {"first program": {"0.9": 0.321, "1.0": 0.358, "1.05": 0.371}, "second program": {"0.9": 0.309, "1.0": 0.348, "1.05": 0.360}},
                "lowest_density": {"0.9": 0.76, "1.0": 0.69, "1.05": 0.65},
                "without the load": "0.49 with and without pump; rate of a small odd wave -0.71 to -0.72 per ps with and without pump"},
        }),
        "sources": "e1c_L85b.json, e1c_L85c.json (search), e1_check_L85c.json (both programs, 63 and 105 cells; the unrounded cell at a = 0.1814: 3.09 on 63 cells, 2.97 on 105 cells), run of 05:10 to 05:11 JST for the rounded cell",
    }
    if len(sys.argv) > 1:
        out["law_G_closed"] = json.load(open(os.path.join(HERE, sys.argv[1])))
    json.dump(out, open(os.path.join(HERE, "cells_law_G.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print(out["written"], hashlib.sha256(open(os.path.join(HERE, "cells_law_G.json"), "rb").read()).hexdigest())
