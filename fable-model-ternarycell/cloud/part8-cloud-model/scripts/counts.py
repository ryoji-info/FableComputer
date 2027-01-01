# -*- coding: utf-8 -*-
"""counts.py: arithmetic of the first design of the ternary unit.  Every input is named with its source; everything printed is my arithmetic on them."""
import math
from statistics import NormalDist

Q = lambda f: 1 - NormalDist().cdf(f)

# --- inputs -------------------------------------------------------------------------------------------------------
# Part III, Table T4 (external there: Bonsai 2 27B card and configuration; Bonsai 2.5's card gives the same parameter counts and "the Bonsai 2 format, unchanged")
MATS = [("GDN attn_qkv", 10240, 5120, 48), ("GDN attn_gate", 6144, 5120, 48), ("GDN ssm_out", 5120, 6144, 48), ("Attn q+gate", 12288, 5120, 16), ("Attn k", 1024, 5120, 16), ("Attn v", 1024, 5120, 16),
        ("Attn o", 5120, 6144, 16), ("FFN gate", 17408, 5120, 64), ("FFN up", 17408, 5120, 64), ("FFN down", 5120, 17408, 64), ("LM head", 248320, 5120, 1)]
W_STREAM_GB, GDN_GB, KV32_GB = 5.669, 0.314, 2.147              # Part III 3.2: weights streamed per token (PTQ1_0), GDN state read + write, FP16 KV cache at 32 k
HBM_PJ_BIT = 4.0                                                # Part III 4.5 (its ref. [19]): about 4 pJ per bit read from HBM
LANE_FJ_MAC = (29.0, 39.0)                                      # Part III 4.5: fJ per MAC of its lane at 300 K
SNRQ_DB = 42.5                                                  # Part III 5.1: Q8_0 yardstick
# Part VII
ARM_L, ARM_W, GAP = 0.585, 0.686, 0.200                         # um: sheet as to be built (Table 3), space between arms in the drawing (3.5)
P_ARM = {0.85: (17e-6, 25e-6), 0.40: (24e-6, 45e-6)}            # W per strip-read arm while the clock is on, bit 0 to bit 1 (11.2, kinetic check)
E_HA = {0.85: 0.81e-15, 0.40: 1.13e-15}                         # J per operation of a half adder = two arms, one slot (11.4)
F2HOT = {0.85: 24.0, 0.40: 16.0}                                # F of two hot arms against their own noise alone, three levels (11.3)
STAGE_PJ = (22.0, 38.0)                                         # pJ per decision of a stage from published parts, about 1 W (9.5)
T_ON, SLOT = 11.59e-12, 14.49e-12                               # s (4.3)
SRC_MW = 2.0                                                    # published diode multiplier at 1 THz (Table 15)
Q_INNER_FC = 1.25                                               # fC that a bit change moves onto the inner S gate (11.2)

# --- the workload ---------------------------------------------------------------------------------------------------
macs = sum(o * i * n for _, o, i, n in MATS)
ins = sum(i * n for _, o, i, n in MATS)
outs = sum(o * n for _, o, i, n in MATS)
groups = macs // 128
print("ternary MACs per token = weights that need a cell: %d (Part III: 25,598,361,600)" % macs)
print("input values per token (one vector per matrix use): %d; output values: %d; weight groups of 128: %d" % (ins, outs, groups))

# --- the cell and the array -------------------------------------------------------------------------------------------
cells = macs
arms = 2 * cells
a_sheet = arms * ARM_L * ARM_W * 1e-8                           # cm2
a_gap = arms * ARM_L * (ARM_W + GAP) * 1e-8
print("cells %.3g, arms %.3g; sheet alone %.0f cm2, with 200 nm between arms %.0f cm2 (a 300-mm wafer has 707 cm2)" % (cells, arms, a_sheet, a_gap))
print("held gate nodes, two per cell (the two inner S gates): %.3g = %.2f bits per weight against 1.76 in the file" % (2 * cells, 2.0))
print("charge that tells +1 from -1: %.2f fC on one inner gate = %.0f electrons (Part VII 11.2)" % (Q_INNER_FC, Q_INNER_FC * 1e-15 / 1.602e-19))

# --- how many cells one read can count ----------------------------------------------------------------------------------
print("\nexact count of K cells on one read (2K hot arms, their own noise only, ideal reader, equal arms): F = F2 / sqrt(K)")
print("needed: lane error power <= Q8_0's (Part III's rule).  A row off by one in bit plane m costs 4^m; 8 planes: 21845 per unit of error rate; a dot product of 5,120 has 5120/K rows")
for K in (1, 2, 4, 8, 16, 32, 64, 128):
    pe_max = (5120 * (2 / 3) / 12) / ((5120 / K) * 21845)       # error power of Q8_0 per dot product (2/3 of the weights nonzero, 1/12 per rounding) over that of one wrong row per plane
    fmin = NormalDist().inv_cdf(1 - pe_max / 2)
    s = "  K %3d: levels %3d, F needed %.2f;" % (K, 2 * K + 1, fmin)
    for ps in (0.85, 0.40):
        F = F2HOT[ps] / math.sqrt(K)
        s += "  %.2f ps: F %.1f, wrong reads %.1e (%s)" % (ps, F, 2 * Q(F), "passes" if F >= fmin else "fails")
    print(s)

