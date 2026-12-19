# Tables of the half-adder runs
Rebuilt by `tables/build_tables.py` from the stored results; do not edit by hand. First code: read by `ha/ha_tab.py` under the rules R1 to R8 of `ha/RUNLOG.txt` (fixed 18 December 2026, 01:07:13 UTC). Second code: summaries by `va/va_sum.py` of the stored `va/va_circ_*_tab.json` files, read under `va/READ_RULE.txt`. Every number is in-model (one-dimensional cell model, ideal links, clamps and pump). Counts, not rates. "f1", "f2": first and second follower; "fan-out branch loss" 10 dB = the headline (all links 10 dB), 13 dB = the split-loss variant (`f3b`: every gate input 13 dB; `f3`: the unbalanced first version, a circuit error of the study). The stored largest |u| is from t = 0; margin = 1 - largest |u| / 0.429.

## 1. First code, small runs (cloud processor, `ha/res`): the half adder
| grid | cell | depth x onset (p) | fan-out branch loss | noise | rows (seeds) | wrong CARRY: gate / f1 / f2 (of n) | wrong OR gate | wrong SUM: gate / f1 / f2 (of n) | largest abs(u) from t = 0 (cell) | margin to 0.429 | lowest right level (L1): CARRY gate; after 2 f; OR; SUM gate; after 2 f | mark |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| MC99 | s2_2_2 | 0.85 (0.1259) | 10 dB | none | 1 | 0 / 0 / 0 of 16 | 0 of 16 | 0 / 0 / 0 of 16 | 0.3520 (OR) | 18.0 % | 0.80; 0.62; 0.80; 0.33; 0.17 | COMPUTED, ha_engine MC99 |
| MC99 | s2_2_2 | 0.85 (0.1259) | 10 dB | thermal 0.0038 | 8 | 0 / 0 / 0 of 128 | 0 of 128 | 0 / 1 / 3 of 128 | 0.3568 (OR) | 16.8 % | 0.68; 0.48; 0.68; 0.05; 0.03 | COMPUTED, ha_engine MC99 |
| MC99 | s2_2_2 | 0.85 (0.1259) | 10 dB | twice thermal 0.0076 | 8 | 0 / 0 / 0 of 128 | 0 of 128 | 5 / 13 / 16 of 128 | 0.3598 (AND (CARRY gate)) | 16.1 % | 0.41; 0.37; 0.38; 0.07; 0.02 | COMPUTED, ha_engine MC99 |
| MC99 | s2_2_2 | 0.95 (0.1407) | 10 dB | none | 1 | 0 / 0 / 0 of 16 | 0 of 16 | 0 / 0 / 0 of 16 | 0.3828 (AND (CARRY gate)) | 10.8 % | 0.86; 0.76; 0.86; 0.57; 0.64 | COMPUTED, ha_engine MC99 |
| MC99 | s2_2_2 | 0.95 (0.1407) | 10 dB | thermal 0.0038 | 8 | 0 / 0 / 0 of 128 | 0 of 128 | 0 / 0 / 0 of 128 | 0.3879 (AND (CARRY gate)) | 9.6 % | 0.76; 0.69; 0.74; 0.26; 0.10 | COMPUTED, ha_engine MC99 |
| MC99 | s2_2_2 | 0.95 (0.1407) | 10 dB | twice thermal 0.0076 | 8 | 0 / 0 / 0 of 128 | 0 of 128 | 0 / 2 / 2 of 128 | 0.3958 (AND (CARRY gate)) | 7.8 % | 0.59; 0.57; 0.69; 0.09; 0.15 | COMPUTED, ha_engine MC99 |
| MC99 | s2_2_2 | 1.05 (0.1555) | 10 dB | none | 1 | 0 / 0 / 0 of 16 | 0 of 16 | 0 / 0 / 0 of 16 | 0.4098 (OR) | 4.5 % | 0.90; 0.82; 0.90; 0.73; 0.78 | COMPUTED, ha_engine MC99 |
| MC99 | s2_2_2 | 1.05 (0.1555) | 10 dB | thermal 0.0038 | 8 | 0 / 0 / 0 of 128 | 0 of 128 | 0 / 0 / 0 of 128 | 0.4142 (OR) | 3.5 % | 0.81; 0.74; 0.80; 0.57; 0.66 | COMPUTED, ha_engine MC99 |
| MC99 | s2_2_2 | 1.05 (0.1555) | 10 dB | twice thermal 0.0076 | 8 | 0 / 0 / 0 of 128 | 0 of 128 | 0 / 1 / 1 of 128 | 0.4175 (OR) | 2.7 % | 0.72; 0.72; 0.70; 0.23; 0.51 | COMPUTED, ha_engine MC99 |
| MC99 | s2_2_2 | 0.95 (0.1407) | 10 dB | none | 1 | 0 / 0 / 0 of 16 | 0 of 16 | 0 / 0 / 0 of 16 | 0.3828 (AND (CARRY gate)) | 10.8 % | 0.86; 0.76; 0.86; 0.57; 0.64 | COMPUTED, ha_engine MC99 |
| MC99 | s2_2_2 | 0.95 (0.1407) | 10 dB | thermal 0.0038 | 12 | 0 / 0 / 0 of 192 | 0 of 192 | 0 / 0 / 0 of 192 | 0.3891 (OR) | 9.3 % | 0.75; 0.64; 0.76; 0.29; 0.11 | COMPUTED, ha_engine MC99 |
| MC99 | s2_2_2 | 0.95 (0.1407) | 10 dB | twice thermal 0.0076 | 12 | 0 / 0 / 0 of 192 | 0 of 192 | 2 / 6 / 5 of 192 | 0.3928 (AND (CARRY gate)) | 8.4 % | 0.69; 0.56; 0.63; 0.15; 0.04 | COMPUTED, ha_engine MC99 |
| MC99 | s2_2_2 | 1.05 (0.1555) | 10 dB | none | 1 | 0 / 0 / 0 of 16 | 0 of 16 | 0 / 0 / 0 of 16 | 0.4098 (OR) | 4.5 % | 0.90; 0.82; 0.90; 0.73; 0.78 | COMPUTED, ha_engine MC99 |
| MC99 | s2_2_2 | 1.05 (0.1555) | 10 dB | thermal 0.0038 | 12 | 0 / 0 / 0 of 192 | 0 of 192 | 0 / 0 / 0 of 192 | 0.4148 (AND (CARRY gate)) | 3.3 % | 0.80; 0.77; 0.81; 0.60; 0.67 | COMPUTED, ha_engine MC99 |
| MC99 | s2_2_2 | 1.05 (0.1555) | 10 dB | twice thermal 0.0076 | 12 | 0 / 0 / 0 of 192 | 0 of 192 | 0 / 0 / 0 of 192 | 0.4192 (AND (CARRY gate)) | 2.3 % | 0.69; 0.67; 0.68; 0.31; 0.27 | COMPUTED, ha_engine MC99 |
| MC159 | s2_2_2 | 0.95 (0.1407) | 10 dB | none | 1 | 0 / 0 / 0 of 16 | 0 of 16 | 0 / 0 / 0 of 16 | 0.3851 (OR) | 10.2 % | 0.87; 0.77; 0.87; 0.59; 0.66 | COMPUTED, ha_engine MC159 |
| MC159 | s2_2_2 | 0.95 (0.1407) | 10 dB | thermal 0.0038 | 2 | 0 / 0 / 0 of 32 | 0 of 32 | 0 / 0 / 0 of 32 | 0.3886 (AND (CARRY gate)) | 9.4 % | 0.77; 0.71; 0.80; 0.44; 0.64 | COMPUTED, ha_engine MC159 |
| MC159 | s2_2_2 | 0.95 (0.1407) | 10 dB | twice thermal 0.0076 | 2 | 0 / 0 / 0 of 32 | 0 of 32 | 1 / 2 / 2 of 32 | 0.3908 (AND (CARRY gate)) | 8.9 % | 0.74; 0.61; 0.61; 0.03; 0.21 | COMPUTED, ha_engine MC159 |
| MC99 | s2_2_2 | 0.95 (0.1407) | 13 dB | none | 1 | 0 / 0 / 0 of 16 | 0 of 16 | 1 / 2 / 3 of 16 | 0.3716 (OR) | 13.4 % | 0.51; 0.67; 0.53; 0.05; 0.00 | COMPUTED, ha_engine MC99 |
| MC99 | s2_2_2 | 0.95 (0.1407) | 13 dB | thermal 0.0038 | 8 | 0 / 0 / 0 of 128 | 0 of 128 | 9 / 23 / 27 of 128 | 0.3761 (OR) | 12.3 % | 0.31; 0.33; 0.39; 0.01; 0.16 | COMPUTED, ha_engine MC99 |
| MC99 | s2_2_2 | 0.95 (0.1407) | 13 dB | twice thermal 0.0076 | 8 | 1 / 1 / 1 of 128 | 0 of 128 | 13 / 20 / 23 of 128 | 0.3818 (OR) | 11.0 % | 0.28; 0.01; 0.23; 0.04; 0.05 | COMPUTED, ha_engine MC99 |
| MC99 | s2_2_2 | 0.85 (0.1259) | 13 dB | none | 1 | 0 / 0 / 0 of 16 | 0 of 16 | 0 / 0 / 0 of 16 | 0.3416 (OR) | 20.4 % | 0.64; 0.46; 0.65; 0.25; 0.16 | COMPUTED, ha_engine MC99 |
| MC99 | s2_2_2 | 0.85 (0.1259) | 13 dB | thermal 0.0038 | 8 | 0 / 0 / 0 of 128 | 0 of 128 | 0 / 5 / 6 of 128 | 0.3447 (OR) | 19.6 % | 0.45; 0.25; 0.45; 0.03; 0.00 | COMPUTED, ha_engine MC99 |
| MC99 | s2_2_2 | 0.85 (0.1259) | 13 dB | twice thermal 0.0076 | 8 | 0 / 0 / 2 of 128 | 0 of 128 | 20 / 35 / 34 of 128 | 0.3500 (OR) | 18.4 % | 0.31; 0.03; 0.27; 0.02; 0.01 | COMPUTED, ha_engine MC99 |
| MC99 | s2_2_2 | 0.95 (0.1407) | 13 dB | none | 1 | 0 / 0 / 0 of 16 | 0 of 16 | 0 / 0 / 0 of 16 | 0.3662 (OR) | 14.6 % | 0.75; 0.74; 0.76; 0.44; 0.61 | COMPUTED, ha_engine MC99 |
| MC99 | s2_2_2 | 0.95 (0.1407) | 13 dB | thermal 0.0038 | 8 | 0 / 0 / 0 of 128 | 0 of 128 | 0 / 0 / 0 of 128 | 0.3713 (AND (CARRY gate)) | 13.5 % | 0.62; 0.62; 0.63; 0.23; 0.21 | COMPUTED, ha_engine MC99 |
| MC99 | s2_2_2 | 0.95 (0.1407) | 13 dB | twice thermal 0.0076 | 8 | 0 / 0 / 0 of 128 | 0 of 128 | 2 / 6 / 10 of 128 | 0.3761 (AND (CARRY gate)) | 12.3 % | 0.46; 0.41; 0.53; 0.09; 0.03 | COMPUTED, ha_engine MC99 |
| MC99 | s2_2_2 | 1.05 (0.1555) | 13 dB | none | 1 | 0 / 0 / 0 of 16 | 0 of 16 | 0 / 0 / 0 of 16 | 0.3908 (OR) | 8.9 % | 0.82; 0.83; 0.82; 0.63; 0.81 | COMPUTED, ha_engine MC99 |
| MC99 | s2_2_2 | 1.05 (0.1555) | 13 dB | thermal 0.0038 | 8 | 0 / 0 / 0 of 128 | 0 of 128 | 0 / 0 / 0 of 128 | 0.3960 (AND (CARRY gate)) | 7.7 % | 0.76; 0.75; 0.73; 0.53; 0.68 | COMPUTED, ha_engine MC99 |
| MC99 | s2_2_2 | 1.05 (0.1555) | 13 dB | twice thermal 0.0076 | 8 | 0 / 0 / 0 of 128 | 0 of 128 | 0 / 1 / 1 of 128 | 0.3962 (OR) | 7.6 % | 0.57; 0.64; 0.60; 0.17; 0.55 | COMPUTED, ha_engine MC99 |
| MC99 | s2_2_2 | 1.05 (0.1555) | 13 dB | none | 1 | 0 / 0 / 0 of 16 | 0 of 16 | 0 / 0 / 0 of 16 | 0.3908 (OR) | 8.9 % | 0.82; 0.83; 0.82; 0.63; 0.81 | COMPUTED, ha_engine MC99 |
| MC99 | s2_2_2 | 1.05 (0.1555) | 13 dB | thermal 0.0038 | 12 | 0 / 0 / 0 of 192 | 0 of 192 | 0 / 0 / 0 of 192 | 0.3942 (OR) | 8.1 % | 0.71; 0.75; 0.72; 0.45; 0.70 | COMPUTED, ha_engine MC99 |
| MC99 | s2_2_2 | 1.05 (0.1555) | 13 dB | twice thermal 0.0076 | 12 | 0 / 0 / 0 of 192 | 0 of 192 | 0 / 3 / 4 of 192 | 0.3995 (AND (CARRY gate)) | 6.9 % | 0.56; 0.59; 0.59; 0.13; 0.37 | COMPUTED, ha_engine MC99 |
| MC99 | sinf_2_2 | 0.85 (0.1091) | 10 dB | none | 1 | 0 / 0 / 0 of 16 | 0 of 16 | 0 / 0 / 0 of 16 | 0.3962 (AND (CARRY gate)) | 7.6 % | 0.78; 0.63; 0.79; 0.36; 0.20 | COMPUTED, ha_engine MC99 |
| MC99 | sinf_2_2 | 0.85 (0.1091) | 10 dB | thermal 0.0038 | 8 | 0 / 0 / 0 of 128 | 0 of 128 | 0 / 0 / 2 of 128 | 0.4008 (OR) | 6.6 % | 0.69; 0.44; 0.65; 0.18; 0.01 | COMPUTED, ha_engine MC99 |
| MC99 | sinf_2_2 | 0.85 (0.1091) | 10 dB | twice thermal 0.0076 | 8 | 0 / 0 / 0 of 128 | 0 of 128 | 6 / 12 / 17 of 128 | 0.4058 (AND (CARRY gate)) | 5.4 % | 0.49; 0.03; 0.25; 0.06; 0.02 | COMPUTED, ha_engine MC99 |
| MC99 | sinf_2_2 | 0.9 (0.1155) | 10 dB | none | 1 | 0 / 0 / 0 of 16 | 0 of 16 | 0 / 0 / 0 of 16 | 0.4121 (OR) | 3.9 % | 0.82; 0.70; 0.82; 0.47; 0.43 | COMPUTED, ha_engine MC99 |
| MC99 | sinf_2_2 | 0.9 (0.1155) | 10 dB | thermal 0.0038 | 8 | 0 / 0 / 0 of 128 | 0 of 128 | 0 / 0 / 1 of 128 | 0.4176 (AND (CARRY gate)) | 2.7 % | 0.73; 0.60; 0.71; 0.25; 0.01 | COMPUTED, ha_engine MC99 |
| MC99 | sinf_2_2 | 0.9 (0.1155) | 10 dB | twice thermal 0.0076 | 8 | 0 / 0 / 0 of 128 | 0 of 128 | 2 / 5 / 7 of 128 | 0.4207 (OR) | 1.9 % | 0.61; 0.35; 0.53; 0.03; 0.02 | COMPUTED, ha_engine MC99 |
| MC99 | sinf_2_2 | 0.95 (0.1219) | 10 dB | none | 1 | 0 / 0 / 0 of 16 | 0 of 16 | 0 / 0 / 0 of 16 | 0.4269 (OR) | 0.5 % | 0.84; 0.75; 0.84; 0.56; 0.63 | COMPUTED, ha_engine MC99 |
| MC99 | sinf_2_2 | 0.95 (0.1219) | 10 dB | thermal 0.0038 | 8 | 0 / 0 / 0 of 128 | 0 of 128 | 0 / 0 / 0 of 128 | 0.4324 (AND (CARRY gate)) | -0.8 % | 0.75; 0.67; 0.74; 0.39; 0.41 | COMPUTED, ha_engine MC99 |
| MC99 | sinf_2_2 | 0.95 (0.1219) | 10 dB | twice thermal 0.0076 | 8 | 0 / 0 / 0 of 128 | 0 of 128 | 0 / 0 / 1 of 128 | 0.4347 (AND (CARRY gate)) | -1.3 % | 0.62; 0.45; 0.62; 0.08; 0.02 | COMPUTED, ha_engine MC99 |

