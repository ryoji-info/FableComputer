# -*- coding: utf-8 -*-
"""sbg_ref.py -- shared reference numbers and closed forms for the segmented-back-gate study.

NOT a file of the record. It collects (a) the operating point of Part I as the released chain
codes it (fable-model-chain/constants.py, ds_cell.py), (b) standard closed forms for gated
monolayer graphene at finite temperature, and (c) the material ladder of this study.
Each agent's own solver must reproduce the rows printed by `python sbg_ref.py` (table B) where
the row applies to it, before any new result from that solver is trusted.

Conventions
-----------
SI units. Densities in m^-2 (1e12 cm^-2 = 1e16 m^-2). Electron density positive for n-type.
Sheet conductivity: sigma(w) = (D/pi) * i / (w + i/tau), D = Drude weight (T = 0: e^2 E_F / hbar^2).
Gate capacitances are geometric, per unit area: C = eps0 * eps_z / d.
"""
import math

import numpy as np

# --- constants (CODATA, as in fable-model-chain/constants.py) ---
e = 1.602176634e-19
hbar = 1.054571817e-34
kB = 1.380649e-23
eps0 = 8.8541878128e-12
h_planck = 2.0 * math.pi * hbar
vF = 1.0e6

# --- Part I operating point as the released chain codes it ---
EPS_Z = 3.32          # design value; the record's band is 3.3-3.8 (Part I Table 3 quotes 3.4-3.8)
EPS_X = 6.9           # in-plane hBN permittivity (not in the record; needed for fringing)
D_TOP = 10e-9         # top-gate hBN thickness of Part I
N_OP = 1.0e16         # 1e12 cm^-2
F0 = 1.0e12
T300, TCAP = 300.0, 353.0
TAU_300 = 1.0e-12     # the record's best-case lifetime at 300 K (mobility ~86,000 cm^2/Vs)
CELL_W = 1.7e-6       # width behind constants.cell_area_cm2 = 1e-8 cm^2 (576 nm x ~1.7 um)
ONE_LEVEL = 0.0197    # delivered '1': relative density swing at the source plane (F = 2 fixed point)
KNEE = (0.0076, 0.0115)   # 1-dB compression knee band, same plane


def tau_record(T):
    """Record's lifetime law: phonon-limited 1/T."""
    return TAU_300 * T300 / T


def k_F(n):
    return math.sqrt(math.pi * abs(n))


def E_F(n):
    return hbar * vF * k_F(n)


def m_star(n):
    return E_F(n) / vF ** 2


def cap(d, eps=EPS_Z):
    """Parallel-plate gate capacitance per area, F/m^2."""
    return eps0 * eps / d


# ---------------------------------------------------------------- finite temperature
def _F1(eta):
    """Complete Fermi-Dirac integral of order 1: int_0^inf x/(1+exp(x-eta)) dx."""
    xmax = max(eta, 0.0) + 60.0
    x = np.linspace(0.0, xmax, 200001)
    y = x / (1.0 + np.exp(np.clip(x - eta, -700, 700)))
    return float(np.sum(0.5 * (y[1:] + y[:-1]) * (x[1:] - x[:-1])))


def n_e_n_h(mu, T):
    """Electron and hole sheet densities (m^-2) at chemical potential mu (J, from the Dirac point)."""
    a = (2.0 / math.pi) * (kB * T / (hbar * vF)) ** 2
    eta = mu / (kB * T)
    return a * _F1(eta), a * _F1(-eta)


def n_net(mu, T):
    ne, nh = n_e_n_h(mu, T)
    return ne - nh


def mu_of_n(n, T):
    """Chemical potential (J) for net density n (m^-2) at temperature T."""
    lo, hi = -2.0 * e, 2.0 * e
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if n_net(mid, T) < n:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def drude_energy(mu, T):
    """E_D = 2 kT ln(2 cosh(mu/2kT)); Drude weight D = e^2 E_D / hbar^2. T -> 0: E_D = |mu|."""
    x = abs(mu) / (2.0 * kB * T)
    return 2.0 * kB * T * (x + math.log1p(math.exp(-2.0 * x)))


def drude_weight(mu, T):
    return e ** 2 * drude_energy(mu, T) / hbar ** 2


