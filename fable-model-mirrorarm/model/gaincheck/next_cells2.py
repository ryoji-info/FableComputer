import os; import json
H = os.path.dirname(os.path.abspath(__file__))
f = H + r"\cells_for_next_round.json"
c = json.load(open(f))
W = json.load(open(H + r"\search_c2_W.json"))["best"]["row"]
c["proposed_runs"] = {
    "common": "closed mirrored cell, friction time 0.85 ps, nu0 0.01544, tau_ee 0.3356, voltages in form V (a x K_S(1) x window x r), stiffness step 10 nm (10 to 90 %), voltage = a sin(2 w0 t + phase), switched on with a raised cosine of 6 units or with the clock window; input: +v on the right So, -v on the left So, 1 THz",
    "a_claim2_cell_W_growth": {"scales": [0.85, 0.90, 0.95, 1.0], "seed_odd": 0.001, "checker_rate_per_ps": [-0.049, 0.003, 0.048, 0.088], "checker_speed": [0.316, 0.337, 0.359, 0.376], "files": "w_load.log, width_c2_W.log, fd_c2_W.log"},
    "b_claim1_one_slot": {"run_B": {"scales": [0, 0.9, 1.0], "input_phase_deg": -67.6, "checker_gain": [1.37, 4.66, 5.30], "checker_speed": [0.007, 0.305, 0.359]}, "cell_W": {"scales": [0, 0.8, 0.9], "input_phase_deg": -88, "checker_gain": [2.04, 8.18, 11.24], "checker_speed": [0.006, 0.327, 0.362]}, "files": "slotgeo_runB_g1.log, grow_c2_W.log, speeds_geo.log"},
    "with_two_dimensional_electrostatics": {"cell_W": "all lengths x 0.96 to 0.97", "run_B": "its own lengths, pump x 0.8"}}
json.dump(c, open(f, "w"), indent=1)
print(list(c))
