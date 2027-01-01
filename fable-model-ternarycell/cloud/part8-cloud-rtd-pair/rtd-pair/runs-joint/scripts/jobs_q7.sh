#!/bin/bash
# next-gate design at 0.40 ps: P2 on without noise, then rows with noise for m 1, companions, and a count with the strips' current reduced
cd "$(dirname "$0")/.."
while [ ! -f out/jobs_q6.done ]; do sleep 10; done
export FC_THREADS=4 OMP_NUM_THREADS=4
python3 -X utf8 -W ignore scripts/b1.py ver 0.40 out/b40 m=1,2 lam=0 alpha=0.772 ton2=7 tend=16 dths=0 both=1 > out/b40_ver.txt 2>&1
export FC_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
for s in 1 2 3 4; do
  python3 -X utf8 -W ignore scripts/b1.py noise 0.40 out/b40 m=1 lam=0 alpha=0.772 ton2=7 tend=12.5 N=8 seed=$s > out/b40_noise_m1_s$s.txt 2>&1 &
done
wait
for s in 1 2 3 4; do
  python3 -X utf8 -W ignore scripts/b1.py open 0.40 out/b40 m=1 lam=0 alpha=0.772 ton2=7 tend=12.5 N=8 seed=$s held=out/b40h_held.npz > out/b40_open_m1_s$s.txt 2>&1
done
python3 -X utf8 -W ignore scripts/b1.py open 0.40 out/b40cnt m=1 lam=0 alpha=0.772 ton2=7 tend=18 N=3000 seed=41 held=out/b40h_held.npz pas=out/b40_pas.json dscale=0.4 > out/b40cnt_open_m1_x40.txt 2>&1
echo done > out/jobs_q7.done
