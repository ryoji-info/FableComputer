# fc5_data.py - every number that the new figures F9, F10 and F11 show, with its source.
# TAB = the large-batch tables (all_tables.json, read from the study's stored outputs with the study's own table reader);
#   "job" names the job in that file; check_data.py compares every TAB number here with that file.
# Numbers marked BY HAND are not in all_tables.json and were checked by hand against the files named (see FIGURES.md).
# Percentages are margins to the velocity ceiling: 100 x (1 - largest fluid speed / 0.429).

ONSET_DUAL = 0.1481        # first code's onset, 2/2/2 (BY HAND: stage15-ha-report.txt, HA-3 table "viscous pump onset, MC159"; ha_jobs.py ONSET)
ONSET_SINGLE = 0.1283      # first code's onset, single layer inf/2/2 (BY HAND: stage15-ha-report.txt, same table)

# ---------------------------------------------------------------- F9: the depth scan (manuscript Table B5; NOTES_FOR_FIGURES 6)
# TAB key 'ha1', jobs r11_scan_x<xo>_f0; rows 'none' (1 row, 16 slots) and 'thermal 0.0038' (16 rows, 256 slots); grid MC99.
# per depth: (xo, p, margin no noise %, margin thermal %, wrong SUM gate, f1, f2 of 256 thermal, wrong CARRY gate, f2 thermal, n)
SCAN = [
    (0.800, 0.118480, 20.7, 19.7, 2, 23, 25, 0, 0, 256),
    (0.825, 0.122182, 19.3, 18.3, 0, 4, 11, 0, 0, 256),
    (0.850, 0.125885, 18.0, 16.3, 0, 6, 10, 0, 0, 256),
    (0.875, 0.129588, 16.2, 14.9, 0, 2, 10, 0, 0, 256),
    (0.900, 0.133290, 14.3, 12.8, 0, 0, 0, 0, 0, 256),
    (0.925, 0.136993, 12.5, 11.4, 0, 0, 0, 0, 0, 256),
    (0.950, 0.140695, 10.8, 9.2, 0, 0, 0, 0, 0, 256),
    (0.975, 0.144398, 9.1, 7.8, 0, 0, 0, 0, 0, 256),
    (1.000, 0.148100, 7.5, 6.5, 0, 0, 0, 0, 0, 256),
    (1.025, 0.151803, 6.0, 4.8, 0, 0, 0, 0, 0, 256),
    (1.050, 0.155505, 4.5, 3.5, 0, 0, 0, 0, 0, 256),
    (1.075, 0.159208, 3.0, 2.0, 0, 0, 0, 0, 0, 256),
    (1.100, 0.162910, 1.6, 0.6, 0, 0, 0, 0, 0, 256),
]
SCAN_NONOISE_WRONG = 0     # every SUM and CARRY right without noise at every depth (TAB, the 'none' rows: all counts 0)
WINDOW = (0.90, 1.05)      # working window read by the study (REPORT 25.4 point 2; manuscript 5.5) - a reading, not a number of a run
HEADLINE_XO, HEADLINE_P = 0.95, 0.140695   # headline depth (ha_jobs.py PX[0.95])

# ---------------------------------------------------------------- F11: dual stacking against a single layer (manuscript Table 5)
# cell lengths, nm, at 1 THz (BY HAND: study/ha/cc_cells.json "2/2/2" and "inf/2/2", len_1thz_nm, cell_1thz_nm)
CELL_DUAL_NM = (109.967, 68.936, 109.967)      # sum 288.869 -> 288.9
CELL_SINGLE_NM = (130.843, 82.023, 130.843)    # sum 343.709 -> 343.7
# margins with thermal noise at 0.85 / 0.90 / 0.95 x own onset, % ; wrong SUM after two followers ; slots
# dual: 0.85 and 0.95 from jobs r11_ha1_x0.85_f0_s64 and r11_ha1_x0.95_f0_s64 (64 rows, 1024 slots);
#       0.90 from the depth scan r11_scan_x0.900_f0 (16 rows, 256 slots)
# single: jobs r11_dual_sinf_x0.85/0.90/0.95_f0_s64 (cell sinf_2_2, 1024 slots each)
DUAL = [(0.85, 16.5, 34, 1024, 'r11_ha1_x0.85_f0_s64'),
        (0.90, 12.8, 0, 256, 'r11_scan_x0.900_f0'),
        (0.95, 9.1, 0, 1024, 'r11_ha1_x0.95_f0_s64')]
