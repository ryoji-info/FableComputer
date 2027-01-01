#!/bin/bash
cd "$(dirname "$0")/.."
while [ ! -f out/jobs_q3.done ]; do sleep 10; done
export FC_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
for m in 1 2; do
  for s in 1 2 3 4; do
    python3 -X utf8 -W ignore scripts/b1.py noise 0.85 out/b85 m=$m lam=0 alpha=0.535 ton2=7 tend=12.5 N=8 seed=$s > out/b85_noise_m${m}_s$s.txt 2>&1 &
  done
  wait
  for s in 1 2 3 4; do
    python3 -X utf8 -W ignore scripts/b1.py open 0.85 out/b85 m=$m lam=0 alpha=0.535 ton2=7 tend=12.5 N=8 seed=$s held=out/b85h_held.npz > out/b85_open_m${m}_s$s.txt 2>&1
  done
done
python3 -X utf8 -W ignore scripts/b1.py open 0.85 out/b85cnt m=1 lam=0 alpha=0.535 ton2=7 tend=18 N=3000 seed=31 held=out/b85h_held.npz pas=out/b85_pas.json dscale=0.4 > out/b85cnt_open_m1_x40.txt 2>&1 &
python3 -X utf8 -W ignore scripts/b1.py open 0.85 out/b85cnt m=1 lam=0 alpha=0.535 ton2=7 tend=18 N=3000 seed=32 held=out/b85h_held.npz pas=out/b85_pas.json dscale=0.3 > out/b85cnt_open_m1_x30.txt 2>&1 &
wait
export FC_THREADS=4 OMP_NUM_THREADS=4
python3 -X utf8 -W ignore scripts/b1.py pas 0.40 out/b40 m=1,2 lam=0,1 alpha=0.772 > out/b40_pas.txt 2>&1
python3 -X utf8 -W ignore scripts/b1.py pas 0.40 out/b40h m=1,2 lam=0,1 alpha=0.772 held=1 > out/b40h_pas.txt 2>&1
echo done > out/jobs_q4.done