def L_kin(mu, T):
    """Kinetic inductance per square (H): pi / D."""
    return math.pi / drude_weight(mu, T)


def C_quantum(mu, T):
    """Quantum capacitance per area, F/m^2."""
    x = mu / (kB * T)
    return (2.0 * e ** 2 * kB * T / (math.pi * hbar ** 2 * vF ** 2)) * math.log(2.0 * (1.0 + math.cosh(x)))


def dual_gate_density(Vt, Vb, Ct, Cb, T, n_res=0.0):
    """Net density (m^-2) and chemical potential (J) of a grounded graphene sheet between two gates.
    Vt, Vb: gate voltages measured from the flat-band (Dirac) condition; n_res: residual doping.
    e*n = Ct*(Vt - mu/e) + Cb*(Vb - mu/e) + e*n_res  (parallel-plate, quantum capacitance included)."""
    lo, hi = -2.0 * e, 2.0 * e
    for _ in range(200):
        mu = 0.5 * (lo + hi)
        lhs = e * n_net(mu, T)
        rhs = Ct * (Vt - mu / e) + Cb * (Vb - mu / e) + e * n_res
        if lhs < rhs:
            lo = mu
        else:
            hi = mu
    mu = 0.5 * (lo + hi)
    return n_net(mu, T), mu


# ---------------------------------------------------------------- plasmon line
def speed_eq1(n, C):
    """Part I Eq. (1), written for a total AC-grounded gate capacitance C (F/m^2).
    Single top gate: C = cap(d). Dual gate, both AC-grounded: C = Ct + Cb."""
    g = 2.0 * e ** 2 * k_F(n) / (math.pi * hbar * vF * C)
    return vF * (1.0 + g) / math.sqrt(1.0 + 2.0 * g)


def speed_tl(mu, T, C):
    """Transmission-line (local capacitance) speed 1/sqrt(L_k C), no quantum-pressure term."""
    return 1.0 / math.sqrt(L_kin(mu, T) * C)


def z0_per_width(s, C):
    """Line impedance times width, Ohm*m: 1/(C s)."""
    return 1.0 / (C * s)


def k_complex(f, s, tau):
    """Complex wavenumber of the damped line: k = (w/s) sqrt(1 + i/(w tau))."""
    w = 2.0 * math.pi * f
    return (w / s) * np.sqrt(1.0 + 1j / (w * tau))


def loss_dB_per_length(f, s, tau):
    return 20.0 * math.log10(math.e) * float(np.imag(k_complex(f, s, tau)))


def step_reflection(Z1, Z2):
    """Amplitude reflection of a wave arriving in line 1 at an abrupt step to line 2."""
    return (Z2 - Z1) / (Z2 + Z1)


# ---------------------------------------------------------------- Dyakonov-Shur cell (Part I Eqs. 2-4)
def ds_increment(M, s, L, tau):
    """Eq. (2): growth (+) or decay (-) rate of the cavity mode, 1/s."""
    v0 = M * s
    return (s ** 2 - v0 ** 2) / (2.0 * s * L) * math.log((s + v0) / (s - v0)) - 1.0 / (2.0 * tau)


def ds_threshold_small_M(f0, tau):
    """Eq. (3): M_th ~ 1/(8 f0 tau)."""
    return 1.0 / (8.0 * f0 * tau)


def ds_threshold_exact(s, L, tau):
    """Root of Eq. (2) in 0 < M < 1 (None if the increment never reaches zero)."""
    Ms = np.linspace(1e-4, 0.999, 20000)
    w = np.array([ds_increment(M, s, L, tau) for M in Ms])
    idx = np.where(w > 0)[0]
    return None if len(idx) == 0 else float(Ms[idx[0]])


def cell_length(s, f0, M):
    """Eq. (4): L = (s/4 f0)(1 - M^2)."""
    return s / (4.0 * f0) * (1.0 - M ** 2)


# ---------------------------------------------------------------- material ladder
def tau_from_mobility(mu_cm2, n):
    """Drude lifetime for a mobility (cm^2/Vs) at density n: tau = mu E_F / (e vF^2)."""
    return mu_cm2 * 1e-4 * E_F(n) / (e * vF ** 2)


