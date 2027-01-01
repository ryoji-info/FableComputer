#!/bin/bash
cd "$(dirname "$0")/.."
export FC_THREADS=4 OMP_NUM_THREADS=4
python3 -X utf8 -W ignore scripts/b1.py ver 0.85 out/b85 m=1,2 lam=0 alpha=0.535 ton2=7 tend=16 dths=-40,0,40 > out/b85_ver.txt 2>&1
python3 -X utf8 -W ignore scripts/a1.py ver 0.40 out/a40 m=2,4,8 theta=246.3 > out/a40_ver.txt 2>&1
python3 -X utf8 -W ignore scripts/a1.py cal 0.85 out/a85f m=4,8 full=1 > out/a85f_cal.txt 2>&1
echo done > out/jobs_q3a.done
export FC_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
for spec in "2 10.5" "4 9.5"; do
  set -- $spec
  for s in 1 2 3 4; do
    python3 -X utf8 -W ignore scripts/a1.py noise 0.40 out/a40 m=$1 theta=246.3 N=8 seed=$s tend=$2 > out/a40_noise_m$1_s$s.txt 2>&1 &
  done
  wait
  for s in 1 2 3 4; do
    python3 -X utf8 -W ignore scripts/a1.py open 0.40 out/a40 m=$1 theta=246.3 N=8 seed=$s tend=$2 held=out/held_40.npz > out/a40_open_m$1_s$s.txt 2>&1
  done
done
python3 -X utf8 -W ignore scripts/a1.py open 0.40 out/a40cnt m=1 theta=246.3 ref=32.0 N=3000 seed=21 tend=16 held=out/held_40.npz cal=out/a40_cal.json > out/a40cnt_open_m1.txt 2>&1
python3 -X utf8 -W ignore scripts/a1.py open 0.40 out/a40cnt m=2 theta=246.3 N=3000 seed=22 tend=16 held=out/held_40.npz cal=out/a40_cal.json > out/a40cnt_open_m2.txt 2>&1
echo done > out/jobs_q3.done