## 2. First code, small runs: the programmable gate
pg_x0.95: theta1 -18.65 deg, L1 0.3567
| mode | noise | rows | wrong at gate / f1 / f2 (of n) | wrong in the first slot after a program switch (gate; of n) | wrong where AND and OR differ (gate; of n) | largest abs(u) | margin | lowest right level gate (L1) | mark |
|---|---|---|---|---|---|---|---|---|---|
| alt | none | 1 | 0 / 0 / 0 of 16 | 0 of 15 | 0 of 8 | 0.3828 | 10.8 % | 0.87 | COMPUTED, ha_engine MC99 |
| alt | thermal 0.0038 | 8 | 0 / 0 / 0 of 128 | 0 of 120 | 0 of 64 | 0.3872 | 9.7 % | 0.74 | COMPUTED, ha_engine MC99 |
| blk4 | none | 1 | 0 / 0 / 0 of 16 | 0 of 3 | 0 of 8 | 0.3828 | 10.8 % | 0.87 | COMPUTED, ha_engine MC99 |
| blk4 | thermal 0.0038 | 8 | 0 / 0 / 0 of 128 | 0 of 24 | 0 of 64 | 0.3873 | 9.7 % | 0.78 | COMPUTED, ha_engine MC99 |
pg2_x0.95: theta1 -18.65 deg, L1 0.3567
| mode | noise | rows | wrong at gate / f1 / f2 (of n) | wrong in the first slot after a program switch (gate; of n) | wrong where AND and OR differ (gate; of n) | largest abs(u) | margin | lowest right level gate (L1) | mark |
|---|---|---|---|---|---|---|---|---|---|
| alt | none | 1 | 0 / 0 / 0 of 16 | 0 of 15 | 0 of 8 | 0.3828 | 10.8 % | 0.87 | COMPUTED, ha_engine MC99 |
| alt | twice thermal 0.0076 | 8 | 0 / 0 / 0 of 128 | 0 of 120 | 0 of 64 | 0.3921 | 8.6 % | 0.51 | COMPUTED, ha_engine MC99 |
| blk4 | none | 1 | 0 / 0 / 0 of 16 | 0 of 3 | 0 of 8 | 0.3828 | 10.8 % | 0.87 | COMPUTED, ha_engine MC99 |
| blk4 | twice thermal 0.0076 | 8 | 0 / 0 / 0 of 128 | 0 of 24 | 0 of 64 | 0.3908 | 8.9 % | 0.66 | COMPUTED, ha_engine MC99 |

## 3. First code, small runs: the accumulator (all scans and runs; `ha_tab.acc2`)
In job `acc6_x0.95` the column "pump during write" carries the register-to-gate loss / 100 (a grouping key only; ha/RUNLOG.txt, 02:34:11).

acc0_x0.95: theta1 -18.63 deg, L1 0.3564
| latch depth (x onset) | pump during write (x hold depth) | write loss | noise | b pattern | rows | wrong a_k vs ideal (of n) | wrong updates a_{k+1} = a_k XOR b_k (of n) | wrong CARRY at C1 / SUM at S1, update slots (of n) | latch level min / max (ZL) | largest abs(u) (cell) | margin | mark |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.05 (0.1555) | 1 | 6 dB | none | toggle | 2 | 13 of 32 | 9 of 30 | 10 / 5 of 32 | 0.28 / 1.46 | 0.3885 (4) | 9.4 % | COMPUTED, ha_engine MC99 |
   read ++++++++++++++++  ideal ++++--+------++-
   read -------+++++++++  ideal ----++-++++++--+
| 1.05 (0.1555) | 1 | 10 dB | none | toggle | 2 | 14 of 32 | 9 of 30 | 1 / 4 of 32 | 0.10 / 1.38 | 0.3851 (4) | 10.2 % | COMPUTED, ha_engine MC99 |
   read ++++++++++++++++  ideal ++++--+------++-
   read ------++++++++++  ideal ----++-++++++--+
| 1.05 (0.1555) | 1 | 14 dB | none | toggle | 2 | 13 of 32 | 11 of 30 | 0 / 3 of 32 | 0.30 / 1.30 | 0.3807 (4) | 11.3 % | COMPUTED, ha_engine MC99 |
   read ++++++++++++++++  ideal ++++--+------++-
   read -----+++++++++++  ideal ----++-++++++--+
| 1.20 (0.1777) | 1 | 6 dB | none | toggle | 2 | 12 of 32 | 9 of 30 | 0 / 2 of 32 | 0.40 / 1.27 | 0.3993 (0) | 6.9 % | COMPUTED, ha_engine MC99 |
   read ++++++++++++++++  ideal ++++--+------++-
   read ----++++++++++++  ideal ----++-++++++--+
| 1.20 (0.1777) | 1 | 10 dB | none | toggle | 2 | 13 of 32 | 11 of 30 | 0 / 3 of 32 | 0.05 / 1.22 | 0.3899 (0) | 9.1 % | COMPUTED, ha_engine MC99 |
   read ++++++++++++++++  ideal ++++--+------++-
   read -----+++++++++++  ideal ----++-++++++--+
| 1.20 (0.1777) | 1 | 14 dB | none | toggle | 2 | 13 of 32 | 9 of 30 | 0 / 3 of 32 | 0.30 / 1.17 | 0.3864 (0) | 9.9 % | COMPUTED, ha_engine MC99 |
   read ++++++++++++++++  ideal ++++--+------++-
   read -------+++++++++  ideal ----++-++++++--+
acc2_x0.95: theta1 -18.65 deg, L1 0.3570
| latch depth (x onset) | pump during write (x hold depth) | write loss | noise | b pattern | rows | wrong a_k vs ideal (of n) | wrong updates a_{k+1} = a_k XOR b_k (of n) | wrong CARRY at C1 / SUM at S1, update slots (of n) | latch level min / max (ZL) | largest abs(u) (cell) | margin | mark |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.05 (0.1555) | 0.9048 | 6 dB | none | toggle | 2 | 9 of 24 | 7 of 22 | 5 / 9 of 24 | 0.41 / 1.01 | 0.3882 (5) | 9.5 % | COMPUTED, ha_engine MC99 |
   read ++++++++++++  ideal +++--+----++
   read ---+++++++++  ideal ---++-++++--
| 1.05 (0.1555) | 0.9048 | 10 dB | none | toggle | 2 | 10 of 24 | 9 of 22 | 0 / 11 of 24 | 0.13 / 0.99 | 0.3837 (5) | 10.6 % | COMPUTED, ha_engine MC99 |
   read ++++++++++++  ideal +++--+----++
   read --++++++++++  ideal ---++-++++--
| 1.05 (0.1555) | 0 | 6 dB | none | toggle | 2 | 11 of 24 | 9 of 22 | 7 / 5 of 24 | 1.02 / 2.24 | 0.3877 (5) | 9.6 % | COMPUTED, ha_engine MC99 |
   read ++++++++++++  ideal +++--+----++
   read -+++++++++++  ideal ---++-++++--
| 1.05 (0.1555) | 0 | 10 dB | none | toggle | 2 | 11 of 24 | 9 of 22 | 0 / 0 of 24 | 1.38 / 2.00 | 0.3827 (5) | 10.8 % | COMPUTED, ha_engine MC99 |
   read ++++++++++++  ideal +++--+----++
   read -+++++++++++  ideal ---++-++++--
| 1.20 (0.1777) | 0.7917 | 6 dB | none | toggle | 2 | 11 of 24 | 9 of 22 | 0 / 10 of 24 | 0.79 / 1.03 | 0.3900 (0) | 9.1 % | COMPUTED, ha_engine MC99 |
   read ++++++++++++  ideal +++--+----++
   read -+++++++++++  ideal ---++-++++--
| 1.20 (0.1777) | 0.7917 | 10 dB | none | toggle | 2 | 11 of 24 | 9 of 22 | 0 / 10 of 24 | 0.17 / 1.12 | 0.3865 (0) | 9.9 % | COMPUTED, ha_engine MC99 |
   read ++++++++++++  ideal +++--+----++
   read -+++++++++++  ideal ---++-++++--
