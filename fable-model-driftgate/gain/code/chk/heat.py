# C6 arithmetic: drift speed at 0.7 J_th (viscous thresholds of runs\gr*.json) and Joule heat n m* v0^2 / tau relative to Part I's cell.
# Part I (fable-model-chain/results.json): v0_operating_m_s = 240016.257, dissipation_operating_kW_cm2 = 1.26703 (same n, m*, tau assumed).
SU = 2.3312e6; VF = 0.429
P1_v0, P1_P = 240016.25718980448, 1.267026989225586
th = {'GI (viscous)': 0.16342, 'GI (inviscid)': 0.14752, 'G0 (viscous)': 0.10739, 'G1 (viscous)': 0.11950}
for k, J in th.items():
    v = 0.7 * J
    print(f'{k:15s} J_th {J:.5f}  v0 = {v:.5f} units = {v*SU:.4e} m/s = {v/VF:.4f} v_F;  heat {P1_P*(v*SU/P1_v0)**2:.3f} kW/cm2; '
          f'ratio to GI viscous {(v/(0.7*th["GI (viscous)"]))**2:.3f}; to Part I operating {(v*SU/P1_v0)**2:.3f}')
