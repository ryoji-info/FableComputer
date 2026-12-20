# Round 3, A4: heat per area and physical units for D1 and D2 (arithmetic on top of round 1's heat.py; profile part in-model from R6/R7 rows).
# Heat per area of the drift = n m* v^2 / tau (heat.py, round 1). With a shifted rest density h_s under an S gate, at fixed current J:
#   n = h_s n0, m* = sqrt(h_s) m0, v = J / h_s  ->  local heat / (heat of the unshifted cell at the same J) = h_s^(-1/2).
# Cell average over x with the static profile h_s(x) of the state (W1 with 10-nm edges).
import os, sys, json, math
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(H, 'ha'))
os.environ.setdefault('HA_DEVICE', 'cpu')
import numpy as np
import g_engine as GE
G = os.path.dirname(H); R3 = os.path.join(G, 'r3')
SU = 2.3312e6; VF = 0.429; TU_PS = 0.24735; LU_NM = 576.62
P1_v0, P1_P = 240016.25718980448, 1.267026989225586      # Part I operating point (results.json), as in heat.py
JTH = 0.11950
e, n0, eps0 = 1.602176634e-19, 1e16, 8.8541878128e-12
lens = GE.E.CELLS['G1'][0]; Lc = sum(lens)
x = np.linspace(0, Lc, 4001)
we = 10.0 / (2 * math.atanh(0.8))
W1 = 0.5 * (1 - np.tanh((x - lens[0]) / we))


def heat(J, s):
    hs = 1 + s * W1
    rel = np.trapezoid(hs ** -0.5, x) / Lc
    P_unshift = P1_P * (J * SU / P1_v0) ** 2
    return P_unshift * rel, rel, P_unshift


out = {}
G1_07 = P1_P * (0.7 * JTH * SU / P1_v0) ** 2
designs = {'D1': (0.5, -0.20, 0.40, 0.060), 'D2': (0.6, -0.05, 0.40, 0.075)}
for nm, (f, s0, s1, A) in designs.items():
    J = f * JTH
    rec = dict(f=f, J=J, drift_speed_m_s=J * SU, drift_over_vF=J / VF)
    for lab, s in (('bit0', s0), ('bit1', s1)):
        P, rel, Pu = heat(J, s)
        rec['heat_' + lab + '_kW_cm2'] = P; rec['heat_' + lab + '_rel_unshifted'] = rel
    rec['heat_unshifted_kW_cm2'] = P1_P * (J * SU / P1_v0) ** 2
    rec['vs_PartI_1.27'] = [rec['heat_bit0_kW_cm2'] / P1_P, rec['heat_bit1_kW_cm2'] / P1_P]
    rec['vs_G1_0.7Jth'] = [rec['heat_bit0_kW_cm2'] / G1_07, rec['heat_bit1_kW_cm2'] / G1_07]
    # physical units (parallel plates, eps_r 3.32, 5 nm)
    V_per_sigma = e * n0 * 5e-9 / (eps0 * 3.32)
    rec.update(J_A_per_m=e * n0 * SU * J, V_per_unit_sigma_5nm=V_per_sigma, level0_mV=s0 * V_per_sigma * 1e3, level1_mV=s1 * V_per_sigma * 1e3,
               swing_mV=(s1 - s0) * V_per_sigma * 1e3, clock_density_cm2=A * 1e12, clock_mV_5nm=A * V_per_sigma * 1e3,
               slot_ps=58.58 * TU_PS, window_on_ps=0.8 * 58.58 * TU_PS, window_edge_ps=4 * TU_PS, read_end_ps=42.864 * TU_PS,
               switch_edge_centre_ps=54.0 * TU_PS, switch_edge_width_ps=6.0 * TU_PS, carrier_period_ps=TU_PS / 0.247350,
               cell_nm=Lc, S_gate_nm=lens[0], gap_nm=lens[1])
    out[nm] = rec
out['G1_0.7Jth_kW_cm2'] = G1_07
out['PartI_kW_cm2'] = P1_P
# arithmetic written out
out['arithmetic'] = [
    'J [A/m] = e n0 v_unit J = 1.602e-19 C x 1e16 m^-2 x 2.3312e6 m/s x J = %.1f A/m x J' % (e * n0 * SU),
    'V per unit sigma (5 nm) = e n0 d / (eps0 3.32) = 1.602e-19 x 1e16 x 5e-9 / (8.854e-12 x 3.32) = %.4f V' % (e * n0 * 5e-9 / (eps0 * 3.32)),
    'heat = 1.267 kW/cm2 x (v0 / 2.400e5 m/s)^2 x <h_s^-1/2>_cell (n m* v^2/tau at fixed J with n = h_s n0, m* ~ sqrt(h_s), v = J/h_s)',
    'time unit 0.24735 ps; slot 58.58 units; window on 0.8 of it; read end 42.864 units after the slot start']
# wave part from the R6 profiles (in-model): <h m u^2> over the cell and the carrier period / the same for the rest state of the state
pf = os.path.join(R3, 'profiles_D1.npz')
if os.path.exists(pf):
    p = np.load(pf); xx = p['x_nm']
    for lab in ('s020m', 's040p', 's000'):
        hs = p['hs_' + lab]; h = hs + p['dh_' + lab]; u = p['u_' + lab]
        num = np.trapezoid((h * np.sqrt(hs) * u ** 2).mean(axis=0), xx)
        J = 0.5 * JTH
        den = np.trapezoid(hs * np.sqrt(hs) * (J / hs) ** 2, xx)
        out['D1_wave_factor_' + lab] = float(num / den)
json.dump(out, open(os.path.join(R3, 'a4_heat_units.json'), 'w'), indent=1)
print(json.dumps(out, indent=1))