| 1.20 (0.1777) | 0 | 6 dB | none | toggle | 2 | 11 of 24 | 9 of 22 | 0 / 6 of 24 | 1.37 / 2.01 | 0.3899 (0) | 9.1 % | COMPUTED, ha_engine MC99 |
   read ++++++++++++  ideal +++--+----++
   read -+++++++++++  ideal ---++-++++--
| 1.20 (0.1777) | 0 | 10 dB | none | toggle | 2 | 11 of 24 | 9 of 22 | 0 / 4 of 24 | 0.74 / 1.85 | 0.3865 (0) | 9.9 % | COMPUTED, ha_engine MC99 |
   read ++++++++++++  ideal +++--+----++
   read -+++++++++++  ideal ---++-++++--
acc3_x0.95: theta1 -18.65 deg, L1 0.3570
| latch depth (x onset) | pump during write (x hold depth) | write loss | noise | b pattern | rows | wrong a_k vs ideal (of n) | wrong updates a_{k+1} = a_k XOR b_k (of n) | wrong CARRY at C1 / SUM at S1, update slots (of n) | latch level min / max (ZL) | largest abs(u) (cell) | margin | mark |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.05 (0.1555) | 0 | 6 dB | none | toggle | 2 | 12 of 24 | 22 of 22 | 0 / 0 of 24 | 0.30 / 2.22 | 0.3922 (5) | 8.6 % | COMPUTED, ha_engine MC99 |
   read +-++---+-++-  ideal +++--+----++
   read -+--+++-+--+  ideal ---++-++++--
| 1.05 (0.1555) | 0 | 10 dB | none | toggle | 2 | 11 of 24 | 9 of 22 | 5 / 6 of 24 | 0.46 / 2.71 | 0.3879 (5) | 9.6 % | COMPUTED, ha_engine MC99 |
   read ++++++++++++  ideal +++--+----++
   read -+++++++++++  ideal ---++-++++--
| 1.05 (0.1555) | 0.9048 | 6 dB | none | toggle | 2 | 11 of 24 | 7 of 22 | 1 / 3 of 24 | 0.23 / 1.32 | 0.4139 (5) | 3.5 % | COMPUTED, ha_engine MC99 |
   read +--+-+----+-  ideal +++--+----++
   read ----------+-  ideal ---++-++++--
| 1.05 (0.1555) | 0.9048 | 10 dB | none | toggle | 2 | 11 of 24 | 9 of 22 | 0 / 3 of 24 | 0.10 / 0.98 | 0.4066 (5) | 5.2 % | COMPUTED, ha_engine MC99 |
   read +-----------  ideal +++--+----++
   read ------------  ideal ---++-++++--
| 1.20 (0.1777) | 0 | 6 dB | none | toggle | 2 | 13 of 24 | 11 of 22 | 5 / 9 of 24 | 0.01 / 2.49 | 0.3941 (0) | 8.1 % | COMPUTED, ha_engine MC99 |
   read +-++++++++++  ideal +++--+----++
   read -++-++++++++  ideal ---++-++++--
| 1.20 (0.1777) | 0 | 10 dB | none | toggle | 2 | 11 of 24 | 9 of 22 | 0 / 0 of 24 | 1.20 / 2.10 | 0.3887 (5) | 9.4 % | COMPUTED, ha_engine MC99 |
   read ++++++++++++  ideal +++--+----++
   read -+++++++++++  ideal ---++-++++--
| 1.20 (0.1777) | 0.7917 | 6 dB | none | toggle | 2 | 12 of 24 | 22 of 22 | 6 / 0 of 24 | 0.49 / 1.42 | 0.3959 (5) | 7.7 % | COMPUTED, ha_engine MC99 |
   read +-++---+-++-  ideal +++--+----++
   read -+--+++-+--+  ideal ---++-++++--
| 1.20 (0.1777) | 0.7917 | 10 dB | none | toggle | 2 | 11 of 24 | 9 of 22 | 5 / 8 of 24 | 0.30 / 1.99 | 0.3932 (5) | 8.4 % | COMPUTED, ha_engine MC99 |
   read ++++++++++++  ideal +++--+----++
   read -+++++++++++  ideal ---++-++++--
| 1.05 (0.1555) | 1 | 10 dB | none | toggle | 2 | 0 of 48 | 0 of 46 | 0 / 0 of 48 | 0.02 / 1.41 | 0.3880 (5) | 9.6 % | COMPUTED, ha_engine MC99 |
   read +++--+----++---+--+++++-  ideal +++--+----++---+--+++++-
   read ---++-++++--+++-++-----+  ideal ---++-++++--+++-++-----+
| 1.20 (0.1777) | 1 | 10 dB | none | toggle | 2 | 21 of 48 | 17 of 46 | 3 / 3 of 48 | 0.08 / 1.51 | 0.3902 (0) | 9.0 % | COMPUTED, ha_engine MC99 |
   read +++++++++++-+++++++----+  ideal +++--+----++---+--+++++-
   read ---++++++++-+++++++----+  ideal ---++-++++--+++-++-----+
acc4_x0.95: theta1 -18.61 deg, L1 0.3564
| latch depth (x onset) | pump during write (x hold depth) | write loss | noise | b pattern | rows | wrong a_k vs ideal (of n) | wrong updates a_{k+1} = a_k XOR b_k (of n) | wrong CARRY at C1 / SUM at S1, update slots (of n) | latch level min / max (ZL) | largest abs(u) (cell) | margin | mark |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.05 (0.1555) | 1 | 10 dB | none | toggle | 1 | 0 of 24 | 0 of 23 | 0 / 0 of 24 | 0.04 / 1.44 | 0.3880 (5) | 9.6 % | COMPUTED, ha_engine MC99 |
   read +++--+----++---+--+++++-  ideal +++--+----++---+--+++++-
| 1.05 (0.1555) | 1 | 10 dB | thermal 0.0038 | toggle | 8 | 30 of 192 | 21 of 184 | 4 / 10 of 192 | 0.01 / 1.52 | 0.3941 (5) | 8.1 % | COMPUTED, ha_engine MC99 |
   read ++++++++++--+++-++-----+  ideal +++--+----++---+--+++++-
   read ---++-++++--+++++++----+  ideal ---++-++++--+++-++-----+
| 1.05 (0.1555) | 1 | 10 dB | thermal 0.0038 | hold | 4 | 0 of 96 | 0 of 92 | 0 / 0 of 96 | 0.75 / 1.53 | 0.3900 (4) | 9.1 % | COMPUTED, ha_engine MC99 |
   read ++++++++++++++++++++++++  ideal ++++++++++++++++++++++++
   read ------------------------  ideal ------------------------
| 1.05 (0.1555) | 1 | 10 dB | twice thermal 0.0076 | toggle | 8 | 45 of 192 | 36 of 184 | 9 / 18 of 192 | 0.02 / 1.58 | 0.3953 (4) | 7.9 % | COMPUTED, ha_engine MC99 |
   read +++--+----++---+--+++++-  ideal +++--+----++---+--+++++-
   read ---+++++++--++++++++++++  ideal ---++-++++--+++-++-----+
| 1.05 (0.1555) | 1 | 10 dB | twice thermal 0.0076 | hold | 4 | 0 of 96 | 0 of 92 | 1 / 0 of 96 | 0.64 / 1.59 | 0.3982 (4) | 7.2 % | COMPUTED, ha_engine MC99 |
   read ++++++++++++++++++++++++  ideal ++++++++++++++++++++++++
   read ------------------------  ideal ------------------------
acc5_x0.95_hold96: theta1 -18.67 deg, L1 0.3567
| latch depth (x onset) | pump during write (x hold depth) | write loss | noise | b pattern | rows | wrong a_k vs ideal (of n) | wrong updates a_{k+1} = a_k XOR b_k (of n) | wrong CARRY at C1 / SUM at S1, update slots (of n) | latch level min / max (ZL) | largest abs(u) (cell) | margin | mark |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.05 (0.1555) | 1 | 10 dB | none | hold | 2 | 0 of 192 | 0 of 190 | 0 / 0 of 192 | 0.59 / 1.08 | 0.3852 (4) | 10.2 % | COMPUTED, ha_engine MC99 |
   read ++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++  ideal ++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++
   read ------------------------------------------------------------------------------------------------  ideal ------------------------------------------------------------------------------------------------
| 1.05 (0.1555) | 1 | 10 dB | thermal 0.0038 | hold | 4 | 0 of 384 | 0 of 380 | 0 / 0 of 384 | 0.54 / 1.14 | 0.3938 (4) | 8.2 % | COMPUTED, ha_engine MC99 |
   read ++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++  ideal ++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++
   read ------------------------------------------------------------------------------------------------  ideal ------------------------------------------------------------------------------------------------
| 1.05 (0.1555) | 1 | 10 dB | twice thermal 0.0076 | hold | 4 | 0 of 384 | 0 of 380 | 2 / 0 of 384 | 0.44 / 1.19 | 0.3978 (4) | 7.3 % | COMPUTED, ha_engine MC99 |
   read ++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++  ideal ++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++
   read ------------------------------------------------------------------------------------------------  ideal ------------------------------------------------------------------------------------------------
acc6_x0.95: theta1 -18.61 deg, L1 0.3564
| latch depth (x onset) | pump during write (x hold depth) | write loss | noise | b pattern | rows | wrong a_k vs ideal (of n) | wrong updates a_{k+1} = a_k XOR b_k (of n) | wrong CARRY at C1 / SUM at S1, update slots (of n) | latch level min / max (ZL) | largest abs(u) (cell) | margin | mark |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.05 (0.1555) | 0.075 | 4 dB | none | toggle | 2 | 0 of 48 | 0 of 46 | 10 / 0 of 48 | 0.52 / 1.17 | 0.3956 (5) | 7.8 % | COMPUTED, ha_engine MC99 |
   read +++--+----++---+--+++++-  ideal +++--+----++---+--+++++-
   read ---++-++++--+++-++-----+  ideal ---++-++++--+++-++-----+
| 1.05 (0.1555) | 0.075 | 6 dB | none | toggle | 2 | 0 of 48 | 0 of 46 | 3 / 0 of 48 | 0.51 / 1.21 | 0.3945 (5) | 8.0 % | COMPUTED, ha_engine MC99 |
   read +++--+----++---+--+++++-  ideal +++--+----++---+--+++++-
   read ---++-++++--+++-++-----+  ideal ---++-++++--+++-++-----+
| 1.05 (0.1555) | 0.075 | 8 dB | none | toggle | 2 | 0 of 48 | 0 of 46 | 0 / 0 of 48 | 0.29 / 1.28 | 0.3929 (5) | 8.4 % | COMPUTED, ha_engine MC99 |
   read +++--+----++---+--+++++-  ideal +++--+----++---+--+++++-
   read ---++-++++--+++-++-----+  ideal ---++-++++--+++-++-----+
| 1.05 (0.1555) | 0.085 | 4 dB | none | toggle | 2 | 0 of 48 | 0 of 46 | 0 / 0 of 48 | 0.50 / 1.15 | 0.3923 (5) | 8.6 % | COMPUTED, ha_engine MC99 |
   read +++--+----++---+--+++++-  ideal +++--+----++---+--+++++-
   read ---++-++++--+++-++-----+  ideal ---++-++++--+++-++-----+
| 1.05 (0.1555) | 0.085 | 6 dB | none | toggle | 2 | 0 of 48 | 0 of 46 | 0 / 0 of 48 | 0.44 / 1.20 | 0.3913 (5) | 8.8 % | COMPUTED, ha_engine MC99 |
   read +++--+----++---+--+++++-  ideal +++--+----++---+--+++++-
   read ---++-++++--+++-++-----+  ideal ---++-++++--+++-++-----+
| 1.05 (0.1555) | 0.085 | 8 dB | none | toggle | 2 | 0 of 48 | 0 of 46 | 0 / 0 of 48 | 0.22 / 1.28 | 0.3899 (5) | 9.1 % | COMPUTED, ha_engine MC99 |
   read +++--+----++---+--+++++-  ideal +++--+----++---+--+++++-
   read ---++-++++--+++-++-----+  ideal ---++-++++--+++-++-----+
| 1.05 (0.1555) | 0.095 | 4 dB | none | toggle | 2 | 0 of 48 | 0 of 46 | 0 / 0 of 48 | 0.50 / 1.15 | 0.3893 (5) | 9.3 % | COMPUTED, ha_engine MC99 |
   read +++--+----++---+--+++++-  ideal +++--+----++---+--+++++-
   read ---++-++++--+++-++-----+  ideal ---++-++++--+++-++-----+
