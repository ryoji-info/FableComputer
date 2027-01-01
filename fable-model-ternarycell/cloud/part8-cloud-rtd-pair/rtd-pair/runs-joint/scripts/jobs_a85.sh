#!/bin/bash
# one-unit design at 0.85 ps: rows with noise, four seeds side by side, then the run without noise again with the clock ending at 11.59 ps
cd "$(dirname "$0")/.."
export FC_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
for spec in "1 10.5" "2 9.5" "4 9.0" "8 8.0"; do
  set -- $spec
  for s in 1 2 3 4; do
    python3 -X utf8 -W ignore scripts/a1.py noise 0.85 out/a85 m=$1 theta=295.7 N=8 seed=$s tend=$2 > out/a85_noise_m$1_s$s.txt 2>&1 &
  done
  wait
done
export FC_THREADS=4 OMP_NUM_THREADS=4
python3 -X utf8 -W ignore scripts/a1.py ver 0.85 out/a85off m=1,2,4,8 theta=295.7 cal=out/a85_cal.json > out/a85off_ver.txt 2>&1
echo done > out/jobs_a85.done
