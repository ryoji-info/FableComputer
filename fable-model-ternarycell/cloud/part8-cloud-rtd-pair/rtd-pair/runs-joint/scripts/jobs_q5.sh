#!/bin/bash
cd "$(dirname "$0")/.."
while [ ! -f out/jobs_q4.done ]; do sleep 10; done
export FC_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
for s in 1 2 3 4; do
  python3 -X utf8 -W ignore scripts/a1.py noise 0.85 out/a85f m=8 theta=295.7 full=1 N=8 seed=$s tend=8.0 > out/a85f_noise_m8_s$s.txt 2>&1 &
done
wait
for s in 1 2 3 4; do
  python3 -X utf8 -W ignore scripts/a1.py open 0.85 out/a85f m=8 theta=295.7 full=1 N=8 seed=$s tend=8.0 held=out/held_85.npz > out/a85f_open_m8_s$s.txt 2>&1
done
echo done > out/jobs_q5.done