| 1.05 (0.1555) | 0.095 | 6 dB | none | toggle | 2 | 0 of 48 | 0 of 46 | 0 / 0 of 48 | 0.37 / 1.21 | 0.3882 (5) | 9.5 % | COMPUTED, ha_engine MC99 |
   read +++--+----++---+--+++++-  ideal +++--+----++---+--+++++-
   read ---++-++++--+++-++-----+  ideal ---++-++++--+++-++-----+
| 1.05 (0.1555) | 0.095 | 8 dB | none | toggle | 2 | 0 of 48 | 0 of 46 | 0 / 0 of 48 | 0.16 / 1.30 | 0.3869 (5) | 9.8 % | COMPUTED, ha_engine MC99 |
   read +++--+----++---+--+++++-  ideal +++--+----++---+--+++++-
   read ---++-++++--+++-++-----+  ideal ---++-++++--+++-++-----+
acc7_L7.5_W4: theta1 -18.61 deg, L1 0.3564
| latch depth (x onset) | pump during write (x hold depth) | write loss | noise | b pattern | rows | wrong a_k vs ideal (of n) | wrong updates a_{k+1} = a_k XOR b_k (of n) | wrong CARRY at C1 / SUM at S1, update slots (of n) | latch level min / max (ZL) | largest abs(u) (cell) | margin | mark |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.05 (0.1555) | 1 | 4 dB | none | toggle | 1 | 0 of 24 | 0 of 23 | 4 / 0 of 24 | 0.52 / 1.17 | 0.3956 (5) | 7.8 % | COMPUTED, ha_engine MC99 |
   read +++--+----++---+--+++++-  ideal +++--+----++---+--+++++-
| 1.05 (0.1555) | 1 | 4 dB | thermal 0.0038 | toggle | 8 | 23 of 192 | 1 of 184 | 36 / 0 of 192 | 0.00 / 1.21 | 0.3999 (5) | 6.8 % | COMPUTED, ha_engine MC99 |
   read +++--+----++---+--+++++-  ideal +++--+----++---+--+++++-
   read ---++-++++--+++-++-----+  ideal ---++-++++--+++-++-----+
| 1.05 (0.1555) | 1 | 4 dB | thermal 0.0038 | hold | 4 | 0 of 96 | 0 of 92 | 25 / 0 of 96 | 0.40 / 1.22 | 0.3976 (4) | 7.3 % | COMPUTED, ha_engine MC99 |
   read ++++++++++++++++++++++++  ideal ++++++++++++++++++++++++
   read ------------------------  ideal ------------------------
| 1.05 (0.1555) | 1 | 4 dB | twice thermal 0.0076 | toggle | 8 | 47 of 192 | 5 of 184 | 28 / 8 of 192 | 0.07 / 1.25 | 0.4071 (4) | 5.1 % | COMPUTED, ha_engine MC99 |
   read +++--+----++---+--+++++-  ideal +++--+----++---+--+++++-
   read ---++-++++--+++-++-----+  ideal ---++-++++--+++-++-----+
| 1.05 (0.1555) | 1 | 4 dB | twice thermal 0.0076 | hold | 4 | 46 of 96 | 2 of 92 | 50 / 6 of 96 | 0.00 / 1.24 | 0.3943 (0) | 8.1 % | COMPUTED, ha_engine MC99 |
   read ++++++++++++++++++++++++  ideal ++++++++++++++++++++++++
   read -+++++++++++++++++++++++  ideal ------------------------
acc7_L8.5_W4: theta1 -18.61 deg, L1 0.3564
| latch depth (x onset) | pump during write (x hold depth) | write loss | noise | b pattern | rows | wrong a_k vs ideal (of n) | wrong updates a_{k+1} = a_k XOR b_k (of n) | wrong CARRY at C1 / SUM at S1, update slots (of n) | latch level min / max (ZL) | largest abs(u) (cell) | margin | mark |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.05 (0.1555) | 1 | 4 dB | none | toggle | 1 | 0 of 24 | 0 of 23 | 0 / 0 of 24 | 0.50 / 1.15 | 0.3923 (5) | 8.6 % | COMPUTED, ha_engine MC99 |
   read +++--+----++---+--+++++-  ideal +++--+----++---+--+++++-
| 1.05 (0.1555) | 1 | 4 dB | thermal 0.0038 | toggle | 8 | 0 of 192 | 0 of 184 | 12 / 0 of 192 | 0.33 / 1.19 | 0.3948 (4) | 8.0 % | COMPUTED, ha_engine MC99 |
   read +++--+----++---+--+++++-  ideal +++--+----++---+--+++++-
   read ---++-++++--+++-++-----+  ideal ---++-++++--+++-++-----+
| 1.05 (0.1555) | 1 | 4 dB | thermal 0.0038 | hold | 4 | 0 of 96 | 0 of 92 | 2 / 0 of 96 | 0.38 / 1.16 | 0.3956 (4) | 7.8 % | COMPUTED, ha_engine MC99 |
   read ++++++++++++++++++++++++  ideal ++++++++++++++++++++++++
   read ------------------------  ideal ------------------------
| 1.05 (0.1555) | 1 | 4 dB | twice thermal 0.0076 | toggle | 8 | 36 of 192 | 3 of 184 | 13 / 1 of 192 | 0.12 / 1.24 | 0.4033 (4) | 6.0 % | COMPUTED, ha_engine MC99 |
   read +++--+----++---+--+++++-  ideal +++--+----++---+--+++++-
   read ---++-++++--+++-++-----+  ideal ---++-++++--+++-++-----+
| 1.05 (0.1555) | 1 | 4 dB | twice thermal 0.0076 | hold | 4 | 23 of 96 | 1 of 92 | 16 / 3 of 96 | 0.35 / 1.23 | 0.4031 (4) | 6.0 % | COMPUTED, ha_engine MC99 |
   read ++++++++++++++++++++++++  ideal ++++++++++++++++++++++++
   read ------------------------  ideal ------------------------
acc7_L8.5_W4_conf1: theta1 -18.61 deg, L1 0.3564
| latch depth (x onset) | pump during write (x hold depth) | write loss | noise | b pattern | rows | wrong a_k vs ideal (of n) | wrong updates a_{k+1} = a_k XOR b_k (of n) | wrong CARRY at C1 / SUM at S1, update slots (of n) | latch level min / max (ZL) | largest abs(u) (cell) | margin | mark |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.05 (0.1555) | 1 | 4 dB | none | toggle | 1 | 0 of 24 | 0 of 23 | 0 / 0 of 24 | 0.50 / 1.15 | 0.3923 (5) | 8.6 % | COMPUTED, ha_engine MC99 |
   read +++--+----++---+--+++++-  ideal +++--+----++---+--+++++-
| 1.05 (0.1555) | 1 | 4 dB | thermal 0.0038 | toggle | 8 | 0 of 192 | 0 of 184 | 9 / 0 of 192 | 0.24 / 1.17 | 0.3974 (5) | 7.4 % | COMPUTED, ha_engine MC99 |
   read +++--+----++---+--+++++-  ideal +++--+----++---+--+++++-
   read ---++-++++--+++-++-----+  ideal ---++-++++--+++-++-----+
| 1.05 (0.1555) | 1 | 4 dB | thermal 0.0038 | hold | 4 | 0 of 96 | 0 of 92 | 5 / 0 of 96 | 0.23 / 1.17 | 0.3949 (4) | 8.0 % | COMPUTED, ha_engine MC99 |
   read ++++++++++++++++++++++++  ideal ++++++++++++++++++++++++
   read ------------------------  ideal ------------------------
| 1.05 (0.1555) | 1 | 4 dB | twice thermal 0.0076 | toggle | 8 | 42 of 192 | 6 of 184 | 16 / 3 of 192 | 0.07 / 1.27 | 0.3997 (5) | 6.8 % | COMPUTED, ha_engine MC99 |
   read +++--+----++---+--+++++-  ideal +++--+----++---+--+++++-
   read ---++-++++--+++-++-----+  ideal ---++-++++--+++-++-----+
| 1.05 (0.1555) | 1 | 4 dB | twice thermal 0.0076 | hold | 4 | 22 of 96 | 1 of 92 | 14 / 2 of 96 | 0.06 / 1.21 | 0.4012 (4) | 6.5 % | COMPUTED, ha_engine MC99 |
   read ++++++++++++++++++++++++  ideal ++++++++++++++++++++++++
   read ------------------------  ideal ------------------------
acc7_L8.5_W4_conf2: theta1 -18.61 deg, L1 0.3564
| latch depth (x onset) | pump during write (x hold depth) | write loss | noise | b pattern | rows | wrong a_k vs ideal (of n) | wrong updates a_{k+1} = a_k XOR b_k (of n) | wrong CARRY at C1 / SUM at S1, update slots (of n) | latch level min / max (ZL) | largest abs(u) (cell) | margin | mark |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.05 (0.1555) | 1 | 4 dB | none | toggle | 1 | 0 of 24 | 0 of 23 | 0 / 0 of 24 | 0.50 / 1.15 | 0.3923 (5) | 8.6 % | COMPUTED, ha_engine MC99 |
   read +++--+----++---+--+++++-  ideal +++--+----++---+--+++++-
| 1.05 (0.1555) | 1 | 4 dB | thermal 0.0038 | toggle | 8 | 0 of 192 | 0 of 184 | 13 / 0 of 192 | 0.22 / 1.19 | 0.3966 (4) | 7.6 % | COMPUTED, ha_engine MC99 |
   read +++--+----++---+--+++++-  ideal +++--+----++---+--+++++-
   read ---++-++++--+++-++-----+  ideal ---++-++++--+++-++-----+
| 1.05 (0.1555) | 1 | 4 dB | thermal 0.0038 | hold | 4 | 44 of 96 | 2 of 92 | 7 / 2 of 96 | 0.05 / 1.17 | 0.3855 (0) | 10.1 % | COMPUTED, ha_engine MC99 |
   read ++++++++++++++++++++++++  ideal ++++++++++++++++++++++++
   read ---+++++++++++++++++++++  ideal ------------------------
| 1.05 (0.1555) | 1 | 4 dB | twice thermal 0.0076 | toggle | 8 | 23 of 192 | 1 of 184 | 17 / 2 of 192 | 0.21 / 1.24 | 0.4015 (4) | 6.4 % | COMPUTED, ha_engine MC99 |
   read +++--+----++---+--+++++-  ideal +++--+----++---+--+++++-
   read ---++-++++--+++-++-----+  ideal ---++-++++--+++-++-----+
| 1.05 (0.1555) | 1 | 4 dB | twice thermal 0.0076 | hold | 4 | 0 of 96 | 0 of 92 | 8 / 1 of 96 | 0.29 / 1.24 | 0.4003 (4) | 6.7 % | COMPUTED, ha_engine MC99 |
   read ++++++++++++++++++++++++  ideal ++++++++++++++++++++++++
   read ------------------------  ideal ------------------------
acc8_x0.95_latch96: theta1 -18.67 deg, L1 0.3567
| latch depth (x onset) | pump during write (x hold depth) | write loss | noise | b pattern | rows | wrong a_k vs ideal (of n) | wrong updates a_{k+1} = a_k XOR b_k (of n) | wrong CARRY at C1 / SUM at S1, update slots (of n) | latch level min / max (ZL) | largest abs(u) (cell) | margin | mark |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.05 (0.1555) | 1 | -1 dB | none | hold | 2 | 0 of 192 | 0 of 190 | 0 / 0 of 192 | 0.99 / 1.18 | 0.3743 (4) | 12.8 % | COMPUTED, ha_engine MC99 |
   read ++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++  ideal ++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++
   read ------------------------------------------------------------------------------------------------  ideal ------------------------------------------------------------------------------------------------
| 1.05 (0.1555) | 1 | -1 dB | thermal 0.0038 | hold | 4 | 0 of 384 | 0 of 380 | 0 / 0 of 384 | 0.38 / 1.34 | 0.3785 (4) | 11.8 % | COMPUTED, ha_engine MC99 |
   read ++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++  ideal ++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++
   read ------------------------------------------------------------------------------------------------  ideal ------------------------------------------------------------------------------------------------
| 1.05 (0.1555) | 1 | -1 dB | twice thermal 0.0076 | hold | 4 | 54 of 384 | 52 of 380 | 0 / 32 of 384 | 0.01 / 1.50 | 0.3817 (4) | 11.0 % | COMPUTED, ha_engine MC99 |
   read +++++-++++++-+++++-+++++++++++++++++++++-++++++++++++-+++-+-++++++++++-+++++-+++++++++++++++-+++  ideal ++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++
   read ------------------------------------------------------------------------------------------------  ideal ------------------------------------------------------------------------------------------------

