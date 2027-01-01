#!/bin/bash
# checks without noise: half the time step; the second arm on P2
cd "$(dirname "$0")/.."
while [ ! -f out/jobs_q5.done ]; do sleep 10; done
export FC_THREADS=4 OMP_NUM_THREADS=4
python3 -X utf8 -W ignore scripts/a1.py ver 0.85 out/a85dt m=4 theta=295.7 dt=0.0025 cal=out/a85_cal.json > out/a85dt_ver.txt 2>&1
python3 -X utf8 -W ignore scripts/b1.py ver 0.85 out/b85 m=1,2 lam=0 alpha=0.535 ton2=7 tend=16 dths=0 both=1 a2=1 tag=_a2 > out/b85_ver_a2.txt 2>&1
python3 -X utf8 -W ignore scripts/b1.py ver 0.85 out/b85 m=1 lam=0 alpha=0.535 ton2=7 tend=16 dths=0 dt=0.0025 tag=_dt > out/b85_ver_dt.txt 2>&1
echo done > out/jobs_q6.done