# --- analogue variants -------------------------------------------------------------------------------------------------
print("\nanalogue variants, arms' own noise only (noise of one cell = step / (2 F2)):")
arms_rms2 = 10 ** (SNRQ_DB / 10) / 12                             # activation power in LSB^2 that gives Q8_0 its 42.5 dB
x_rms = math.sqrt(arms_rms2) / 127
print("  activation rms that goes with 42.5 dB: %.1f LSB = %.2f of full scale" % (math.sqrt(arms_rms2), x_rms))
for ps in (0.85, 0.40):
    sig_cell = 1 / (2 * F2HOT[ps])                              # in steps
    snr_bip = x_rms * math.sqrt(2 / 3) / sig_cell               # input as a signed size of the clock, sum not rounded; per product, independent of K
    snr_uni = 0.5 * snr_bip                                     # clock sizes from 0 to 1 only (offset coding)
    snr_planes = math.sqrt(arms_rms2 * 2 / 3) / (sig_cell * math.sqrt(21845))   # bit planes, sums not rounded
    print("  %.2f ps: sum of a group not rounded: %.1f dB (signed clock), %.1f dB (clock 0 to 1), %.1f dB (8 bit planes); Part III's yardstick %.1f dB" % (
        ps, 20 * math.log10(snr_bip), 20 * math.log10(snr_uni), 20 * math.log10(snr_planes), SNRQ_DB))
    print("           two bits per input and slot (four clock sizes, step a third): F of K cells = %.1f / sqrt(K): K = 1: %.1f, K = 2: %.1f, K = 4: %.1f" % (F2HOT[ps] / 3, F2HOT[ps] / 3, F2HOT[ps] / 3 / math.sqrt(2), F2HOT[ps] / 6))

# --- energy and traffic per token ----------------------------------------------------------------------------------------
print("\nper token:")
for ps in (0.85, 0.40):
    e_arms = cells * 8 * 0.5 * E_HA[ps]                         # 8 bit planes, half of the input bits are 1 (assumed), a cell with its clock on takes what a half adder takes
    print("  %.2f ps: clock energy of the arms %.2f mJ (8 planes, half of the bits 1; Part III's lanes: %.2f to %.2f J at %g to %g fJ per MAC)" % (ps, e_arms * 1e3, macs * LANE_FJ_MAC[0] * 1e-15, macs * LANE_FJ_MAC[1] * 1e-15, *LANE_FJ_MAC))
for K in (1, 16, 128):
    reads = macs / K * 8
    print("  reads at K = %3d: %.3g per token; at %g to %g pJ per decision (Part VII's stage of published parts): %.3g to %.3g J" % (K, reads, *STAGE_PJ, reads * STAGE_PJ[0] * 1e-12, reads * STAGE_PJ[1] * 1e-12))
print("  reading the weights from HBM today: %.2f J (Part III 4.5)" % (W_STREAM_GB * 8e9 * HBM_PJ_BIT * 1e-12))
print("  memory traffic at 32 k: %.2f GB with streamed weights, %.2f GB with weights in the cells (KV cache and GDN state stay); weights alone %.3f GB to 0" % (W_STREAM_GB + GDN_GB + KV32_GB, GDN_GB + KV32_GB, W_STREAM_GB))
print("  into the array: %.1f MB of activations (8 bits each); out: %.2f GB if the %d group sums go to the host with 16 bits each, plus %.2f GB of FP16 group scales; %.1f MB if scaled and added beside the array (16 bits per output)" % (
    ins / 1e6, groups * 2 / 1e9, groups, groups * 2 / 1e9, outs * 2 / 1e6))

# --- the clock ---------------------------------------------------------------------------------------------------------
print("\nthe clock:")
for ps in (0.85, 0.40):
    pc = sum(P_ARM[ps])                                          # a cell with weight +1 or -1: one arm at each bit
    print("  %.2f ps: one cell with its clock on takes %.0f uW; one line of 16 cells %.2f mW; a tile of 16 x 16 cells %.1f mW; a 2-mW source feeds %.0f cells with no loss and no margin" % (ps, pc * 1e6, 16 * pc * 1e3, 256 * pc * 1e3, SRC_MW * 1e-3 / pc))
    print("           FFN gate matrix (17,408 x 5,120) all at once: %.1f kW of 1 THz while on" % (17408 * 5120 * pc * 1e-3))
print("  tiles of 16 x 16 cells for Bonsai 2.5: %.3g; rows of 16 (readers if every row has its own): %.3g" % (cells / 256, cells / 16))