## 4. First code, large batches (workstation, `ha/r11_out`): the half adder, the single layer and the depth scan
| grid | cell | depth x onset (p) | fan-out branch loss | noise | rows (seeds) | wrong CARRY: gate / f1 / f2 (of n) | wrong OR gate | wrong SUM: gate / f1 / f2 (of n) | largest abs(u) from t = 0 (cell) | margin to 0.429 | lowest right level (L1): CARRY gate; after 2 f; OR; SUM gate; after 2 f | mark |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| MC99 | s2_2_2 | 0.85 (0.1259) | 10 dB | none | 1 | 0 / 0 / 0 of 16 | 0 of 16 | 0 / 0 / 0 of 16 | 0.3520 (OR) | 18.0 % | 0.80; 0.62; 0.80; 0.33; 0.17 | COMPUTED, ha_engine MC99 |
| MC99 | s2_2_2 | 0.85 (0.1259) | 10 dB | thermal 0.0038 | 64 | 0 / 0 / 0 of 1024 | 0 of 1024 | 0 / 11 / 34 of 1024 | 0.3583 (AND (CARRY gate)) | 16.5 % | 0.61; 0.39; 0.63; 0.01; 0.00 | COMPUTED, ha_engine MC99 |
| MC99 | s2_2_2 | 0.85 (0.1259) | 10 dB | twice thermal 0.0076 | 64 | 0 / 0 / 0 of 1024 | 0 of 1024 | 26 / 80 / 117 of 1024 | 0.3675 (OR) | 14.3 % | 0.43; 0.14; 0.35; 0.00; 0.00 | COMPUTED, ha_engine MC99 |
| MC99 | s2_2_2 | 0.95 (0.1407) | 10 dB | none | 1 | 0 / 0 / 0 of 16 | 0 of 16 | 0 / 0 / 0 of 16 | 0.3828 (AND (CARRY gate)) | 10.8 % | 0.86; 0.76; 0.86; 0.57; 0.64 | COMPUTED, ha_engine MC99 |
| MC99 | s2_2_2 | 0.95 (0.1407) | 10 dB | thermal 0.0038 | 64 | 0 / 0 / 0 of 1024 | 0 of 1024 | 0 / 0 / 0 of 1024 | 0.3900 (OR) | 9.1 % | 0.69; 0.64; 0.75; 0.30; 0.01 | COMPUTED, ha_engine MC99 |
| MC99 | s2_2_2 | 0.95 (0.1407) | 10 dB | twice thermal 0.0076 | 64 | 0 / 0 / 0 of 1024 | 0 of 1024 | 5 / 18 / 27 of 1024 | 0.3942 (AND (CARRY gate)) | 8.1 % | 0.52; 0.53; 0.55; 0.00; 0.02 | COMPUTED, ha_engine MC99 |
| MC99 | s2_2_2 | 1.05 (0.1555) | 10 dB | none | 1 | 0 / 0 / 0 of 16 | 0 of 16 | 0 / 0 / 0 of 16 | 0.4098 (OR) | 4.5 % | 0.90; 0.82; 0.90; 0.73; 0.78 | COMPUTED, ha_engine MC99 |
| MC99 | s2_2_2 | 1.05 (0.1555) | 10 dB | thermal 0.0038 | 64 | 0 / 0 / 0 of 1024 | 0 of 1024 | 0 / 0 / 0 of 1024 | 0.4150 (AND (CARRY gate)) | 3.3 % | 0.78; 0.69; 0.79; 0.50; 0.68 | COMPUTED, ha_engine MC99 |
| MC99 | s2_2_2 | 1.05 (0.1555) | 10 dB | twice thermal 0.0076 | 64 | 0 / 0 / 0 of 1024 | 0 of 1024 | 0 / 7 / 10 of 1024 | 0.4199 (AND (CARRY gate)) | 2.1 % | 0.63; 0.61; 0.63; 0.01; 0.06 | COMPUTED, ha_engine MC99 |
| MC99 | s2_2_2 | 0.95 (0.1407) | 13 dB | none | 1 | 0 / 0 / 0 of 16 | 0 of 16 | 0 / 0 / 0 of 16 | 0.3662 (OR) | 14.6 % | 0.75; 0.74; 0.76; 0.44; 0.61 | COMPUTED, ha_engine MC99 |
| MC99 | s2_2_2 | 0.95 (0.1407) | 13 dB | thermal 0.0038 | 64 | 0 / 0 / 0 of 1024 | 0 of 1024 | 0 / 0 / 1 of 1024 | 0.3721 (AND (CARRY gate)) | 13.3 % | 0.59; 0.58; 0.60; 0.15; 0.07 | COMPUTED, ha_engine MC99 |
| MC99 | s2_2_2 | 0.95 (0.1407) | 13 dB | twice thermal 0.0076 | 64 | 0 / 0 / 1 of 1024 | 0 of 1024 | 16 / 29 / 45 of 1024 | 0.3789 (AND (CARRY gate)) | 11.7 % | 0.05; 0.05; 0.26; 0.01; 0.03 | COMPUTED, ha_engine MC99 |
| MC159 | s2_2_2 | 0.95 (0.1407) | 10 dB | none | 1 | 0 / 0 / 0 of 16 | 0 of 16 | 0 / 0 / 0 of 16 | 0.3851 (OR) | 10.2 % | 0.87; 0.77; 0.87; 0.59; 0.66 | COMPUTED, ha_engine MC159 |
| MC159 | s2_2_2 | 0.95 (0.1407) | 10 dB | thermal 0.0038 | 16 | 0 / 0 / 0 of 256 | 0 of 256 | 0 / 0 / 0 of 256 | 0.3906 (OR) | 9.0 % | 0.76; 0.66; 0.77; 0.26; 0.16 | COMPUTED, ha_engine MC159 |
| MC159 | s2_2_2 | 0.95 (0.1407) | 10 dB | twice thermal 0.0076 | 16 | 0 / 0 / 0 of 256 | 0 of 256 | 0 / 0 / 3 of 256 | 0.3947 (OR) | 8.0 % | 0.59; 0.55; 0.63; 0.02; 0.11 | COMPUTED, ha_engine MC159 |
| MC99 | s2_2_2 | 0.95 (0.1407) | 10 dB | none | 1 | 0 / 0 / 0 of 128 | 0 of 128 | 0 / 0 / 0 of 128 | 0.3829 (OR) | 10.8 % | 0.86; 0.75; 0.86; 0.52; 0.64 | COMPUTED, ha_engine MC99 |
| MC99 | s2_2_2 | 0.95 (0.1407) | 10 dB | thermal 0.0038 | 16 | 0 / 0 / 0 of 2048 | 0 of 2048 | 0 / 2 / 3 of 2048 | 0.3898 (OR) | 9.1 % | 0.73; 0.64; 0.71; 0.12; 0.06 | COMPUTED, ha_engine MC99 |
| MC99 | s2_2_2 | 0.95 (0.1407) | 10 dB | twice thermal 0.0076 | 16 | 0 / 0 / 0 of 2048 | 0 of 2048 | 6 / 41 / 50 of 2048 | 0.3949 (AND (CARRY gate)) | 7.9 % | 0.43; 0.46; 0.57; 0.02; 0.02 | COMPUTED, ha_engine MC99 |
| MC99 | sinf_2_2 | 0.85 (0.1091) | 10 dB | none | 1 | 0 / 0 / 0 of 16 | 0 of 16 | 0 / 0 / 0 of 16 | 0.3962 (AND (CARRY gate)) | 7.6 % | 0.78; 0.63; 0.79; 0.36; 0.20 | COMPUTED, ha_engine MC99 |
| MC99 | sinf_2_2 | 0.85 (0.1091) | 10 dB | thermal 0.0038 | 64 | 0 / 0 / 0 of 1024 | 0 of 1024 | 1 / 13 / 28 of 1024 | 0.4039 (OR) | 5.9 % | 0.62; 0.45; 0.61; 0.09; 0.00 | COMPUTED, ha_engine MC99 |
| MC99 | sinf_2_2 | 0.85 (0.1091) | 10 dB | twice thermal 0.0076 | 64 | 0 / 0 / 0 of 1024 | 0 of 1024 | 25 / 65 / 87 of 1024 | 0.4120 (AND (CARRY gate)) | 4.0 % | 0.38; 0.15; 0.27; 0.00; 0.00 | COMPUTED, ha_engine MC99 |
| MC99 | sinf_2_2 | 0.9 (0.1155) | 10 dB | none | 1 | 0 / 0 / 0 of 16 | 0 of 16 | 0 / 0 / 0 of 16 | 0.4121 (OR) | 3.9 % | 0.82; 0.70; 0.82; 0.47; 0.43 | COMPUTED, ha_engine MC99 |
| MC99 | sinf_2_2 | 0.9 (0.1155) | 10 dB | thermal 0.0038 | 64 | 0 / 0 / 0 of 1024 | 0 of 1024 | 0 / 4 / 8 of 1024 | 0.4189 (AND (CARRY gate)) | 2.4 % | 0.66; 0.56; 0.67; 0.11; 0.02 | COMPUTED, ha_engine MC99 |
| MC99 | sinf_2_2 | 0.9 (0.1155) | 10 dB | twice thermal 0.0076 | 64 | 0 / 0 / 0 of 1024 | 0 of 1024 | 14 / 44 / 63 of 1024 | 0.4272 (AND (CARRY gate)) | 0.4 % | 0.51; 0.22; 0.48; 0.02; 0.00 | COMPUTED, ha_engine MC99 |
| MC99 | sinf_2_2 | 0.95 (0.1219) | 10 dB | none | 1 | 0 / 0 / 0 of 16 | 0 of 16 | 0 / 0 / 0 of 16 | 0.4269 (OR) | 0.5 % | 0.84; 0.75; 0.84; 0.56; 0.63 | COMPUTED, ha_engine MC99 |
| MC99 | sinf_2_2 | 0.95 (0.1219) | 10 dB | thermal 0.0038 | 64 | 0 / 0 / 0 of 1024 | 0 of 1024 | 0 / 0 / 0 of 1024 | 0.4342 (OR) | -1.2 % | 0.74; 0.62; 0.71; 0.27; 0.03 | COMPUTED, ha_engine MC99 |
| MC99 | sinf_2_2 | 0.95 (0.1219) | 10 dB | twice thermal 0.0076 | 64 | 0 / 0 / 0 of 1024 | 0 of 1024 | 4 / 20 / 33 of 1024 | 0.4405 (AND (CARRY gate)) | -2.7 % | 0.59; 0.44; 0.50; 0.01; 0.00 | COMPUTED, ha_engine MC99 |
| MC99 | s2_2_2 | 0.8 (0.1185) | 10 dB | none | 1 | 0 / 0 / 0 of 16 | 0 of 16 | 0 / 0 / 0 of 16 | 0.3401 (OR) | 20.7 % | 0.74; 0.47; 0.75; 0.22; 0.04 | COMPUTED, ha_engine MC99 |
| MC99 | s2_2_2 | 0.8 (0.1185) | 10 dB | thermal 0.0038 | 16 | 0 / 0 / 0 of 256 | 0 of 256 | 2 / 23 / 25 of 256 | 0.3443 (AND (CARRY gate)) | 19.7 % | 0.55; 0.30; 0.55; 0.05; 0.00 | COMPUTED, ha_engine MC99 |
| MC99 | s2_2_2 | 0.825 (0.1222) | 10 dB | none | 1 | 0 / 0 / 0 of 16 | 0 of 16 | 0 / 0 / 0 of 16 | 0.3464 (OR) | 19.3 % | 0.77; 0.56; 0.78; 0.27; 0.09 | COMPUTED, ha_engine MC99 |
| MC99 | s2_2_2 | 0.825 (0.1222) | 10 dB | thermal 0.0038 | 16 | 0 / 0 / 0 of 256 | 0 of 256 | 0 / 4 / 11 of 256 | 0.3506 (OR) | 18.3 % | 0.59; 0.39; 0.59; 0.06; 0.00 | COMPUTED, ha_engine MC99 |
| MC99 | s2_2_2 | 0.85 (0.1259) | 10 dB | none | 1 | 0 / 0 / 0 of 16 | 0 of 16 | 0 / 0 / 0 of 16 | 0.3520 (OR) | 18.0 % | 0.80; 0.62; 0.80; 0.33; 0.17 | COMPUTED, ha_engine MC99 |
| MC99 | s2_2_2 | 0.85 (0.1259) | 10 dB | thermal 0.0038 | 16 | 0 / 0 / 0 of 256 | 0 of 256 | 0 / 6 / 10 of 256 | 0.3591 (AND (CARRY gate)) | 16.3 % | 0.63; 0.51; 0.65; 0.07; 0.00 | COMPUTED, ha_engine MC99 |
| MC99 | s2_2_2 | 0.875 (0.1296) | 10 dB | none | 1 | 0 / 0 / 0 of 16 | 0 of 16 | 0 / 0 / 0 of 16 | 0.3597 (AND (CARRY gate)) | 16.2 % | 0.82; 0.67; 0.82; 0.39; 0.28 | COMPUTED, ha_engine MC99 |
| MC99 | s2_2_2 | 0.875 (0.1296) | 10 dB | thermal 0.0038 | 16 | 0 / 0 / 0 of 256 | 0 of 256 | 0 / 2 / 10 of 256 | 0.3650 (OR) | 14.9 % | 0.71; 0.54; 0.65; 0.09; 0.04 | COMPUTED, ha_engine MC99 |
| MC99 | s2_2_2 | 0.9 (0.1333) | 10 dB | none | 1 | 0 / 0 / 0 of 16 | 0 of 16 | 0 / 0 / 0 of 16 | 0.3677 (AND (CARRY gate)) | 14.3 % | 0.83; 0.71; 0.84; 0.45; 0.42 | COMPUTED, ha_engine MC99 |
| MC99 | s2_2_2 | 0.9 (0.1333) | 10 dB | thermal 0.0038 | 16 | 0 / 0 / 0 of 256 | 0 of 256 | 0 / 0 / 0 of 256 | 0.3741 (OR) | 12.8 % | 0.72; 0.59; 0.71; 0.26; 0.07 | COMPUTED, ha_engine MC99 |
| MC99 | s2_2_2 | 0.925 (0.1370) | 10 dB | none | 1 | 0 / 0 / 0 of 16 | 0 of 16 | 0 / 0 / 0 of 16 | 0.3754 (AND (CARRY gate)) | 12.5 % | 0.85; 0.74; 0.85; 0.51; 0.55 | COMPUTED, ha_engine MC99 |
| MC99 | s2_2_2 | 0.925 (0.1370) | 10 dB | thermal 0.0038 | 16 | 0 / 0 / 0 of 256 | 0 of 256 | 0 / 0 / 0 of 256 | 0.3803 (OR) | 11.4 % | 0.74; 0.55; 0.75; 0.20; 0.09 | COMPUTED, ha_engine MC99 |
| MC99 | s2_2_2 | 0.95 (0.1407) | 10 dB | none | 1 | 0 / 0 / 0 of 16 | 0 of 16 | 0 / 0 / 0 of 16 | 0.3828 (AND (CARRY gate)) | 10.8 % | 0.86; 0.76; 0.86; 0.57; 0.64 | COMPUTED, ha_engine MC99 |
| MC99 | s2_2_2 | 0.95 (0.1407) | 10 dB | thermal 0.0038 | 16 | 0 / 0 / 0 of 256 | 0 of 256 | 0 / 0 / 0 of 256 | 0.3895 (OR) | 9.2 % | 0.75; 0.66; 0.75; 0.34; 0.21 | COMPUTED, ha_engine MC99 |
| MC99 | s2_2_2 | 0.975 (0.1444) | 10 dB | none | 1 | 0 / 0 / 0 of 16 | 0 of 16 | 0 / 0 / 0 of 16 | 0.3899 (OR) | 9.1 % | 0.87; 0.78; 0.87; 0.62; 0.70 | COMPUTED, ha_engine MC99 |
| MC99 | s2_2_2 | 0.975 (0.1444) | 10 dB | thermal 0.0038 | 16 | 0 / 0 / 0 of 256 | 0 of 256 | 0 / 0 / 0 of 256 | 0.3954 (OR) | 7.8 % | 0.71; 0.66; 0.76; 0.31; 0.54 | COMPUTED, ha_engine MC99 |
| MC99 | s2_2_2 | 1 (0.1481) | 10 dB | none | 1 | 0 / 0 / 0 of 16 | 0 of 16 | 0 / 0 / 0 of 16 | 0.3968 (OR) | 7.5 % | 0.88; 0.80; 0.88; 0.66; 0.73 | COMPUTED, ha_engine MC99 |
| MC99 | s2_2_2 | 1 (0.1481) | 10 dB | thermal 0.0038 | 16 | 0 / 0 / 0 of 256 | 0 of 256 | 0 / 0 / 0 of 256 | 0.4012 (AND (CARRY gate)) | 6.5 % | 0.77; 0.73; 0.80; 0.49; 0.46 | COMPUTED, ha_engine MC99 |
| MC99 | s2_2_2 | 1.025 (0.1518) | 10 dB | none | 1 | 0 / 0 / 0 of 16 | 0 of 16 | 0 / 0 / 0 of 16 | 0.4034 (OR) | 6.0 % | 0.89; 0.81; 0.89; 0.70; 0.76 | COMPUTED, ha_engine MC99 |
| MC99 | s2_2_2 | 1.025 (0.1518) | 10 dB | thermal 0.0038 | 16 | 0 / 0 / 0 of 256 | 0 of 256 | 0 / 0 / 0 of 256 | 0.4086 (OR) | 4.8 % | 0.77; 0.71; 0.82; 0.53; 0.61 | COMPUTED, ha_engine MC99 |
| MC99 | s2_2_2 | 1.05 (0.1555) | 10 dB | none | 1 | 0 / 0 / 0 of 16 | 0 of 16 | 0 / 0 / 0 of 16 | 0.4098 (OR) | 4.5 % | 0.90; 0.82; 0.90; 0.73; 0.78 | COMPUTED, ha_engine MC99 |
| MC99 | s2_2_2 | 1.05 (0.1555) | 10 dB | thermal 0.0038 | 16 | 0 / 0 / 0 of 256 | 0 of 256 | 0 / 0 / 0 of 256 | 0.4142 (OR) | 3.5 % | 0.80; 0.72; 0.81; 0.54; 0.68 | COMPUTED, ha_engine MC99 |
| MC99 | s2_2_2 | 1.075 (0.1592) | 10 dB | none | 1 | 0 / 0 / 0 of 16 | 0 of 16 | 0 / 0 / 0 of 16 | 0.4159 (OR) | 3.0 % | 0.90; 0.83; 0.90; 0.75; 0.79 | COMPUTED, ha_engine MC99 |
| MC99 | s2_2_2 | 1.075 (0.1592) | 10 dB | thermal 0.0038 | 16 | 0 / 0 / 0 of 256 | 0 of 256 | 0 / 0 / 0 of 256 | 0.4205 (AND (CARRY gate)) | 2.0 % | 0.79; 0.79; 0.82; 0.59; 0.69 | COMPUTED, ha_engine MC99 |
| MC99 | s2_2_2 | 1.1 (0.1629) | 10 dB | none | 1 | 0 / 0 / 0 of 16 | 0 of 16 | 0 / 0 / 0 of 16 | 0.4220 (OR) | 1.6 % | 0.91; 0.84; 0.91; 0.78; 0.80 | COMPUTED, ha_engine MC99 |
| MC99 | s2_2_2 | 1.1 (0.1629) | 10 dB | thermal 0.0038 | 16 | 0 / 0 / 0 of 256 | 0 of 256 | 0 / 0 / 0 of 256 | 0.4266 (OR) | 0.6 % | 0.82; 0.78; 0.83; 0.68; 0.72 | COMPUTED, ha_engine MC99 |