def mobility_from_tau(tau, n):
    return tau * e * vF ** 2 / E_F(n) * 1e4


def rho_acoustic(T, D_A_eV=18.0, rho_m=7.6e-7, v_ph=2.1e4):
    """Acoustic-phonon sheet resistivity (Ohm), density independent:
    rho = pi D_A^2 kB T / (4 e^2 hbar rho_m v_ph^2 vF^2). D_A = 18 eV gives ~30 Ohm at 300 K."""
    DA = D_A_eV * e
    return math.pi * DA ** 2 * kB * T / (4.0 * e ** 2 * hbar * rho_m * v_ph ** 2 * vF ** 2)


def tau_acoustic(n, T, D_A_eV=18.0):
    return math.pi * hbar ** 2 / (e ** 2 * E_F(n)) / rho_acoustic(T, D_A_eV)


# Mobilities of the attached paper (Fukamachi et al., Nat. Electron. 6, 126 (2023), Extended Data Table 1):
# two-terminal field-effect values at room temperature, CVD graphene, CVD multilayer hBN (about 5 nm).
LADDER = [
    # key, label, mobility cm^2/Vs (None = given as tau), tau at 300 K (None = from mobility at N_OP)
    ("M1", "attached paper, hBN/Gr/hBN, average (holes 5,477 / electrons 5,551)", 5500.0, None),
    ("M2", "attached paper, hBN/Gr/hBN, maximum (holes 10,219)", 10219.0, None),
    ("M3", "measured propagating acoustic THz plasmons at 300 K, record's baseline tau 0.4-0.6 ps (Part I P154)", None, 0.5e-12),
    ("M4", "Part I record value, tau(300 K) = 1.0 ps (mobility ~86,000)", None, 1.0e-12),
    ("M5", "theory: acoustic-phonon limit only, D_A = 18 eV (upper bound; no remote phonons, no impurities)", None, "acoustic"),
]


def ladder(n=N_OP, T=T300):
    rows = []
    for key, label, mob, tau in LADDER:
        if tau == "acoustic":
            t = tau_acoustic(n, T)
        elif tau is None:
            t = tau_from_mobility(mob, n)
        else:
            t = tau * (T300 / T)
        rows.append((key, label, mobility_from_tau(t, n), t))
    return rows


# ---------------------------------------------------------------- energies and noise
def quanta(energy_J, f=F0):
    return energy_J / (h_planck * f)


def pulse_energy_travelling(a, n, C, area):
    """Energy stored by a travelling wave of relative density amplitude a over `area`
    (electric + kinetic, time-averaged): (a n e)^2 * area / (2 C)."""
    return (a * n * e) ** 2 * area / (2.0 * C)


def gate_charge_energy(x, n, Cg, area):
    """Energy to shift the density of `area` by the fraction x through a gate of capacitance Cg:
    (x n e)^2 * area / (2 Cg)."""
    return (x * n * e) ** 2 * area / (2.0 * Cg)


def kTC_noise_voltage(Ctot, T):
    return math.sqrt(kB * T / Ctot)


