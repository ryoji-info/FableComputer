# -*- coding: utf-8 -*-
"""VA: copy of study/vg/vg_cell.py (VB's closed forms for the 2/2/2 stack) with these changes only:
 - imports va_c_core / va_h_core (VA's copies) instead of vg_*;
 - added spec_single(): package D's single-layer control cell = the same closed form with T1's capacitance set to 0
   (S gates on 2 nm below, back gate 2 + 2 nm below, no top gate); returns the same kind of spec (pump 'L-R', 10-nm edges).
The 2/2/2 spec() is unchanged."""
import sys, os, math, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "ref"))
import sbg_ref as R
N0 = R.N_OP
S0 = R.speed_eq1(N0, R.cap(10e-9))
C_S = R.cap(2e-9) + R.cap(2e-9)          # T1 at 2 nm above, S at 2 nm below
C_G = R.cap(2e-9) + R.cap(4e-9)          # T1 at 2 nm above, BG at 2 + 2 nm below (S metal not counted)
s_S = R.speed_eq1(N0, C_S); s_G = R.speed_eq1(N0, C_G)
K_S = (s_S / S0) ** 2; K_G = (s_G / S0) ** 2
# single layer (no T1): S at 2 nm below; over the gap the back gate at 2 + 2 nm below
C_S1 = R.cap(2e-9); C_G1 = R.cap(4e-9)
K_S1 = (R.speed_eq1(N0, C_S1) / S0) ** 2; K_G1 = (R.speed_eq1(N0, C_G1) / S0) ** 2
PROP = (219.5, 137.6, 219.5)
L_NM = 576.62
EDGE_SHARP = 1e-4                         # nm: tanh width of the K steps -> sharp on every grid used


def fund(st):
    import va_c_core as cc
    return cc.fund_tm([(l / L_NM, k, 1.0) for (l, k) in st])


def lengths(KS=None, KG=None):
    KS = K_S if KS is None else KS; KG = K_G if KG is None else KG
    f = fund([(PROP[0], KS), (PROP[1], KG), (PROP[2], KS)])
    lam = f / 0.247350
    return [p * lam for p in PROP], lam


def spec(pedge=10.0, edge_nm=EDGE_SHARP):
    import va_h_core as hc
    ls, lam = lengths()
    st = [(ls[0], 1.0, K_S), (ls[1], 1.0, K_G), (ls[2], 1.0, K_S)]
    pump = [(None, ls[0], 1.0), (ls[0] + ls[1], None, -1.0)]      # the two S stretches in antiphase (H's 'L-R')
    sp = hc.pcell(st, pump, pedge, edge_nm=edge_nm, dtrule="loc", name="vb222|L-R|pedge%g" % pedge)
    sp["lam"] = lam
    return sp


def spec_single(pedge=10.0, edge_nm=EDGE_SHARP):
    """single-layer control (T1 capacitance zero in the closed form)."""
    import va_h_core as hc
    ls, lam = lengths(K_S1, K_G1)
    st = [(ls[0], 1.0, K_S1), (ls[1], 1.0, K_G1), (ls[2], 1.0, K_S1)]
    pump = [(None, ls[0], 1.0), (ls[0] + ls[1], None, -1.0)]
    sp = hc.pcell(st, pump, pedge, edge_nm=edge_nm, dtrule="loc", name="va_single|L-R|pedge%g" % pedge)
    sp["lam"] = lam
    return sp


if __name__ == "__main__":
    ls, lam = lengths()
    l1, lam1 = lengths(K_S1, K_G1)
    o = dict(K_S=K_S, K_G=K_G, lam=lam, len_nm=ls, cell_nm=sum(ls),
             single=dict(K_S=K_S1, K_G=K_G1, lam=lam1, len_nm=l1, cell_nm=sum(l1),
                         fund_check=fund([(l1[0], K_S1), (l1[1], K_G1), (l1[2], K_S1)])))
    print(json.dumps(o, indent=1))
    json.dump(o, open(os.path.join(HERE, "va_item0_cells.json"), "w"), indent=1)