## 5. First code, large batches: the check job (the small run `ha1_x0.95_f0` again, on the graphics processor)
| grid | cell | depth x onset (p) | fan-out branch loss | noise | rows (seeds) | wrong CARRY: gate / f1 / f2 (of n) | wrong OR gate | wrong SUM: gate / f1 / f2 (of n) | largest abs(u) from t = 0 (cell) | margin to 0.429 | lowest right level (L1): CARRY gate; after 2 f; OR; SUM gate; after 2 f | mark |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| MC99 | s2_2_2 | 0.95 (0.1407) | 10 dB | none | 1 | 0 / 0 / 0 of 16 | 0 of 16 | 0 / 0 / 0 of 16 | 0.3828 (AND (CARRY gate)) | 10.8 % | 0.86; 0.76; 0.86; 0.57; 0.64 | COMPUTED, ha_engine MC99 |
| MC99 | s2_2_2 | 0.95 (0.1407) | 10 dB | thermal 0.0038 | 8 | 0 / 0 / 0 of 128 | 0 of 128 | 0 / 0 / 0 of 128 | 0.3879 (AND (CARRY gate)) | 9.6 % | 0.76; 0.69; 0.74; 0.26; 0.10 | COMPUTED, ha_engine MC99 |
| MC99 | s2_2_2 | 0.95 (0.1407) | 10 dB | twice thermal 0.0076 | 8 | 0 / 0 / 0 of 128 | 0 of 128 | 0 / 2 / 2 of 128 | 0.3958 (AND (CARRY gate)) | 7.8 % | 0.59; 0.57; 0.69; 0.09; 0.15 | COMPUTED, ha_engine MC99 |

## 6. First code, large batches: the programmable gate
r11_pg_x0.95_s32: theta1 -18.65 deg, L1 0.3567
| mode | noise | rows | wrong at gate / f1 / f2 (of n) | wrong in the first slot after a program switch (gate; of n) | wrong where AND and OR differ (gate; of n) | largest abs(u) | margin | lowest right level gate (L1) | mark |
|---|---|---|---|---|---|---|---|---|---|
| alt | none | 1 | 0 / 0 / 0 of 16 | 0 of 15 | 0 of 8 | 0.3828 | 10.8 % | 0.87 | COMPUTED, ha_engine MC99 |
| alt | thermal 0.0038 | 32 | 0 / 0 / 0 of 512 | 0 of 480 | 0 of 256 | 0.3878 | 9.6 % | 0.71 | COMPUTED, ha_engine MC99 |
| alt | twice thermal 0.0076 | 32 | 0 / 0 / 0 of 512 | 0 of 480 | 0 of 256 | 0.3941 | 8.1 % | 0.49 | COMPUTED, ha_engine MC99 |
| blk4 | none | 1 | 0 / 0 / 0 of 16 | 0 of 3 | 0 of 8 | 0.3828 | 10.8 % | 0.87 | COMPUTED, ha_engine MC99 |
| blk4 | thermal 0.0038 | 32 | 0 / 0 / 0 of 512 | 0 of 96 | 0 of 256 | 0.3879 | 9.6 % | 0.76 | COMPUTED, ha_engine MC99 |
| blk4 | twice thermal 0.0076 | 32 | 0 / 0 / 0 of 512 | 0 of 96 | 0 of 256 | 0.3945 | 8.0 % | 0.52 | COMPUTED, ha_engine MC99 |

## 7. First code, large batches: the accumulator
r11_acc_x0.95_s32: theta1 -18.61 deg, L1 0.3564
| latch depth (x onset) | pump during write (x hold depth) | write loss | noise | b pattern | rows | wrong a_k vs ideal (of n) | wrong updates a_{k+1} = a_k XOR b_k (of n) | wrong CARRY at C1 / SUM at S1, update slots (of n) | latch level min / max (ZL) | largest abs(u) (cell) | margin | mark |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.05 (0.1555) | 1 | 4 dB | none | toggle | 1 | 0 of 24 | 0 of 23 | 0 / 0 of 24 | 0.50 / 1.15 | 0.3923 (5) | 8.6 % | COMPUTED, ha_engine MC99 |
   read +++--+----++---+--+++++-  ideal +++--+----++---+--+++++-
| 1.05 (0.1555) | 1 | 4 dB | thermal 0.0038 | toggle | 32 | 0 of 768 | 0 of 736 | 45 / 0 of 768 | 0.13 / 1.19 | 0.3976 (4) | 7.3 % | COMPUTED, ha_engine MC99 |
   read +++--+----++---+--+++++-  ideal +++--+----++---+--+++++-
   read ---++-++++--+++-++-----+  ideal ---++-++++--+++-++-----+