SINGLE = [(0.85, 5.9, 28, 1024, 'r11_dual_sinf_x0.85_f0_s64'),
          (0.90, 2.4, 8, 1024, 'r11_dual_sinf_x0.90_f0_s64'),
          (0.95, -1.2, 0, 1024, 'r11_dual_sinf_x0.95_f0_s64')]

# ---------------------------------------------------------------- F10 (a): the programmable gate (manuscript 6.1, Table B4)
# The strip is logic from the job file (ha_jobs.py pg_row, mode 'alt'): P = +1 in even slots, -1 in odd slots;
# inputs (a, b) = S4[(j // 2) % 4] with S4 = [(+1,+1), (+1,-1), (-1,+1), (-1,-1)]. G = MAJ(a, b, P).
PG_STRIP = []
_S4 = [(+1, +1), (+1, -1), (-1, +1), (-1, -1)]
for _j in range(8):
    _P = +1 if _j % 2 == 0 else -1
    _a, _b = _S4[(_j // 2) % 4]
    PG_STRIP.append((_j, _P > 0, _a > 0, _b > 0, (_a + _b + _P) > 0))
# counts (BY HAND, not in all_tables.json): first code large batch, job r11_pg_x0.95_s32 (REPORT 25.4 "Programmable gate";
# manuscript Table B4): 0 wrong of 512 per mode and noise level, first slots after a switch 0 of 480 / 0 of 96.
# second code, blind (stage16-va-report.txt item 4 and verdict table): 0 wrong of 128 thermal, 0 of 128 twice thermal.
PG_COUNTS = {'first_large': (0, 512), 'first_slots': ((0, 480), (0, 96)), 'second_thermal': (0, 128), 'second_twice': (0, 128)}

# ---------------------------------------------------------------- F10 (b): the accumulator (manuscript 6.2, Table B6)
# Circuit verified in ha_jobs.py ac_row and the 'r11x' block (see FIGURES.md); register cell pumped continuously at 0.155505.
ACC_PL = 0.1555            # register depth (ha_jobs.py r11x: pL = 0.155505)
ACC_P = 0.1407             # gated cells (px(0.95) = 0.140695)
ACC_LOSS_L = 8.5           # register -> AND, OR: round(10 + 20 log10(0.30 / 0.357), 1) = 8.5 dB (ha_jobs.py r11x)
ACC_LOSS_W = 4.0           # write link XOR -> register (ha_jobs.py r11x lW = 4.0)
# the 24-slot sequence of b (ha_jobs.py r11x 'tog'; +1 = TRUE asks for a toggle)
ACC_B = [-1, -1, +1, -1, +1, +1, -1, -1, -1, +1, -1, +1, -1, -1, +1, +1, -1, +1, -1, -1, -1, -1, +1, -1]
ACC_A0 = +1                # start value of the noise-free row (ha_jobs.py r11x mk(+1, tog, ...))
ACC_AFTER = []             # register value after each slot: a_{j+1} = a_j XOR b_j (arithmetic on the sequence)
_a = ACC_A0 > 0
for _bb in ACC_B:
    _a = _a != (_bb > 0)
    ACC_AFTER.append(_a)
# the reads a_0 .. a_23 (before each slot) must equal TAB acc 'ideal' of the noise-free toggle row: checked by check_data.py
ACC_READS = ''.join('+' if v else '-' for v in ([ACC_A0 > 0] + ACC_AFTER[:-1]))
# counts, TAB key 'acc', job r11_acc_x0.95_s32: (noise, pattern, wrong reads wi, reads n, wrong updates wt, updates nt)
ACC_COUNTS = [('thermal 0.0038', 'toggle', 0, 768, 0, 736),
              ('thermal 0.0038', 'hold', 0, 384, 0, 368),
              ('twice thermal 0.0076', 'toggle', 81, 768, 15, 736)]