if __name__ == "__main__":
    P = print
    Ct = cap(D_TOP)
    s = speed_eq1(N_OP, Ct)
    P("=== A. Part I operating point (released chain values) ===")
    P(f"A1  E_F(1e12 cm^-2)            = {E_F(N_OP)/e*1e3:.2f} meV      (Part I: 117 meV)")
    P(f"A2  C_top (10 nm, eps 3.32)    = {Ct*1e3:.4f} mF/m^2  -> {Ct/e*1e-4:.3e} cm^-2 per volt")
    P(f"A3  gate voltage for 1e12      = {e*N_OP/Ct:.4f} V (geometric), field {e*N_OP/Ct/D_TOP*1e-9:.4f} V/nm")
    P(f"A4  s, Eq. (1)                 = {s:.4e} m/s   (design 2.33e6)")
    for T in (T300, TCAP):
        tau = tau_record(T)
        Mth = ds_threshold_small_M(F0, tau)
        L = cell_length(s, F0, 0.7 * Mth)
        P(f"A5  T={T:.0f} K: tau={tau*1e12:.3f} ps, Q=w*tau={2*math.pi*F0*tau:.2f}, M_th(Eq.3)={Mth:.4f}, "
          f"exact root of Eq.(2) at L={L*1e9:.1f} nm: {ds_threshold_exact(s, L, tau):.4f}")
        P(f"    L(Eq.4, M=0.7 M_th) = {L*1e9:.1f} nm; zero-drift quarter wave = {s/(4*F0)*1e9:.1f} nm; "
          f"loss {loss_dB_per_length(F0, s, tau)*s/F0:.2f} dB per wavelength, "
          f"{loss_dB_per_length(F0, s, tau)*L:.2f} dB per cell transit")
    P(f"A6  Z0*W = 1/(C s)             = {z0_per_width(s, Ct)*1e6:.1f} Ohm*um; for W = 1.7 um: {z0_per_width(s, Ct)/CELL_W:.1f} Ohm")
    P(f"A7  J = n e v0 at M=0.7*0.147  = {N_OP*e*0.7*0.147*s*1e-3:.3f} mA/um... (Part I: 0.38 mA/um)")
    P()
    P("=== B. Baseline rows every solver in this study must reproduce (finite T, closed forms) ===")
    for T in (T300, TCAP):
        mu = mu_of_n(N_OP, T)
        ED = drude_energy(mu, T)
        ED0 = drude_energy(0.0, T)
        ne, nh = n_e_n_h(0.0, T)
        P(f"B1  T={T:.0f} K: mu(1e12) = {mu/e*1e3:.2f} meV; Drude energy E_D = {ED/e*1e3:.2f} meV; "
          f"at neutrality E_D = {ED0/e*1e3:.2f} meV -> Drude-weight ratio neutral/active = {ED0/ED:.3f}")
        P(f"    thermal carriers at neutrality: n_e = n_h = {ne*1e-4:.3e} cm^-2; "
          f"C_q(active) = {C_quantum(mu, T)*1e3:.2f} mF/m^2, C_q(neutral) = {C_quantum(0.0, T)*1e3:.2f} mF/m^2")
    P("B2  dual-gate speed, Eq. (1) with C = C_top + C_back, both gates AC-grounded, n = 1e12 cm^-2:")
    for dt, db in ((10e-9, None), (10e-9, 300e-9), (10e-9, 30e-9), (10e-9, 10e-9), (10e-9, 5e-9), (5e-9, None), (5e-9, 5e-9)):
        C = cap(dt) + (cap(db) if db else 0.0)
        sv = speed_eq1(N_OP, C)
        P(f"    d_top={dt*1e9:4.0f} nm, d_back={'none' if db is None else '%4.0f nm' % (db*1e9)}: C={C*1e3:6.3f} mF/m^2, "
          f"s={sv:.3e} m/s (s/vF={sv/vF:.2f}), quarter wave at 1 THz = {sv/(4*F0)*1e9:6.1f} nm, Z0*W={z0_per_width(sv, C)*1e6:6.1f} Ohm*um")
    P("B3  back-gate lever: density change per volt on a back gate, and volts for a 20 % shift of 1e12 cm^-2:")
    for db in (300e-9, 100e-9, 30e-9, 10e-9, 5e-9, 2e-9):
        Cb = cap(db)
        P(f"    d_back={db*1e9:5.0f} nm: {Cb/e*1e-4:.3e} cm^-2/V; 0.2e12 cm^-2 needs {0.2*N_OP*e/Cb*1e3:8.2f} mV; "
          f"1e12 needs {N_OP*e/Cb:7.3f} V = {N_OP*e/Cb/db*1e-9:.3f} V/nm")
    T = T300
    P("B4  quantum-capacitance check, d_top = 10 nm, back gate absent, 300 K: V_top -> n")
    for V in (0.0, 0.1, 0.3, 0.5446, 1.0):
        n, mu = dual_gate_density(V, 0.0, Ct, 0.0, T)
        P(f"    V_top={V:6.4f} V: n = {n*1e-4:.4e} cm^-2 (geometric alone {Ct*V/e*1e-4:.4e}), mu = {mu/e*1e3:.1f} meV")
    P("B5  passive line, d_top = 10 nm: abrupt density step 1e12 -> x (T = 0 Drude weight, same C, Eq. (1) speeds)")
    Z1 = z0_per_width(s, Ct)
    for x in (2.0, 0.5, 0.25, 0.1):
        s2 = speed_eq1(x * N_OP, Ct)
        r = step_reflection(Z1, z0_per_width(s2, Ct))
        P(f"    n2/n1={x:4.2f}: s2/s1={s2/s:.3f}, r={r:+.4f}, reflected power {r*r*100:.2f} %, transmission loss {-10*math.log10(1-r*r):.3f} dB")
    P("B6  neutral section at 300 K as a line (TL speed with the thermal Drude weight; tau is the unknown):")
    mu_a = mu_of_n(N_OP, T)
    s_a = speed_tl(mu_a, T, Ct)
    s_n = speed_tl(0.0, T, Ct)
    P(f"    TL speed active {s_a:.3e} m/s (Eq. (1) gives {s:.3e}); neutral {s_n:.3e} m/s; impedance ratio Z_n/Z_a = {s_a/s_n:.3f}")
    for tn in (1.0e-12, 0.3e-12, 0.1e-12, 0.05e-12):
        P(f"    tau_neutral={tn*1e12:5.2f} ps: w*tau={2*math.pi*F0*tn:5.2f}, loss {loss_dB_per_length(F0, s_n, tn)*1e-6:7.2f} dB/um, "
          f"288 nm costs {loss_dB_per_length(F0, s_n, tn)*288e-9:6.2f} dB")
    P()
    P("=== C. Material ladder at n = 1e12 cm^-2 ===")
    for T in (T300, TCAP):
        P(f"  T = {T:.0f} K")
        for key, label, mob, tau in ladder(N_OP, T):
            Q = 2 * math.pi * F0 * tau
            Lq = s / (4 * F0)
            thr = ds_threshold_exact(s, Lq, tau)
            P(f"  {key}: tau={tau*1e12:6.3f} ps  mobility={mob:9.0f} cm^2/Vs  Q(1 THz)={Q:5.2f}  "
              f"loss/cell(576 nm)={loss_dB_per_length(F0, s, tau)*576e-9:6.2f} dB  M_th(Eq.3)={ds_threshold_small_M(F0, tau):6.3f}  "
              f"exact Eq.(2) root={'none below Mach 1' if thr is None else '%.3f' % thr}   [{label}]")
    P(f"  rho_acoustic(300 K, D_A=18 eV) = {rho_acoustic(300.0):.1f} Ohm per square")
    P()
    P("=== D. Energy and noise yardsticks (cell 576 nm x 1.7 um, top gate 10 nm) ===")
    area = 576e-9 * CELL_W
    for a in (KNEE[0], KNEE[1], ONE_LEVEL, 0.10):
        E = pulse_energy_travelling(a, N_OP, Ct, area)
        P(f"D1  travelling wave of relative amplitude {a:.4f} filling one cell: {E*1e18:.4f} aJ = {quanta(E):.0f} quanta of 1 THz")
    for x, d in ((0.20, 10e-9), (0.20, 5e-9), (0.20, 2e-9), (1.0, 10e-9), (1.0, 5e-9)):
        Eg = gate_charge_energy(x, N_OP, cap(d), area)
        P(f"D2  gate energy to shift the whole cell's density by {x*100:.0f} % through {d*1e9:.0f} nm hBN: {Eg*1e18:.2f} aJ "
          f"= {quanta(Eg):.0f} quanta; charge {x*N_OP*area:.0f} electrons; voltage {x*N_OP*e/cap(d)*1e3:.1f} mV")
    for d in (10e-9, 5e-9, 2e-9):
        Cg = cap(d) * area
        P(f"D3  kT/C noise on one cell-sized gate segment, {d*1e9:.0f} nm hBN: C = {Cg*1e15:.2f} fF, "
          f"sqrt(kT/C) = {kTC_noise_voltage(Cg, 300.0)*1e3:.3f} mV at 300 K = {kTC_noise_voltage(Cg, 300.0)*cap(d)/e/N_OP*100:.3f} % of 1e12 cm^-2")
    P(f"D4  photon energy at 1 THz = {h_planck*F0/e*1e3:.3f} meV; kT(300 K) = {kB*300/e*1e3:.2f} meV; kT(353 K) = {kB*353/e*1e3:.2f} meV")