| 1.05 (0.1555) | 1 | 4 dB | thermal 0.0038 | hold | 16 | 0 of 384 | 0 of 368 | 17 / 0 of 384 | 0.43 / 1.19 | 0.3952 (4) | 7.9 % | COMPUTED, ha_engine MC99 |
   read ++++++++++++++++++++++++  ideal ++++++++++++++++++++++++
   read ------------------------  ideal ------------------------
| 1.05 (0.1555) | 1 | 4 dB | twice thermal 0.0076 | toggle | 32 | 81 of 768 | 15 of 736 | 76 / 16 of 768 | 0.01 / 1.33 | 0.4026 (5) | 6.2 % | COMPUTED, ha_engine MC99 |
   read +++--+----++---+--++++++  ideal +++--+----++---+--+++++-
   read ---++-++++--+++-++-----+  ideal ---++-++++--+++-++-----+
| 1.05 (0.1555) | 1 | 4 dB | twice thermal 0.0076 | hold | 16 | 24 of 384 | 2 of 368 | 49 / 5 of 384 | 0.01 / 1.25 | 0.4002 (4) | 6.7 % | COMPUTED, ha_engine MC99 |
   read ++++++++++++++++++++++++  ideal ++++++++++++++++++++++++
   read -----------------------+  ideal ------------------------

## 8. Second code (blind), all stored circuit runs: `va_sum.py` on the stored `*_tab.json`
Levels "min" are the lowest correct level in the second code's own unit (the level-1 cell of its plain row). Cell names: AND, c2, c3 = CARRY gate and its followers; XOR, s3, s4 = SUM gate and its followers; G, f2, f3 = programmable gate and followers; L = register; x3 = follower of the accumulator's XOR.

```
ACC p 0.140700 noise 0.00000 [ACC_n0_a0] rows 1 (24 slots)
   latch    L 0 (min +1.02)
   XOR/next XOR 0 (min +0.69) | x3 0 (min +0.81)
   other    AND 0 (min +0.11) | OR 0 (min +0.66) | b 0 (min +1.16) | T 0 (min +1.16) | F 0 (min +1.17) | F2 0 (min +1.17)
   wrong updates (from actual reads) [0]
   latch held (slots read right before first wrong read) [24]
   largest |u| 0.3899 (margin 0.0391, 9.1 %) in ACC_n0_a0 cell AND lev 1 slot 0; bad rows 0; per row: 0.3899
ACC p 0.140700 noise 0.00000 [ACC_n0_a1] rows 1 (24 slots)
   latch    L 0 (min +1.01)
   XOR/next XOR 0 (min +0.74) | x3 0 (min +0.79)
   other    AND 0 (min +0.12) | OR 0 (min +0.71) | b 0 (min +1.16) | T 0 (min +1.16) | F 0 (min +1.17) | F2 0 (min +1.17)
   wrong updates (from actual reads) [0]
   latch held (slots read right before first wrong read) [24]
   largest |u| 0.3890 (margin 0.0400, 9.3 %) in ACC_n0_a1 cell OR lev 1 slot 15; bad rows 0; per row: 0.3890
ACC p 0.140700 noise 0.00000 [HOLD_n0_a0] rows 1 (24 slots)
   latch    L 0 (min +1.10)
   XOR/next XOR 0 (min +0.81) | x3 0 (min +0.86)
   other    AND 0 (min +1.48) | OR 0 (min +1.29) | b 0 (min +1.17) | T 0 (min +1.16) | F 0 (min +1.17) | F2 0 (min +1.17)
   wrong updates (from actual reads) [0]
   latch held (slots read right before first wrong read) [24]
   largest |u| 0.3899 (margin 0.0391, 9.1 %) in HOLD_n0_a0 cell AND lev 1 slot 0; bad rows 0; per row: 0.3899
ACC p 0.140700 noise 0.00000 [HOLD_n0_a1] rows 1 (24 slots)
   latch    L 0 (min +1.16)
   XOR/next XOR 0 (min +0.70) | x3 0 (min +0.88)
   other    AND 0 (min +0.17) | OR 0 (min +1.35) | b 0 (min +1.17) | T 0 (min +1.16) | F 0 (min +1.17) | F2 0 (min +1.17)
   wrong updates (from actual reads) [0]
   latch held (slots read right before first wrong read) [24]
   largest |u| 0.3817 (margin 0.0473, 11.0 %) in HOLD_n0_a1 cell L lev 0 slot 1; bad rows 0; per row: 0.3817
ACC p 0.140700 noise 0.00384 [ACC_th_a1] rows 2 (48 slots)
   latch    L 0 (min +0.54)
   XOR/next XOR 0 (min +0.28) | x3 0 (min +0.78)
   other    AND 3 (min -0.38) | OR 0 (min +0.72) | b 0 (min +1.08) | T 0 (min +1.09) | F 0 (min +1.03) | F2 0 (min +1.09)
   wrong updates (from actual reads) [0, 0]
   latch held (slots read right before first wrong read) [24, 24]
   largest |u| 0.3930 (margin 0.0360, 8.4 %) in ACC_th_a1_s0 cell OR lev 1 slot 11; bad rows 0; per row: 0.3930 0.3929
   WRONG ACC_th_a1_s0 {"cell": "AND", "level": 1, "slot": 10, "L_u": 0.15716551712292282, "inputs": {"b": 0, "a": 1}, "inputs_before": {"b": 1, "a": 0}}
   WRONG ACC_th_a1_s0 {"cell": "AND", "level": 1, "slot": 18, "L_u": 0.37966652281931573, "inputs": {"b": 0, "a": 1}, "inputs_before": {"b": 1, "a": 0}}
   WRONG ACC_th_a1_s1 {"cell": "AND", "level": 1, "slot": 18, "L_u": 0.01802863367451312, "inputs": {"b": 0, "a": 1}, "inputs_before": {"b": 1, "a": 0}}
ACC p 0.140700 noise 0.00768 [ACC_2th_a1] rows 2 (48 slots)
   latch    L 0 (min +0.80)
   XOR/next XOR 0 (min +0.16) | x3 0 (min +0.51)
   other    AND 1 (min -0.18) | OR 0 (min +0.10) | b 0 (min +0.95) | T 0 (min +0.97) | F 0 (min +1.02) | F2 0 (min +0.90)
   wrong updates (from actual reads) [0, 0]
   latch held (slots read right before first wrong read) [24, 24]
   largest |u| 0.3957 (margin 0.0333, 7.8 %) in ACC_2th_a1_s1 cell AND lev 1 slot 3; bad rows 0; per row: 0.3931 0.3957
   WRONG ACC_2th_a1_s0 {"cell": "AND", "level": 1, "slot": 21, "L_u": 0.17546494148556932, "inputs": {"b": 0, "a": 1}, "inputs_before": {"b": 0, "a": 1}}
HA p 0.101915 noise 0.00000 [HA_n0_p0.101915] rows 1 (16 slots)
   CARRY    AND 0 (min +0.94) | c2 0 (min +0.78) | c3 0 (min +0.67)
   SUM      XOR 0 (min +0.43) | s3 0 (min +0.37) | s4 0 (min +0.35)
   other    OR 0 (min +0.93) | a 0 (min +1.27) | b 0 (min +1.27) | T 0 (min +1.28) | F 0 (min +1.28) | F2 0 (min +1.29)
   largest |u| 0.3806 (margin 0.0484, 11.3 %) in HA_n0_p0.101915 cell AND lev 1 slot 6; bad rows 0; per row: 0.3806
HA p 0.107910 noise 0.00000 [HA_n0_p0.107910] rows 1 (16 slots)
   CARRY    AND 0 (min +0.94) | c2 0 (min +0.81) | c3 0 (min +0.73)
   SUM      XOR 0 (min +0.53) | s3 0 (min +0.53) | s4 0 (min +0.57)
   other    OR 0 (min +0.94) | a 0 (min +1.23) | b 0 (min +1.23) | T 0 (min +1.24) | F 0 (min +1.24) | F2 0 (min +1.24)
   largest |u| 0.3979 (margin 0.0311, 7.3 %) in HA_n0_p0.107910 cell OR lev 1 slot 8; bad rows 0; per row: 0.3979
HA p 0.109086 noise 0.00000 [HA_n0_p0.109086] rows 1 (16 slots)
   CARRY    AND 0 (min +0.94) | c2 0 (min +0.82) | c3 0 (min +0.74)
   SUM      XOR 0 (min +0.55) | s3 0 (min +0.57) | s4 0 (min +0.61)
   other    OR 0 (min +0.93) | a 0 (min +1.22) | b 0 (min +1.22) | T 0 (min +1.23) | F 0 (min +1.23) | F2 0 (min +1.23)
   largest |u| 0.4010 (margin 0.0280, 6.5 %) in HA_n0_p0.109086 cell OR lev 1 slot 8; bad rows 0; per row: 0.4010
HA p 0.109086 noise 0.00384 [HA_th_p0.109086] rows 4 (64 slots)
   CARRY    AND 0 (min +0.82) | c2 0 (min +0.68) | c3 0 (min +0.66)
   SUM      XOR 0 (min +0.29) | s3 0 (min +0.35) | s4 0 (min +0.39)
   other    OR 0 (min +0.82) | a 0 (min +1.11) | b 0 (min +1.13) | T 0 (min +1.13) | F 0 (min +1.07) | F2 0 (min +1.11)
   largest |u| 0.4064 (margin 0.0226, 5.3 %) in HA_th_p0.109086_s3 cell AND lev 1 slot 6; bad rows 0; per row: 0.4010 0.4042 0.4019 0.4064
HA p 0.113905 noise 0.00000 [HA_n0_p0.113905] rows 1 (16 slots)
   CARRY    AND 0 (min +0.95) | c2 0 (min +0.84) | c3 0 (min +0.77)
   SUM      XOR 0 (min +0.62) | s3 0 (min +0.65) | s4 0 (min +0.71)
   other    OR 0 (min +0.94) | a 0 (min +1.20) | b 0 (min +1.20) | T 0 (min +1.20) | F 0 (min +1.21) | F2 0 (min +1.21)
   largest |u| 0.4126 (margin 0.0164, 3.8 %) in HA_n0_p0.113905 cell OR lev 1 slot 8; bad rows 0; per row: 0.4126
HA p 0.115503 noise 0.00000 [HA_n0_p0.115503] rows 1 (16 slots)
   CARRY    AND 0 (min +0.95) | c2 0 (min +0.85) | c3 0 (min +0.77)
   SUM      XOR 0 (min +0.63) | s3 0 (min +0.68) | s4 0 (min +0.72)
   other    OR 0 (min +0.94) | a 0 (min +1.19) | b 0 (min +1.19) | T 0 (min +1.19) | F 0 (min +1.20) | F2 0 (min +1.20)
   largest |u| 0.4162 (margin 0.0128, 3.0 %) in HA_n0_p0.115503 cell OR lev 1 slot 8; bad rows 0; per row: 0.4162
HA p 0.115503 noise 0.00384 [HA_th_p0.115503] rows 4 (64 slots)
   CARRY    AND 0 (min +0.80) | c2 0 (min +0.81) | c3 0 (min +0.62)
   SUM      XOR 0 (min +0.41) | s3 0 (min +0.51) | s4 0 (min +0.43)
   other    OR 0 (min +0.83) | a 0 (min +1.08) | b 0 (min +1.08) | T 0 (min +1.09) | F 0 (min +1.08) | F2 0 (min +1.11)
   largest |u| 0.4217 (margin 0.0073, 1.7 %) in HA_th_p0.115503_s2 cell OR lev 1 slot 15; bad rows 0; per row: 0.4201 0.4183 0.4217 0.4192
HA p 0.121919 noise 0.00000 [HA_n0_p0.121919] rows 1 (16 slots)
   CARRY    AND 0 (min +0.95) | c2 0 (min +0.86) | c3 0 (min +0.80)
   SUM      XOR 0 (min +0.70) | s3 0 (min +0.73) | s4 0 (min +0.78)
   other    OR 0 (min +0.95) | a 0 (min +1.17) | b 0 (min +1.17) | T 0 (min +1.18) | F 0 (min +1.18) | F2 0 (min +1.18)
   largest |u| 0.4316 (margin -0.0026, -0.6 %) in HA_n0_p0.121919 cell OR lev 1 slot 8; bad rows 0; per row: 0.4316
HA p 0.125900 noise 0.00000 [HA_n0_p0.1259] rows 1 (16 slots)
   CARRY    AND 0 (min +0.94) | c2 0 (min +0.82) | c3 0 (min +0.73)
   SUM      XOR 0 (min +0.52) | s3 0 (min +0.53) | s4 0 (min +0.57)
   other    OR 0 (min +0.94) | a 0 (min +1.24) | b 0 (min +1.23) | T 0 (min +1.24) | F 0 (min +1.24) | F2 0 (min +1.23)
   largest |u| 0.3508 (margin 0.0782, 18.2 %) in HA_n0_p0.1259 cell AND lev 1 slot 6; bad rows 0; per row: 0.3508
HA p 0.125900 noise 0.00384 [HA_th_p0.1259] rows 8 (128 slots)
   CARRY    AND 0 (min +0.79) | c2 0 (min +0.69) | c3 0 (min +0.61)
   SUM      XOR 0 (min +0.32) | s3 0 (min +0.25) | s4 0 (min +0.23)
   other    OR 0 (min +0.78) | a 0 (min +1.12) | b 0 (min +1.11) | T 0 (min +1.07) | F 0 (min +1.09) | F2 0 (min +1.09)
   largest |u| 0.3559 (margin 0.0731, 17.0 %) in HA_th_p0.1259_s6 cell OR lev 1 slot 0; bad rows 0; per row: 0.3522 0.3537 0.3518 0.3549 0.3545 0.3542 0.3559 0.3534
HA p 0.140700 noise 0.00000 [HA_n0_p0.1407] rows 2 (32 slots)
   CARRY    AND 0 (min +0.95) | c2 0 (min +0.87) | c3 0 (min +0.81)
   SUM      XOR 0 (min +0.67) | s3 0 (min +0.72) | s4 0 (min +0.78)
   other    OR 0 (min +0.95) | a 0 (min +1.16) | b 0 (min +1.16) | T 0 (min +1.16) | F 0 (min +1.17) | F2 0 (min +1.17)
   largest |u| 0.3836 (margin 0.0454, 10.6 %) in HA_n0_p0.1407 cell OR lev 1 slot 8; bad rows 0; per row: 0.3836 0.3831
HA p 0.140700 noise 0.00384 [HA_th_p0.1407] rows 20 (320 slots)
   CARRY    AND 0 (min +0.83) | c2 0 (min +0.79) | c3 0 (min +0.65)
   SUM      XOR 0 (min +0.50) | s3 0 (min +0.53) | s4 0 (min +0.69)
   other    OR 0 (min +0.85) | a 0 (min +1.04) | b 0 (min +1.05) | T 0 (min +1.04) | F 0 (min +1.07) | F2 0 (min +1.05)
   largest |u| 0.3878 (margin 0.0412, 9.6 %) in HA_th_p0.1407_s9 cell OR lev 1 slot 7; bad rows 0; per row: 0.3873 0.3848 0.3849 0.3864 0.3849 0.3862 0.3839 0.3849 0.3856 0.3878 0.3859 0.3856 0.3860 0.3876 0.3866 0.3862 0.3861 0.3861 0.3849 0.3872
HA p 0.140700 noise 0.00768 [HA_2th_p0.1407] rows 10 (160 slots)
   CARRY    AND 0 (min +0.69) | c2 0 (min +0.64) | c3 0 (min +0.63)
   SUM      XOR 0 (min +0.24) | s3 1 (min -0.07) | s4 1 (min -0.05)
   other    OR 0 (min +0.72) | a 0 (min +0.87) | b 0 (min +0.98) | T 0 (min +0.97) | F 0 (min +0.96) | F2 0 (min +0.98)
   largest |u| 0.3906 (margin 0.0384, 9.0 %) in HA_2th_p0.1407_s4 cell AND lev 1 slot 3; bad rows 0; per row: 0.3863 0.3879 0.3884 0.3904 0.3906 0.3872 0.3901 0.3892 0.3886 0.3838
   WRONG HA_2th_p0.1407_s0 {"cell": "s3", "level": 3, "slot": 6, "L_u": 0.06511952987858384, "inputs": {"a": 0, "b": 0}, "inputs_before": {"a": 0, "b": 1}}
   WRONG HA_2th_p0.1407_s0 {"cell": "s4", "level": 4, "slot": 6, "L_u": 0.04531059170295557, "inputs": {"a": 0, "b": 0}, "inputs_before": {"a": 0, "b": 1}}
HA p 0.155500 noise 0.00000 [HA_n0_p0.1555] rows 1 (16 slots)
   CARRY    AND 0 (min +0.96) | c2 0 (min +0.89) | c3 0 (min +0.84)
   SUM      XOR 0 (min +0.77) | s3 0 (min +0.81) | s4 0 (min +0.84)
   other    OR 0 (min +0.95) | a 0 (min +1.12) | b 0 (min +1.12) | T 0 (min +1.13) | F 0 (min +1.13) | F2 0 (min +1.13)
   largest |u| 0.4108 (margin 0.0182, 4.2 %) in HA_n0_p0.1555 cell OR lev 1 slot 8; bad rows 0; per row: 0.4108
HA p 0.155500 noise 0.00384 [HA_th_p0.1555] rows 8 (128 slots)
   CARRY    AND 0 (min +0.88) | c2 0 (min +0.81) | c3 0 (min +0.78)
   SUM      XOR 0 (min +0.72) | s3 0 (min +0.72) | s4 0 (min +0.75)
   other    OR 0 (min +0.85) | a 0 (min +1.06) | b 0 (min +1.05) | T 0 (min +1.06) | F 0 (min +1.05) | F2 0 (min +1.06)
   largest |u| 0.4144 (margin 0.0146, 3.4 %) in HA_th_p0.1555_s3 cell OR lev 1 slot 8; bad rows 0; per row: 0.4132 0.4120 0.4136 0.4144 0.4144 0.4122 0.4128 0.4131
HA p 0.155500 noise 0.00768 [HA_2th_p0.1555] rows 8 (128 slots)
   CARRY    AND 0 (min +0.75) | c2 0 (min +0.72) | c3 0 (min +0.68)
   SUM      XOR 0 (min +0.63) | s3 0 (min +0.42) | s4 0 (min +0.11)
   other    OR 0 (min +0.81) | a 0 (min +0.93) | b 0 (min +0.97) | T 0 (min +1.00) | F 0 (min +0.93) | F2 0 (min +0.97)
   largest |u| 0.4178 (margin 0.0112, 2.6 %) in HA_2th_p0.1555_s3 cell OR lev 1 slot 8; bad rows 0; per row: 0.4142 0.4118 0.4147 0.4178 0.4147 0.4141 0.4150 0.4153
LATCH p 0.140700 noise 0.00000 [LALONE_n0_a0] rows 1 (24 slots)
   latch    L 0 (min +0.75)
   latch held (slots read right before first wrong read) [24]
   largest |u| 0.3589 (margin 0.0701, 16.3 %) in LALONE_n0_a0 cell L lev 0 slot 0; bad rows 0; per row: 0.3589
LATCH p 0.140700 noise 0.00000 [LALONE_n0_a1] rows 1 (24 slots)
   latch    L 0 (min +0.75)
   latch held (slots read right before first wrong read) [24]
   largest |u| 0.3588 (margin 0.0702, 16.4 %) in LALONE_n0_a1 cell L lev 0 slot 0; bad rows 0; per row: 0.3588
PG p 0.140700 noise 0.00000 [PG_n0] rows 1 (16 slots)
   G        G 0 (min +0.95) | f2 0 (min +0.87) | f3 0 (min +0.77)
   other    a 0 (min +1.17) | b 0 (min +1.16) | P 0 (min +1.17)
   largest |u| 0.3831 (margin 0.0459, 10.7 %) in PG_n0 cell G lev 1 slot 7; bad rows 0; per row: 0.3831
PG p 0.140700 noise 0.00384 [PG_th] rows 8 (128 slots)
   G        G 0 (min +0.86) | f2 0 (min +0.72) | f3 0 (min +0.69)
   other    a 0 (min +1.06) | b 0 (min +1.07) | P 0 (min +1.08)
   largest |u| 0.3877 (margin 0.0413, 9.6 %) in PG_th_s3 cell G lev 1 slot 0; bad rows 0; per row: 0.3828 0.3850 0.3838 0.3877 0.3866 0.3857 0.3855 0.3828
PG p 0.140700 noise 0.00768 [PG_2th] rows 8 (128 slots)
   G        G 0 (min +0.78) | f2 0 (min +0.63) | f3 0 (min +0.52)
   other    a 0 (min +0.97) | b 0 (min +0.98) | P 0 (min +0.93)
   largest |u| 0.3911 (margin 0.0379, 8.8 %) in PG_2th_s1 cell G lev 1 slot 7; bad rows 0; per row: 0.3833 0.3911 0.3891 0.3863 0.3875 0.3853 0.3865 0.3889
ref p 0.101915 noise 0.00000 [ref_p0.101915] rows 1 (16 slots)
   ref      s 0 (min +1.27) | c1 0 (min +0.94) | c2 0 (min +0.77) | c3 0 (min +0.67) | c4 0 (min +0.66)
   largest |u| 0.3388 (margin 0.0902, 21.0 %) in ref_p0.101915 cell c1 lev 1 slot 14; bad rows 0; per row: 0.3388
ref p 0.107910 noise 0.00000 [ref_p0.107910] rows 1 (16 slots)
   ref      s 0 (min +1.23) | c1 0 (min +0.95) | c2 0 (min +0.81) | c3 0 (min +0.74) | c4 0 (min +0.74)
   largest |u| 0.3530 (margin 0.0760, 17.7 %) in ref_p0.107910 cell c1 lev 1 slot 6; bad rows 0; per row: 0.3530
ref p 0.109086 noise 0.00000 [ref_p0.109086] rows 1 (16 slots)
   ref      s 0 (min +1.22) | c1 0 (min +0.95) | c2 0 (min +0.82) | c3 0 (min +0.74) | c4 0 (min +0.76)
   largest |u| 0.3557 (margin 0.0733, 17.1 %) in ref_p0.109086 cell c1 lev 1 slot 6; bad rows 0; per row: 0.3557
ref p 0.113905 noise 0.00000 [ref_p0.113905] rows 1 (16 slots)
   ref      s 0 (min +1.20) | c1 0 (min +0.95) | c2 0 (min +0.84) | c3 0 (min +0.78) | c4 0 (min +0.79)
   largest |u| 0.3649 (margin 0.0641, 14.9 %) in ref_p0.113905 cell c1 lev 1 slot 9; bad rows 0; per row: 0.3649
ref p 0.115503 noise 0.00000 [ref_p0.115503] rows 1 (16 slots)
   ref      s 0 (min +1.19) | c1 0 (min +0.95) | c2 0 (min +0.84) | c3 0 (min +0.78) | c4 0 (min +0.79)
   largest |u| 0.3688 (margin 0.0602, 14.0 %) in ref_p0.115503 cell c2 lev 2 slot 10; bad rows 0; per row: 0.3688
ref p 0.121919 noise 0.00000 [ref_p0.121919] rows 1 (16 slots)
   ref      s 0 (min +1.17) | c1 0 (min +0.95) | c2 0 (min +0.86) | c3 0 (min +0.81) | c4 0 (min +0.82)
   largest |u| 0.3838 (margin 0.0452, 10.5 %) in ref_p0.121919 cell c2 lev 2 slot 10; bad rows 0; per row: 0.3838
ref p 0.125900 noise 0.00000 [ref_p0.1259] rows 1 (16 slots)
   ref      s 0 (min +1.23) | c1 0 (min +0.94) | c2 0 (min +0.81) | c3 0 (min +0.73) | c4 0 (min +0.74)
   largest |u| 0.3203 (margin 0.1087, 25.3 %) in ref_p0.1259 cell c1 lev 1 slot 14; bad rows 0; per row: 0.3203
ref p 0.140700 noise 0.00000 [ref_p0.1407] rows 3 (48 slots)
   ref      s 0 (min +1.16) | c1 0 (min +0.95) | c2 0 (min +0.85) | c3 0 (min +0.81) | c4 0 (min +0.82)
   largest |u| 0.3440 (margin 0.0850, 19.8 %) in ref_p0.1407 cell c1 lev 1 slot 7; bad rows 0; per row: 0.3440 0.3436 0.3436
ref p 0.155500 noise 0.00000 [ref_p0.1555] rows 1 (16 slots)
   ref      s 0 (min +1.12) | c1 0 (min +0.97) | c2 0 (min +0.90) | c3 0 (min +0.85) | c4 0 (min +0.85)
   largest |u| 0.3696 (margin 0.0594, 13.9 %) in ref_p0.1555 cell c2 lev 2 slot 6; bad rows 0; per row: 0.3696
```
